"""
State machine for managing game states.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from falling_words.core.game_state import BaseState


class StateMachine:
    """Manages game states with a stack-based approach."""

    def __init__(self) -> None:
        self._states: dict[str, BaseState] = {}
        self._current_state: BaseState | None = None
        self._current_state_name: str | None = None
        self._state_stack: list[str] = []  # For pause/resume

    def register(self, name: str, state: BaseState) -> None:
        """Register a state."""
        self._states[name] = state

    def change(self, name: str, **kwargs) -> None:
        """Change to a new state (replaces current)."""
        if self._current_state:
            self._current_state.exit()

        self._current_state = self._states.get(name)
        self._current_state_name = name

        if self._current_state:
            self._current_state.enter(**kwargs)

    def push(self, name: str, **kwargs) -> None:
        """Push a new state on top (e.g., pause menu)."""
        if self._current_state:
            self._state_stack.append(self._current_state_name)
            self._current_state.exit()

        self._current_state = self._states.get(name)
        self._current_state_name = name

        if self._current_state:
            self._current_state.enter(**kwargs)

    def pop(self, **kwargs) -> None:
        """Pop the current state and return to previous."""
        if self._current_state:
            self._current_state.exit()

        if self._state_stack:
            prev_name = self._state_stack.pop()
            self._current_state = self._states.get(prev_name)
            self._current_state_name = prev_name

            if self._current_state:
                self._current_state.enter(**kwargs)

    def handle_event(self, event) -> None:
        """Pass event to current state."""
        if self._current_state:
            self._current_state.handle_event(event)

    def update(self, dt: float) -> None:
        """Update current state."""
        if self._current_state:
            self._current_state.update(dt)

    def draw(self, surface) -> None:
        """Draw current state."""
        if self._current_state:
            self._current_state.draw(surface)

    @property
    def current_state(self) -> BaseState | None:
        return self._current_state

    @property
    def current_state_name(self) -> str | None:
        return self._current_state_name
