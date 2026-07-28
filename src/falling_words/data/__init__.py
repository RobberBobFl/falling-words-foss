"""
Data package.
"""

from falling_words.data.stats import StatsManager, StatsSummary
from falling_words.data.storage import RunRecord, Storage

__all__ = [
    "Storage",
    "RunRecord",
    "StatsManager",
    "StatsSummary",
]
