"""
Base state class for all game states.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from falling_words.main import Game


class BaseState(ABC):
    """Abstract base class for all game states."""

    def __init__(self, game: Game) -> None:
        self.game = game
        self.next_state: str | None = None

    @abstractmethod
    def enter(self, **kwargs) -> None:
        """Called when state becomes active."""
        pass

    @abstractmethod
    def exit(self) -> None:
        """Called when leaving this state."""
        pass

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle a pygame event."""
        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        """Update state logic."""
        pass

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """Draw state to surface."""
        pass

    def change_state(self, state_name: str, **kwargs) -> None:
        """Request a state change."""
        self.next_state = state_name
        self._state_kwargs = kwargs
