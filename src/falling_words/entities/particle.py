"""
Particle system for visual effects.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    pass


@dataclass(slots=True)
class Particle:
    """Single particle."""
    x: float
    y: float
    vx: float
    vy: float
    color: tuple[int, int, int]
    lifetime: float
    max_lifetime: float
    size: float = 2.0
    gravity: float = 0.0
    fade: bool = True

    def update(self, dt: float) -> bool:
        """Update particle. Returns True if still alive."""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.lifetime -= dt
        return self.lifetime > 0

    def draw(self, surface: pygame.Surface) -> None:
        """Draw particle."""
        if self.lifetime <= 0:
            return

        alpha = 255
        if self.fade:
            alpha = int(255 * (self.lifetime / self.max_lifetime))

        color = (*self.color[:3], alpha)
        size = max(1, int(self.size * (self.lifetime / self.max_lifetime)))

        # Draw as small circle/rect
        rect = pygame.Rect(int(self.x - size // 2), int(self.y - size // 2), size, size)
        pygame.draw.rect(surface, color, rect)


class ParticleSystem:
    """Manages all particles."""

    def __init__(self, max_particles: int = 200) -> None:
        self.particles: list[Particle] = []
        self.max_particles = max_particles

    def update(self, dt: float) -> None:
        """Update all particles."""
        self.particles = [p for p in self.particles if p.update(dt)]

    def draw(self, surface: pygame.Surface) -> None:
        """Draw all particles."""
        for p in self.particles:
            p.draw(surface)

    def clear(self) -> None:
        self.particles.clear()

    def add(self, x: float, y: float, angle: float, speed: float, color: tuple[int, int, int], lifetime: float) -> None:
        """Add a single particle with given parameters."""
        if len(self.particles) >= self.max_particles:
            return
        self.particles.append(Particle(
            x=x, y=y,
            vx=math.cos(angle) * speed,
            vy=math.sin(angle) * speed,
            color=color,
            lifetime=lifetime,
            max_lifetime=lifetime,
            size=random.uniform(2, 4),
            gravity=50,
        ))
