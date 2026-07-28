"""
FALLING WORDS - Main Entry Point
Retro arcade typing trainer.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pygame

from falling_words.assets.loader import AssetLoader
from falling_words.config import (
    BASE_HEIGHT,
    BASE_WIDTH,
    TARGET_FPS,
    WINDOW_TITLE,
    Colors,
)
from falling_words.core.settings import Settings
from falling_words.core.state_machine import StateMachine
from falling_words.data.stats import StatsManager
from falling_words.data.storage import Storage
from falling_words.shaders.runtime import ShaderManager
from falling_words.ui.hud import HUD
from falling_words.ui.menus import MainMenuState


def get_asset_path(relative_path: str) -> str:
    """Get absolute path to asset, works for dev and PyInstaller."""
    if getattr(sys, "frozen", False):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).parent.parent.parent
    return str(base_path / relative_path)


class Game:
    """Main game class managing the window, loop, and state machine."""

    def __init__(self) -> None:
        # Initialize pygame
        pygame.init()
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.font.init()

        # Set up display with hardware acceleration
        flags = pygame.HWSURFACE | pygame.DOUBLEBUF | pygame.RESIZABLE
        self.screen = pygame.display.set_mode((BASE_WIDTH, BASE_HEIGHT), flags)
        pygame.display.set_caption(WINDOW_TITLE)

        # Try to set icon
        try:
            icon_path = get_asset_path("assets/icon.png")
            if os.path.exists(icon_path):
                pygame.display.set_icon(pygame.image.load(icon_path))
        except Exception:
            pass

        # Clock and timing
        self.clock = pygame.time.Clock()
        self.dt: float = 0.0
        self.running: bool = True

        # Render surface (base resolution) for scaling
        self.render_surface = pygame.Surface((BASE_WIDTH, BASE_HEIGHT), pygame.SRCALPHA)
        self.scale_factor: float = 1.0
        self.render_offset: tuple[int, int] = (0, 0)

        # Core systems
        self.data_storage = Storage()
        self.settings = Settings()
        self.settings.set_connection(self.data_storage.conn)
        self.data_storage.bind_settings(self.settings)
        self.asset_loader = AssetLoader(get_asset_path)
        self.state_machine = StateMachine()
        self.stats_manager = StatsManager(self.data_storage)

        # Load assets
        self.asset_loader.load_all()

        self.shader_manager = ShaderManager(self.asset_loader)
        self.hud = HUD(self.asset_loader)

        # Audio system (shared across all states)
        from falling_words.systems.audio_system import AudioSystem
        self.audio_system = AudioSystem(self.asset_loader, self.settings)

        # Initialize states
        self._init_states()

        # Apply settings
        self._apply_settings()

    def _init_states(self) -> None:
        """Register all game states."""
        from falling_words.core.playing import PlayingState
        from falling_words.ui.menus import (
            DifficultySelectState,
            GameOverState,
            LanguageSelectState,
            PauseState,
            SettingsState,
            StatsState,
        )

        self.state_machine.register("main_menu", MainMenuState(self))
        self.state_machine.register("difficulty_select", DifficultySelectState(self))
        self.state_machine.register("language_select", LanguageSelectState(self))
        self.state_machine.register("settings", SettingsState(self))
        self.state_machine.register("pause", PauseState(self))
        self.state_machine.register("game_over", GameOverState(self, {}))
        self.state_machine.register("stats", StatsState(self))
        self.state_machine.register("playing", PlayingState(self))

        # Start at main menu
        self.state_machine.change("main_menu")

    def _apply_settings(self) -> None:
        """Apply current settings to the game."""
        if self.settings.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF)
        else:
            self.screen = pygame.display.set_mode((BASE_WIDTH, BASE_HEIGHT), pygame.HWSURFACE | pygame.DOUBLEBUF | pygame.RESIZABLE)
        self._update_scale()

    def _update_scale(self) -> None:
        """Calculate scale factor for render surface to screen."""
        screen_w, screen_h = self.screen.get_size()
        scale_x = screen_w / BASE_WIDTH
        scale_y = screen_h / BASE_HEIGHT
        self.scale_factor = min(scale_x, scale_y)

        # Center the render surface
        scaled_w = int(BASE_WIDTH * self.scale_factor)
        scaled_h = int(BASE_HEIGHT * self.scale_factor)
        self.render_offset = ((screen_w - scaled_w) // 2, (screen_h - scaled_h) // 2)

    def handle_events(self) -> None:
        """Process all pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                if not self.settings.fullscreen:
                    self.screen = pygame.display.set_mode((event.w, event.h), pygame.HWSURFACE | pygame.DOUBLEBUF | pygame.RESIZABLE)
                    self._update_scale()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    self.settings.fullscreen = not self.settings.fullscreen
                    self._apply_settings()
                    self.settings.save()

            # Pass event to current state
            self.state_machine.handle_event(event)

    def update(self) -> None:
        """Update game logic."""
        self.state_machine.update(self.dt)

    def draw(self) -> None:
        """Render everything."""
        # Clear render surface
        self.render_surface.fill(Colors.BG_DEEP)

        # Let current state draw
        self.state_machine.draw(self.render_surface)

        # Draw HUD on top (if playing)
        if self.state_machine.current_state_name == "playing":
            self.hud.draw(self.render_surface, self.state_machine.current_state)

        # Apply CRT post-processing
        if self.settings.crt_enabled:
            crt_settings = {
                "scanline_intensity": 0.3,
                "vignette_intensity": 0.5,
                "noise_intensity": 0.05,
            }
            self.shader_manager.apply_crt(self.render_surface, pygame.time.get_ticks() / 1000.0, crt_settings)

        # Scale and blit to screen
        scaled = pygame.transform.scale(
            self.render_surface,
            (int(BASE_WIDTH * self.scale_factor), int(BASE_HEIGHT * self.scale_factor))
        )
        self.screen.fill(Colors.BG_DEEP)
        self.screen.blit(scaled, self.render_offset)

        # Debug FPS
        if self.settings.show_fps:
            fps_text = self.asset_loader.fonts["hud"].render(f"FPS: {int(self.clock.get_fps())}", True, Colors.NEON_GREEN)
            self.screen.blit(fps_text, (10, 10))

        pygame.display.flip()

    def run(self) -> int:
        """Main game loop."""
        while self.running:
            self.dt = self.clock.tick(TARGET_FPS) / 1000.0  # seconds
            self.handle_events()
            self.update()
            self.draw()

        self.data_storage.close()
        self.settings.close()
        pygame.quit()
        return 0


def main() -> int:
    """Entry point."""
    try:
        game = Game()
        return game.run()
    except Exception:
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
