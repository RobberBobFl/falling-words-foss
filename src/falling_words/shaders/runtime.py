"""
Shader runtime - GPU (GLSL) compilation and CPU-based CRT post-processing.
"""

from __future__ import annotations

import logging
import random
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from falling_words.assets.loader import AssetLoader


logger = logging.getLogger(__name__)


class ShaderProgram:
    """Wrapper for a compiled shader program."""

    def __init__(self, vertex_src: str, fragment_src: str) -> None:
        self.program = None
        self._compile(vertex_src, fragment_src)

    def _compile(self, vertex_src: str, fragment_src: str) -> None:
        """Compile shader program."""
        if not hasattr(pygame, "shaders"):
            logger.warning("pygame.shaders not available — CRT GPU shaders disabled")
            self.program = None
            return
        try:
            self.program = pygame.shaders.ShaderProgram(vertex_src, fragment_src)
        except Exception as e:
            logger.warning("Shader compilation failed: %s", e)
            self.program = None

    def use(self) -> None:
        """Use this shader program."""
        if self.program:
            self.program.use()

    def set_uniform(self, name: str, value) -> None:
        """Set a uniform value."""
        if self.program:
            try:
                self.program.set_uniform(name, value)
            except Exception:
                pass

    def is_valid(self) -> bool:
        return self.program is not None


class ShaderManager:
    """Manages shader programs and CPU-based CRT post-processing."""

    def __init__(self, asset_loader: AssetLoader) -> None:
        self.asset_loader = asset_loader
        self.shaders: dict[str, ShaderProgram] = {}
        self._load_shaders()

        self._scanline_cache: dict[tuple, pygame.Surface] = {}
        self._vignette_cache: dict[tuple, pygame.Surface] = {}
        self._last_vignette_size: tuple[int, int] = (0, 0)

    def _load_shaders(self) -> None:
        """Load and compile all shaders."""
        crt_src = self.asset_loader.get_shader("crt")
        if crt_src:
            vertex_src = """
            #version 330 core
            in vec2 position;
            in vec2 texcoord;
            out vec2 v_texcoord;
            void main() {
                v_texcoord = texcoord;
                gl_Position = vec4(position, 0.0, 1.0);
            }
            """
            self.shaders["crt"] = ShaderProgram(vertex_src, crt_src)

    def get_shader(self, name: str) -> ShaderProgram | None:
        return self.shaders.get(name)

    def apply_crt(self, surface: pygame.Surface, time: float, settings: dict) -> pygame.Surface:
        scanline_intensity = max(0.0, settings.get("scanline_intensity", 0.3))
        vignette_intensity = max(0.0, settings.get("vignette_intensity", 0.5))
        noise_intensity = max(0.0, settings.get("noise_intensity", 0.05))

        if scanline_intensity > 0:
            self._draw_scanlines(surface, scanline_intensity)
        if vignette_intensity > 0:
            self._draw_vignette(surface, vignette_intensity)
        if noise_intensity > 0:
            self._draw_noise(surface, noise_intensity)

        return surface

    def _draw_scanlines(self, surface: pygame.Surface, intensity: float) -> None:
        w, h = surface.get_size()
        key = (w, h, round(intensity, 2))
        if key not in self._scanline_cache:
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            alpha = int(255 * intensity * 0.35)
            overlay.fill((0, 0, 0, 0))
            for y in range(0, h, 2):
                overlay.fill((0, 0, 0, alpha), (0, y, w, 1))
            self._scanline_cache[key] = overlay
        surface.blit(self._scanline_cache[key], (0, 0))

    def _draw_vignette(self, surface: pygame.Surface, intensity: float) -> None:
        w, h = surface.get_size()
        if self._last_vignette_size != (w, h):
            self._vignette_cache.clear()
            self._last_vignette_size = (w, h)

        key = (w, h, round(intensity, 2))
        if key not in self._vignette_cache:
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            cx, cy = w // 2, h // 2
            max_dist = (cx * cx + cy * cy) ** 0.5
            scale = intensity * 0.7
            step = max(1, h // 60)
            for y in range(0, h, step):
                dy = (y - cy) / max_dist
                for x in range(0, w, step):
                    dx = (x - cx) / max_dist
                    dist = (dx * dx + dy * dy) ** 0.5
                    alpha = int(255 * min(1.0, dist * dist) * scale)
                    if alpha > 0:
                        overlay.fill((0, 0, 0, alpha), (x, y, step, step))
            self._vignette_cache[key] = overlay
        surface.blit(self._vignette_cache[key], (0, 0))

    def _draw_noise(self, surface: pygame.Surface, intensity: float) -> None:
        w, h = surface.get_size()
        count = int(w * h * intensity * 0.015)
        for _ in range(count):
            x = random.randint(0, w - 1)
            y = random.randint(0, h - 1)
            v = random.randint(0, 200)
            a = random.randint(5, 20)
            surface.set_at((x, y), (v, v, v, a))
