"""
Input handling system.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from falling_words.entities.falling_word import FallingWord
    from falling_words.systems.scoring_system import ScoringSystem


class InputSystem:
    """Handles keyboard input for typing words."""

    def __init__(self) -> None:
        self.active_word: FallingWord | None = None
        self._all_active_words: list[FallingWord] = []
        self.last_key_time: float = 0.0
        self.key_repeat_delay: int = 250
        self.key_repeat_interval: int = 50

        # Track key states for repeat
        self._pressed_keys: set[int] = set()
        self._key_timers: dict[int, float] = {}
        self._last_repeat_time: dict[int, float] = {}

        # Scoring system for accuracy tracking (set by PlayingState)
        self.scoring: ScoringSystem | None = None

    def handle_event(self, event: pygame.event.Event, active_words: list[FallingWord]) -> tuple[bool, str | None, str]:
        """
        Handle a pygame event.
        Returns (consumed, action, outcome) where:
          - action is the high-level action ('typed', 'confirm', 'backspace', etc.)
          - outcome is the typing result ('correct', 'wrong', 'backspace_wrong',
            'backspace_correct', 'none') used for accuracy tracking
        """
        if event.type == pygame.KEYDOWN:
            self._pressed_keys.add(event.key)
            self._key_timers[event.key] = pygame.time.get_ticks()

            # Special keys
            if event.key == pygame.K_ESCAPE:
                return True, "pause", "none"
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.active_word and self.active_word.is_completed:
                    return True, "confirm", "none"
                return True, "ignored", "none"
            elif event.key == pygame.K_TAB:
                # Cycle target to next word (bottom to top)
                self._cycle_target(active_words)
                return True, "target_switch", "none"

            # Regular character input or backspace - forward to active word
            if self.active_word and self.active_word.is_active:
                consumed, outcome = self.active_word.handle_key(event.key, event.unicode)
                if consumed:
                    self._track_accuracy(outcome)
                    # Map outcome to legacy action used by the state
                    if outcome in ("correct", "wrong"):
                        action = "typed"
                    else:
                        action = "backspace"
                    return True, action, outcome

            return False, None, "none"

        elif event.type == pygame.KEYUP:
            self._pressed_keys.discard(event.key)
            self._key_timers.pop(event.key, None)

        return False, None, "none"

    def _track_accuracy(self, outcome: str) -> None:
        """Feed a typing outcome into the scoring system for accuracy."""
        if self.scoring is None:
            return
        if outcome == "correct":
            self.scoring.on_char_typed(True)
        elif outcome == "wrong":
            self.scoring.on_char_typed(False)
        elif outcome == "backspace_wrong":
            self.scoring.on_backspace(True)  # typo corrected
        elif outcome == "backspace_correct":
            self.scoring.on_backspace(False)

    def _cycle_target(self, active_words: list[FallingWord]) -> None:
        """Cycle target to next word (bottom to top)."""
        candidates = [w for w in active_words if w.is_active]
        if not candidates:
            return
        # Sort by Y descending (bottom first)
        candidates.sort(key=lambda w: w.y, reverse=True)
        if self.active_word in candidates:
            idx = candidates.index(self.active_word)
            self.active_word = candidates[(idx + 1) % len(candidates)]
        else:
            self.active_word = candidates[0]

    def update(self, dt: float, active_words: list[FallingWord]) -> None:
        """Update active word match and key repeat logic."""
        self._all_active_words = active_words

        # Auto-target: lowest word (highest Y) that's active
        candidates = [w for w in active_words if w.is_active]
        if candidates:
            # Sort by Y descending (bottom first)
            candidates.sort(key=lambda w: w.y, reverse=True)
            self.active_word = candidates[0]

        # Key repeat for backspace
        now = pygame.time.get_ticks()
        for key in list(self._pressed_keys):
            timer = self._key_timers.get(key, now)
            elapsed = now - timer

            if elapsed > self.key_repeat_delay and key == pygame.K_BACKSPACE and self.active_word and self.active_word.is_active:
                last = self._last_repeat_time.get(key, timer + self.key_repeat_delay)
                if now - last >= self.key_repeat_interval:
                    self._last_repeat_time[key] = now
                    consumed, outcome = self.active_word.handle_key(key, "")
                    if consumed:
                        self._track_accuracy(outcome)

    def clear_buffer(self) -> None:
        """Clear input buffer."""
        self.active_word = None

    def get_active_word(self) -> FallingWord | None:
        return self.active_word

    @property
    def current_layout(self) -> str:
        """Get current keyboard layout indicator."""
        # This would be implemented with platform-specific detection
        return "en"
