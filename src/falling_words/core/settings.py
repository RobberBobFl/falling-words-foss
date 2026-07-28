"""
Settings management with SQLite persistence.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass

from falling_words.config import SETTINGS_KEYS, Difficulty, Language


@dataclass(slots=True)
class Settings:
    """User settings with persistence."""
    difficulty: str = "novice"
    language: str = "mixed"
    sfx_volume: float = 0.7
    music_volume: float = 0.4
    crt_enabled: bool = True
    fullscreen: bool = False
    show_fps: bool = False
    high_contrast: bool = False

    # Runtime (not persisted)
    _conn: sqlite3.Connection | None = None

    def set_connection(self, conn: sqlite3.Connection) -> None:
        """Set shared database connection."""
        self._conn = conn
        self.load()

    def _create_tables(self) -> None:
        """Create settings table if not exists."""
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        self._conn.commit()

    def load(self) -> None:
        """Load settings from database."""
        cursor = self._conn.execute("SELECT key, value FROM settings")
        for key, value in cursor.fetchall():
            if key in SETTINGS_KEYS and hasattr(self, key):
                try:
                    # Parse JSON for proper types
                    parsed = json.loads(value)
                    setattr(self, key, parsed)
                except (json.JSONDecodeError, TypeError):
                    pass

    def save(self) -> None:
        """Save current settings to database."""
        for key in SETTINGS_KEYS:
            if hasattr(self, key):
                value = getattr(self, key)
                self._conn.execute(
                    "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
                    (key, json.dumps(value))
                )
        self._conn.commit()

    def get_difficulty(self) -> Difficulty:
        return Difficulty(self.difficulty)

    def get_language(self) -> Language:
        return Language(self.language)

    def set_difficulty(self, diff: Difficulty) -> None:
        self.difficulty = diff.value
        self.save()

    def set_language(self, lang: Language) -> None:
        self.language = lang.value
        self.save()

    def toggle_crt(self) -> None:
        self.crt_enabled = not self.crt_enabled
        self.save()

    def toggle_fullscreen(self) -> None:
        self.fullscreen = not self.fullscreen
        self.save()

    def close(self) -> None:
        """Clear reference — connection owned by Storage."""
        self._conn = None
