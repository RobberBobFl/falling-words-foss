"""
Data storage with SQLite persistence.
"""

from __future__ import annotations

import os
import sqlite3
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from falling_words.core.settings import Settings


@dataclass(slots=True)
class RunRecord:
    """Single game run record."""
    id: int
    timestamp: int
    difficulty: str
    language: str
    score: int
    max_combo: int
    wpm: float
    accuracy: float
    words_typed: int
    words_missed: int
    duration_seconds: int
    crt_enabled: int


class Storage:
    """SQLite-based storage for game data."""

    def __init__(self) -> None:
        self._settings: Settings | None = None
        self._conn: sqlite3.Connection | None = None
        self._init_db()

    @property
    def conn(self) -> sqlite3.Connection:
        assert self._conn is not None
        return self._conn

    def bind_settings(self, settings: Settings) -> None:
        self._settings = settings

    def _init_db(self) -> None:
        """Initialize database connection and tables."""
        if getattr(sys, "frozen", False):
            data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
            base_dir = data_home / "falling-words"
            base_dir.mkdir(parents=True, exist_ok=True)
        else:
            base_dir = Path(__file__).parent.parent.parent

        db_path = base_dir / "falling_words.db"
        self._conn = sqlite3.connect(db_path)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._create_tables()

    def _create_tables(self) -> None:
        """Create tables if they don't exist."""
        self._conn.executescript("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp INTEGER NOT NULL,
                difficulty TEXT NOT NULL,
                language TEXT NOT NULL,
                score INTEGER NOT NULL,
                max_combo INTEGER NOT NULL,
                wpm REAL NOT NULL,
                accuracy REAL NOT NULL,
                words_typed INTEGER NOT NULL,
                words_missed INTEGER NOT NULL,
                duration_seconds INTEGER NOT NULL,
                crt_enabled INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS best_scores (
                difficulty TEXT PRIMARY KEY,
                score INTEGER NOT NULL,
                wpm REAL NOT NULL,
                run_id INTEGER REFERENCES runs(id),
                updated_at INTEGER NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_runs_difficulty ON runs(difficulty);
            CREATE INDEX IF NOT EXISTS idx_runs_timestamp ON runs(timestamp DESC);
        """)
        self._conn.commit()

    def save_run(self, difficulty: str, language: str, stats: dict) -> int:
        """Save a completed run. Returns run ID."""
        cursor = self._conn.execute("""
            INSERT INTO runs (timestamp, difficulty, language, score, max_combo, wpm, accuracy,
                            words_typed, words_missed, duration_seconds, crt_enabled)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            int(time.time() * 1000),
            difficulty,
            language,
            stats["score"],
            stats["max_combo"],
            stats["current_wpm"],
            stats["accuracy"],
            stats["words_typed"],
            stats["words_missed"],
            int(stats["elapsed_time"]),
            self._crt_enabled(),
        ))
        self._conn.commit()
        run_id = cursor.lastrowid

        # Update best score
        self._update_best_score(difficulty, stats["score"], stats["current_wpm"], run_id)

        return run_id

    def _crt_enabled(self) -> int:
        return 1 if self._settings and self._settings.crt_enabled else 0

    def _update_best_score(self, difficulty: str, score: int, wpm: float, run_id: int) -> None:
        """Update best score for difficulty if beaten."""
        cursor = self._conn.execute(
            "SELECT score FROM best_scores WHERE difficulty = ?", (difficulty,)
        )
        row = cursor.fetchone()

        if row is None or score > row[0]:
            self._conn.execute("""
                INSERT OR REPLACE INTO best_scores (difficulty, score, wpm, run_id, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (difficulty, score, wpm, run_id, int(time.time() * 1000)))
            self._conn.commit()

    def get_best_score(self, difficulty: str) -> tuple[int, float] | None:
        """Get best score for difficulty. Returns (score, wpm) or None."""
        cursor = self._conn.execute(
            "SELECT score, wpm FROM best_scores WHERE difficulty = ?", (difficulty,)
        )
        row = cursor.fetchone()
        return (row[0], row[1]) if row else None

    def get_recent_runs(self, limit: int = 10) -> list[RunRecord]:
        """Get recent runs."""
        cursor = self._conn.execute("""
            SELECT id, timestamp, difficulty, language, score, max_combo, wpm, accuracy,
                   words_typed, words_missed, duration_seconds, crt_enabled
            FROM runs
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        return [RunRecord(*row) for row in cursor.fetchall()]

    def get_runs_by_difficulty(self, difficulty: str, limit: int = 10) -> list[RunRecord]:
        """Get runs filtered by difficulty."""
        cursor = self._conn.execute("""
            SELECT id, timestamp, difficulty, language, score, max_combo, wpm, accuracy,
                   words_typed, words_missed, duration_seconds, crt_enabled
            FROM runs
            WHERE difficulty = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (difficulty, limit))
        return [RunRecord(*row) for row in cursor.fetchall()]

    def get_stats_summary(self) -> dict:
        """Get overall statistics summary."""
        cursor = self._conn.execute("""
            SELECT
                COUNT(*) as total_runs,
                MAX(score) as best_score,
                AVG(wpm) as avg_wpm,
                AVG(accuracy) as avg_accuracy,
                SUM(words_typed) as total_words,
                SUM(duration_seconds) as total_time
            FROM runs
        """)
        row = cursor.fetchone()
        return {
            "total_runs": row[0] or 0,
            "best_score": row[1] or 0,
            "avg_wpm": round(row[2] or 0, 1),
            "avg_accuracy": round(row[3] or 0, 1),
            "total_words": row[4] or 0,
            "total_time": row[5] or 0,
        }

    def close(self) -> None:
        """Close database connection."""
        if self._conn:
            self._conn.close()
            self._conn = None
