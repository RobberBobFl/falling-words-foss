"""
Falling word entity - the core gameplay object.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from falling_words.config import DifficultyProfile
    from falling_words.entities.particle import ParticleSystem


@dataclass(slots=True)
class FallingWord:
    """A word falling from top to bottom."""
    text: str
    x: float
    y: float
    speed: float  # pixels per second
    language: str  # "en" or "ru"
    difficulty_config: DifficultyProfile

    # Runtime state
    typed_chars: str = ""          # Correctly typed prefix
    wrong_char: str = ""           # Single incorrect character at current position
    is_active: bool = True
    is_completed: bool = False
    is_missed: bool = False
    glow_intensity: float = 1.0
    particles_spawned: bool = False
    spawn_time: float = 0.0

    # Visual
    _text_surface: pygame.Surface | None = field(default=None, init=False, repr=False)
    _width: int = field(default=0, init=False, repr=False)
    _height: int = field(default=0, init=False, repr=False)

    def update(self, dt: float, screen_height: int) -> None:
        """Update word position and state."""
        if not self.is_active:
            return

        self.y += self.speed * dt

        # Check if word hit bottom
        if self.y > screen_height + 50:
            self.is_active = False
            self.is_missed = True

        # Pulse glow
        self.glow_intensity = 0.7 + 0.3 * abs(pygame.time.get_ticks() % 2000 / 1000 - 1)

    def handle_key(self, key: int, unicode_char: str) -> tuple[bool, str]:
        """
        Handle a key press.

        Returns (consumed, outcome) where outcome is one of:
          'correct'           - correct character typed
          'wrong'             - incorrect character typed (stored in wrong_char)
          'backspace_wrong'   - Backspace cleared a wrong character (correction)
          'backspace_correct' - Backspace cleared a correct character
          'none'              - key not consumed
        """
        if not self.is_active or self.is_completed:
            return False, "none"

        # Handle backspace
        if key == pygame.K_BACKSPACE:
            if self.wrong_char:
                # Clear the wrong character (typo was corrected)
                self.wrong_char = ""
                return True, "backspace_wrong"
            elif self.typed_chars:
                # Remove last correctly typed character
                self.typed_chars = self.typed_chars[:-1]
                return True, "backspace_correct"
            return False, "none"

        # Handle character input
        if unicode_char and unicode_char.isprintable():
            # A wrong character is already pending - block new input until it
            # is cleared with Backspace (strict typing behaviour).
            if self.wrong_char:
                return False, "none"

            expected_char = self.text[len(self.typed_chars)].lower()
            input_char = unicode_char.lower()

            if input_char == expected_char:
                # Correct character
                self.typed_chars += input_char
                self.wrong_char = ""
                if len(self.typed_chars) == len(self.text):
                    self.is_completed = True
                    self.is_active = False
                return True, "correct"
            else:
                # Wrong character - store it for red highlighting
                self.wrong_char = unicode_char
                return True, "wrong"

        return False, "none"

    def get_progress(self) -> float:
        """Get typing progress 0.0 to 1.0."""
        if not self.text:
            return 1.0
        return len(self.typed_chars) / len(self.text)

    def get_rect(self) -> pygame.Rect:
        """Get bounding rect for collision/click detection."""
        return pygame.Rect(
            int(self.x - self._width // 2),
            int(self.y - self._height // 2),
            self._width,
            self._height
        )

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, colors: dict, is_target: bool = False) -> None:
        """Draw the word with typed/untyped highlighting."""
        if not self.is_active and not self.is_completed:
            return

        # Render full text to get dimensions
        if self._text_surface is None or self._text_surface.get_width() == 0:
            self._text_surface = font.render(self.text, True, colors["text_bright"])
            self._width = self._text_surface.get_width()
            self._height = self._text_surface.get_height()

        x = int(self.x - self._width // 2)
        y = int(self.y - self._height // 2)

        if self.is_completed:
            # Draw completed word with success color
            completed_surf = font.render(self.text, True, colors["neon_green"])
            surface.blit(completed_surf, (x, y))
            return

        # Target highlight: glow rect + brackets
        if is_target and self.is_active:
            # Glow background rect
            glow_pad_x = 12
            glow_pad_y = 6
            glow_rect = pygame.Rect(
                x - glow_pad_x, y - glow_pad_y,
                self._width + 2 * glow_pad_x, self._height + 2 * glow_pad_y
            )
            # Pulsing glow
            pulse = (pygame.time.get_ticks() % 1000) / 1000.0
            glow_alpha = int(60 + 40 * abs(pulse - 0.5) * 2)
            glow_color = (*colors["neon_cyan"][:3], glow_alpha)
            pygame.draw.rect(surface, glow_color, glow_rect, border_radius=4)
            # Border
            pygame.draw.rect(surface, colors["neon_cyan"], glow_rect, 2, border_radius=4)

        # Draw typed portion (green)
        current_x = x
        if self.typed_chars:
            typed_surf = font.render(self.typed_chars, True, colors["typed_green"])
            surface.blit(typed_surf, (current_x, y))
            current_x += typed_surf.get_width()

        # Draw wrong character (red) if any
        if self.wrong_char:
            wrong_surf = font.render(self.wrong_char, True, colors["neon_red"])
            surface.blit(wrong_surf, (current_x, y))
            current_x += wrong_surf.get_width()

        # Draw remaining portion (white/neon)
        remaining_start = len(self.typed_chars) + (1 if self.wrong_char else 0)
        remaining = self.text[remaining_start:]
        if remaining:
            rem_surf = font.render(remaining, True, colors["text_bright"])
            surface.blit(rem_surf, (current_x, y))

        # Draw cursor at current position (after typed + wrong char)
        if self.is_active and (pygame.time.get_ticks() // 500) % 2 == 0:
            cursor_x = current_x
            cursor_y = y
            cursor_h = self._height
            pygame.draw.line(surface, colors["cursor_white"], (cursor_x, cursor_y), (cursor_x, cursor_y + cursor_h), 2)

    def spawn_particles(self, particle_system: ParticleSystem, colors: dict) -> None:
        """Spawn explosion particles on completion."""
        if self.particles_spawned:
            return
        self.particles_spawned = True

        # Spawn particles at word center
        for _ in range(12):
            angle = random.uniform(0, 6.283)
            speed = random.uniform(80, 200)
            particle_system.add(
                self.x, self.y,
                angle, speed,
                random.choice([colors["neon_cyan"], colors["neon_green"], colors["neon_magenta"]]),
                random.uniform(0.4, 1.0)
            )

