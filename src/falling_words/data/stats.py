"""
Statistics aggregation and analysis.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from falling_words.data.storage import RunRecord, Storage


@dataclass(slots=True)
class StatsSummary:
    """Aggregated statistics summary."""
    total_runs: int = 0
    best_score: int = 0
    avg_wpm: float = 0.0
    avg_accuracy: float = 0.0
    total_words: int = 0
    total_time: int = 0
    best_wpm: float = 0.0
    best_combo: int = 0
    favorite_difficulty: str = "novice"
    favorite_language: str = "mixed"


class StatsManager:
    """Manages statistics computation."""

    def __init__(self, storage: Storage) -> None:
        self.storage = storage

    def get_summary(self) -> StatsSummary:
        """Get overall statistics summary."""
        data = self.storage.get_stats_summary()
        return StatsSummary(**data)

    def get_difficulty_stats(self, difficulty: str) -> dict:
        """Get stats for specific difficulty."""
        runs = self.storage.get_runs_by_difficulty(difficulty, 50)
        if not runs:
            return {}

        scores = [r.score for r in runs]
        wpms = [r.wpm for r in runs]
        accuracies = [r.accuracy for r in runs]
        combos = [r.max_combo for r in runs]

        return {
            "runs": len(runs),
            "best_score": max(scores),
            "avg_score": sum(scores) / len(scores),
            "best_wpm": max(wpms),
            "avg_wpm": sum(wpms) / len(wpms),
            "avg_accuracy": sum(accuracies) / len(accuracies),
            "best_combo": max(combos),
            "avg_combo": sum(combos) / len(combos),
        }

    def get_progress_data(self, difficulty: str, limit: int = 20) -> list[dict]:
        """Get progress data for charts."""
        runs = self.storage.get_runs_by_difficulty(difficulty, limit)
        runs.reverse()  # Chronological

        return [
            {
                "run": i + 1,
                "score": r.score,
                "wpm": r.wpm,
                "accuracy": r.accuracy * 100,
                "combo": r.max_combo,
            }
            for i, r in enumerate(runs)
        ]

    def get_recent_runs(self, limit: int = 10) -> list[RunRecord]:
        """Get recent runs for display."""
        return self.storage.get_recent_runs(limit)
