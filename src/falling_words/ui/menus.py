"""
Menu states - Main menu, difficulty select, language select, settings, pause, game over, stats.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from falling_words.config import Colors
    from falling_words.main import Game


class MenuStateBase:
    """Base class for menu states with common functionality."""

    def __init__(self, game: Game) -> None:
        self.game = game
        self.asset_loader = game.asset_loader
        self.settings = game.settings
        self.font_title = self.asset_loader.get_font("title")
        self.font_large = self.asset_loader.get_font("pixel_large")
        self.font_medium = self.asset_loader.get_font("pixel")
        self.font_small = self.asset_loader.get_font("pixel_small")
        self.font_hud = self.asset_loader.get_font("hud")
        self.selected_index = 0
        self.animation_time = 0.0

    def enter(self, **kwargs) -> None:
        """Called when state becomes active."""
        pass

    def exit(self) -> None:
        """Called when leaving this state."""
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_index = (self.selected_index - 1) % len(self.menu_items)
                self.game.asset_loader.play_sfx("menu_nav")
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_index = (self.selected_index + 1) % len(self.menu_items)
                self.game.asset_loader.play_sfx("menu_nav")
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.game.asset_loader.play_sfx("menu_select")
                self.on_select(self.selected_index)
            elif event.key == pygame.K_ESCAPE:
                self.on_escape()

    def on_select(self, index: int) -> None:
        pass

    def on_escape(self) -> None:
        pass

    def update(self, dt: float) -> None:
        self.animation_time += dt

    def draw(self, surface: pygame.Surface) -> None:
        colors = self._get_colors()
        self._draw_background(surface, colors)
        self._draw_title(surface, colors)
        self._draw_menu_items(surface, colors)
        self._draw_footer(surface, colors)

    def _get_colors(self) -> Colors:
        from falling_words.config import Colors
        return Colors

    def _draw_background(self, surface: pygame.Surface, colors: Colors) -> None:
        surface.fill(colors.BG_DEEP)
        self._draw_grid(surface, colors)

    def _draw_grid(self, surface: pygame.Surface, colors: Colors) -> None:
        """Draw perspective grid background."""
        w, h = surface.get_size()
        time_offset = (self.animation_time * 30) % 60

        # Vertical lines (perspective)
        for i in range(-2, 10):
            x = (w // 2) + (i - 4) * 80
            y_top = h // 2 - 100 + int(time_offset)
            y_bot = h + 100
            alpha = max(30, 100 - abs(i - 4) * 15)
            color = (*colors.BG_GRID[:3], alpha)
            pygame.draw.line(surface, color, (x, y_top), (x, y_bot), 1)

        # Horizontal lines
        for i in range(8):
            y = h // 2 - 100 + i * 60 + int(time_offset)
            if y > h // 2 - 100:
                alpha = max(20, 80 - i * 10)
                color = (*colors.BG_GRID[:3], alpha)
                pygame.draw.line(surface, color, (0, y), (w, y), 1)

    def _draw_title(self, surface: pygame.Surface, colors: Colors) -> None:
        pass

    def _draw_menu_items(self, surface: pygame.Surface, colors: Colors) -> None:
        pass

    def _draw_footer(self, surface: pygame.Surface, colors: Colors) -> None:
        """Draw control hints."""
        hints = ["↑↓ NAVIGATE", "ENTER SELECT", "ESC BACK"]
        y = surface.get_height() - 60
        for i, hint in enumerate(hints):
            surf = self.font_small.render(hint, True, colors.TEXT_DIM)
            x = (surface.get_width() - surf.get_width()) // 2
            surface.blit(surf, (x, y + i * 20))


class MainMenuState(MenuStateBase):
    """Main menu state."""

    def __init__(self, game: Game) -> None:
        super().__init__(game)
        self.menu_items = [
            ("START GAME", "start"),
            ("DIFFICULTY", "difficulty"),
            ("LANGUAGE", "language"),
            ("STATISTICS", "stats"),
            ("SETTINGS", "settings"),
            ("QUIT", "quit"),
        ]

    def _draw_title(self, surface: pygame.Surface, colors: Colors) -> None:
        # Main title with glow effect
        title = "FALLING WORDS FOSS"
        title_surf = self.font_title.render(title, True, colors.NEON_CYAN)
        title_x = (surface.get_width() - title_surf.get_width()) // 2
        title_y = 80

        # Glow layers
        for offset, alpha in [(4, 30), (2, 60), (0, 255)]:
            glow_surf = self.font_title.render(title, True, (*colors.NEON_CYAN, alpha))
            surface.blit(glow_surf, (title_x + offset, title_y + offset))

        surface.blit(title_surf, (title_x, title_y))

        # Subtitle
        sub = "RETRO ARCADE TYPING TRAINER"
        sub_surf = self.font_small.render(sub, True, colors.TEXT_DIM)
        sub_x = (surface.get_width() - sub_surf.get_width()) // 2
        surface.blit(sub_surf, (sub_x, title_y + 50))

    def _draw_menu_items(self, surface: pygame.Surface, colors: Colors) -> None:
        start_y = 220
        spacing = 55

        for i, (_label, _) in enumerate(self.menu_items):
            y = start_y + i * spacing
            is_selected = i == self.selected_index

            # Selection indicator
            if is_selected:
                selector = "► " if int(self.animation_time * 4) % 2 == 0 else "  "
                color = colors.NEON_CYAN
            else:
                selector = "  "
                color = colors.TEXT_BRIGHT

            text = f"{selector}{self.menu_items[i][0]}"
            surf = self.font_medium.render(text, True, color)
            x = (surface.get_width() - surf.get_width()) // 2

            # Draw highlight bar FIRST (behind text)
            if is_selected:
                bar_rect = pygame.Rect(x - 20, y + 2, surf.get_width() + 40, surf.get_height() + 4)
                pygame.draw.rect(surface, (*colors.NEON_CYAN, 30), bar_rect)
                pygame.draw.rect(surface, colors.NEON_CYAN, bar_rect, 1)

            surface.blit(surf, (x, y))

    def on_select(self, index: int) -> None:
        _, action = self.menu_items[index]
        if action == "start":
            self.game.state_machine.change("playing")
        elif action == "difficulty":
            self.game.state_machine.change("difficulty_select")
        elif action == "language":
            self.game.state_machine.change("language_select")
        elif action == "stats":
            self.game.state_machine.change("stats")
        elif action == "settings":
            self.game.state_machine.change("settings")
        elif action == "quit":
            self.game.running = False

    def on_escape(self) -> None:
        pass  # ESC does nothing on main menu


class DifficultySelectState(MenuStateBase):
    """Difficulty selection menu."""

    def __init__(self, game: Game) -> None:
        super().__init__(game)
        self.difficulties = ["novice", "advanced", "beast"]
        self.menu_items = [
            ("BEGINNER (25 WPM)", "novice"),
            ("ADVANCED (50 WPM)", "advanced"),
            ("BEAST (135 WPM)", "beast"),
            ("BACK", "back"),
        ]
        self.selected_index = self.difficulties.index(self.settings.difficulty)

    def _draw_title(self, surface: pygame.Surface, colors: Colors) -> None:
        title = "SELECT DIFFICULTY"
        title_surf = self.font_title.render(title, True, colors.NEON_MAGENTA)
        title_x = (surface.get_width() - title_surf.get_width()) // 2
        surface.blit(title_surf, (title_x, 80))

    def _draw_menu_items(self, surface: pygame.Surface, colors: Colors) -> None:
        from falling_words.config import DIFFICULTY_PROFILES

        start_y = 180
        spacing = 60

        for i, (_label, key) in enumerate(self.menu_items):
            y = start_y + i * spacing
            is_selected = i == self.selected_index

            if key == "back":
                color = colors.TEXT_DIM if not is_selected else colors.NEON_CYAN
                text = "← BACK"
                surf = self.font_medium.render(text, True, color)
                x = (surface.get_width() - surf.get_width()) // 2

                # Highlight bar FIRST
                if is_selected:
                    bar_rect = pygame.Rect(x - 20, y - 5, surf.get_width() + 40, surf.get_height() + 10)
                    pygame.draw.rect(surface, (*colors.NEON_CYAN, 30), bar_rect)
                    pygame.draw.rect(surface, colors.NEON_CYAN, bar_rect, 2)

                surface.blit(surf, (x, y))
                continue

            profile = DIFFICULTY_PROFILES[key]
            diff_color = profile.color

            # Difficulty name (left side)
            name_text = profile.key.upper()
            name_surf = self.font_large.render(name_text, True, diff_color if is_selected else colors.TEXT_BRIGHT)

            # Parameters (right side)
            params_text = f"TARGET: {profile.target_max_wpm} WPM  |  LIVES: {profile.lives}  |  SCORE MULT: {profile.score_multiplier:.1f}x"
            params_surf = self.font_small.render(params_text, True, colors.NEON_GREEN)

            # Layout: name left, params right with gap
            gap = 40
            total_width = name_surf.get_width() + gap + params_surf.get_width()
            name_x = (surface.get_width() - total_width) // 2
            params_x = name_x + name_surf.get_width() + gap

            # Highlight bar FIRST - covers both name and params
            if is_selected:
                bar_rect = pygame.Rect(name_x - 20, y - 5, total_width + 40, max(name_surf.get_height(), params_surf.get_height()) + 10)
                pygame.draw.rect(surface, (*diff_color, 30), bar_rect)
                pygame.draw.rect(surface, diff_color, bar_rect, 2)

            # Center vertically
            name_y = y + (max(name_surf.get_height(), params_surf.get_height()) - name_surf.get_height()) // 2
            params_y = y + (max(name_surf.get_height(), params_surf.get_height()) - params_surf.get_height()) // 2

            surface.blit(name_surf, (name_x, name_y))
            surface.blit(params_surf, (params_x, params_y))

    def on_select(self, index: int) -> None:
        _, action = self.menu_items[index]
        if action == "back":
            self.game.state_machine.change("main_menu")
        else:
            from falling_words.config import Difficulty
            self.settings.set_difficulty(Difficulty(action))
            self.game.state_machine.change("main_menu")

    def on_escape(self) -> None:
        self.game.state_machine.change("main_menu")


class LanguageSelectState(MenuStateBase):
    """Language selection menu."""

    def __init__(self, game: Game) -> None:
        super().__init__(game)
        self.languages = ["en", "ru", "mixed"]
        self.menu_items = [
            ("ENGLISH", "en"),
            ("РУССКИЙ", "ru"),
            ("MIXED", "mixed"),
            ("BACK", "back"),
        ]
        self.selected_index = self.languages.index(self.settings.language)

    def _draw_title(self, surface: pygame.Surface, colors: Colors) -> None:
        title = "SELECT LANGUAGE"
        title_surf = self.font_title.render(title, True, colors.NEON_GREEN)
        title_x = (surface.get_width() - title_surf.get_width()) // 2
        surface.blit(title_surf, (title_x, 80))

    def _draw_menu_items(self, surface: pygame.Surface, colors: Colors) -> None:
        from falling_words.config import Language

        start_y = 180
        spacing = 70

        for i, (_label, key) in enumerate(self.menu_items):
            y = start_y + i * spacing
            is_selected = i == self.selected_index

            if key == "back":
                color = colors.TEXT_DIM if not is_selected else colors.NEON_CYAN
                text = "← BACK"
                surf = self.font_medium.render(text, True, color)
                x = (surface.get_width() - surf.get_width()) // 2

                if is_selected:
                    bar_rect = pygame.Rect(x - 20, y - 5, surf.get_width() + 40, surf.get_height() + 10)
                    pygame.draw.rect(surface, (*colors.NEON_GREEN, 30), bar_rect)
                    pygame.draw.rect(surface, colors.NEON_GREEN, bar_rect, 2)

                surface.blit(surf, (x, y))
                continue

            lang = Language(key)
            color = colors.NEON_GREEN if is_selected else colors.TEXT_BRIGHT

            text = lang.label
            surf = self.font_hud.render(text, True, color)
            x = (surface.get_width() - surf.get_width()) // 2

            if is_selected:
                bar_rect = pygame.Rect(x - 20, y - 5, surf.get_width() + 40, surf.get_height() + 10)
                pygame.draw.rect(surface, (*colors.NEON_GREEN, 30), bar_rect)
                pygame.draw.rect(surface, colors.NEON_GREEN, bar_rect, 2)

            surface.blit(surf, (x, y))

    def on_select(self, index: int) -> None:
        _, action = self.menu_items[index]
        if action == "back":
            self.game.state_machine.change("main_menu")
        else:
            from falling_words.config import Language
            self.settings.set_language(Language(action))
            self.game.state_machine.change("main_menu")

    def on_escape(self) -> None:
        self.game.state_machine.change("main_menu")


class SettingsState(MenuStateBase):
    """Settings menu."""

    def __init__(self, game: Game) -> None:
        super().__init__(game)
        self.menu_items = [
            ("FULLSCREEN", "fullscreen", lambda: "ON" if self.settings.fullscreen else "OFF"),
            ("SHOW FPS", "fps", lambda: "ON" if self.settings.show_fps else "OFF"),
            ("CRT EFFECT", "crt", lambda: "ON" if self.settings.crt_enabled else "OFF"),
            ("SFX VOLUME", "sfx", lambda: f"{int(self.settings.sfx_volume * 100)}%"),
            ("MUSIC VOLUME", "music", lambda: f"{int(self.settings.music_volume * 100)}%"),
            ("BACK", "back", lambda: ""),
        ]
        self.editing_index = -1

    def _draw_title(self, surface: pygame.Surface, colors: Colors) -> None:
        title = "SETTINGS"
        title_surf = self.font_title.render(title, True, colors.NEON_ORANGE)
        title_x = (surface.get_width() - title_surf.get_width()) // 2
        surface.blit(title_surf, (title_x, 60))

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.editing_index >= 0:
            self._handle_edit_event(event)
            return

        super().handle_event(event)

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                idx = self.selected_index
                if idx == 0:  # fullscreen toggle
                    self._toggle_setting(idx, event.key == pygame.K_RIGHT)
                elif idx == 1:  # fps toggle
                    self._toggle_setting(idx, event.key == pygame.K_RIGHT)
                elif idx == 2:  # crt toggle
                    self._toggle_setting(idx, event.key == pygame.K_RIGHT)
                elif idx in (3, 4):  # volume sliders
                    self._adjust_volume(idx, 0.1 if event.key == pygame.K_RIGHT else -0.1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.selected_index in (3, 4):
                self.editing_index = self.selected_index

    def _handle_edit_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.editing_index = -1
            elif event.key == pygame.K_LEFT:
                self._adjust_volume(self.editing_index, -0.1)
            elif event.key == pygame.K_RIGHT:
                self._adjust_volume(self.editing_index, 0.1)

    def _toggle_setting(self, index: int, value: bool) -> None:
        _, key, _ = self.menu_items[index]
        if key == "fullscreen":
            self.settings.fullscreen = value
            self.game._apply_settings()
        elif key == "fps":
            self.settings.show_fps = value
        elif key == "crt":
            self.settings.crt_enabled = value
        self.settings.save()
        self.game.asset_loader.play_sfx("menu_select")

    def _adjust_volume(self, index: int, delta: float) -> None:
        _, key, _ = self.menu_items[index]
        if key == "sfx":
            self.settings.sfx_volume = max(0.0, min(1.0, self.settings.sfx_volume + delta))
        elif key == "music":
            self.settings.music_volume = max(0.0, min(1.0, self.settings.music_volume + delta))
        self.settings.save()
        self.game.audio_system.update_volumes()

    def _draw_menu_items(self, surface: pygame.Surface, colors: Colors) -> None:
        start_y = 150
        spacing = 50

        for i, (label, key, getter) in enumerate(self.menu_items):
            y = start_y + i * spacing
            is_selected = i == self.selected_index
            is_editing = i == self.editing_index

            if key == "back":
                color = colors.TEXT_DIM if not is_selected else colors.NEON_CYAN
                text = "← BACK"
                surf = self.font_medium.render(text, True, color)
                x = (surface.get_width() - surf.get_width()) // 2

                if is_selected:
                    bar_rect = pygame.Rect(x - 10, y - 2, surf.get_width() + 20, surf.get_height() + 4)
                    pygame.draw.rect(surface, (*colors.NEON_CYAN, 30), bar_rect)
                    pygame.draw.rect(surface, colors.NEON_CYAN, bar_rect, 1)

                surface.blit(surf, (x, y))
                continue

            value = getter()
            color = colors.NEON_CYAN if is_selected or is_editing else colors.TEXT_BRIGHT

            # Label
            label_surf = self.font_medium.render(label, True, color)
            label_x = surface.get_width() // 2 - 250
            surface.blit(label_surf, (label_x, y))

            # Value
            if is_editing:
                value_text = f"◄ {value} ►"
                value_color = colors.NEON_ORANGE
            else:
                value_text = value
                value_color = color

            value_surf = self.font_medium.render(value_text, True, value_color)
            value_x = surface.get_width() // 2 + 50

            # Ensure label doesn't overlap value
            gap = 20
            label_end = label_x + label_surf.get_width()
            if label_end + gap > value_x:
                # Shift label left to fit
                label_x = value_x - gap - label_surf.get_width()
                if label_x < 20:
                    label_x = 20

            # Selection highlight — ДО текста, чтобы не перекрывать его
            if is_selected and not is_editing:
                bar_value_end = value_x + value_surf.get_width()
                bar_w = (bar_value_end - label_x) + 20
                bar_rect = pygame.Rect(label_x - 10, y - 2, bar_w, max(label_surf.get_height(), value_surf.get_height()) + 4)
                pygame.draw.rect(surface, (*colors.NEON_CYAN, 30), bar_rect)
                pygame.draw.rect(surface, colors.NEON_CYAN, bar_rect, 1)

            surface.blit(label_surf, (label_x, y))
            surface.blit(value_surf, (value_x, y))

    def on_select(self, index: int) -> None:
        _, action, _ = self.menu_items[index]
        if action == "back":
            self.game.state_machine.change("main_menu")
        elif action in ("fullscreen", "fps", "crt"):
            attr_map = {
                "fullscreen": "fullscreen",
                "fps": "show_fps",
                "crt": "crt_enabled",
            }
            attr = attr_map[action]
            current = getattr(self.settings, attr)
            self._toggle_setting(index, not current)

    def on_escape(self) -> None:
        if self.editing_index >= 0:
            self.editing_index = -1
        else:
            self.game.state_machine.change("main_menu")


class PauseState(MenuStateBase):
    """Pause menu overlay."""

    def __init__(self, game: Game) -> None:
        super().__init__(game)
        self.menu_items = [
            ("RESUME", "resume"),
            ("RESTART", "restart"),
            ("SETTINGS", "settings"),
            ("MAIN MENU", "menu"),
        ]

    def _draw_title(self, surface: pygame.Surface, colors: Colors) -> None:
        # Semi-transparent overlay
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((*colors.BG_DEEP[:3], 200))
        surface.blit(overlay, (0, 0))

        title = "PAUSED"
        title_surf = self.font_title.render(title, True, colors.NEON_YELLOW)
        title_x = (surface.get_width() - title_surf.get_width()) // 2
        surface.blit(title_surf, (title_x, 150))

    def _draw_menu_items(self, surface: pygame.Surface, colors: Colors) -> None:
        start_y = 280
        spacing = 60

        for i, (label, _) in enumerate(self.menu_items):
            y = start_y + i * spacing
            is_selected = i == self.selected_index

            color = colors.NEON_CYAN if is_selected else colors.TEXT_BRIGHT
            selector = "► " if is_selected else "  "
            text = f"{selector}{label}"

            surf = self.font_large.render(text, True, color)
            x = (surface.get_width() - surf.get_width()) // 2

            if is_selected:
                bar_rect = pygame.Rect(x - 20, y - 5, surf.get_width() + 40, surf.get_height() + 10)
                pygame.draw.rect(surface, (*colors.NEON_CYAN, 30), bar_rect)
                pygame.draw.rect(surface, colors.NEON_CYAN, bar_rect, 2)

            surface.blit(surf, (x, y))

    def on_select(self, index: int) -> None:
        _, action = self.menu_items[index]
        if action == "resume":
            self.game.state_machine.pop()
        elif action == "restart":
            self.game.state_machine.pop()
            self.game.state_machine.change("playing")
        elif action == "settings":
            self.game.state_machine.push("settings")
        elif action == "menu":
            self.game.state_machine.change("main_menu")

    def on_escape(self) -> None:
        self.game.state_machine.pop()


class GameOverState(MenuStateBase):
    """Game over screen."""

    def __init__(self, game: Game, stats: dict) -> None:
        super().__init__(game)
        self.stats = stats
        self.menu_items = [
            ("PLAY AGAIN", "retry"),
            ("MAIN MENU", "menu"),
        ]
        self.animation_phase = 0
        self.animation_timer = 0.0

    def enter(self, **kwargs) -> None:
        """Receive final stats from the playing state."""
        super().enter(**kwargs)
        if "stats" in kwargs:
            self.stats = kwargs["stats"]
        # Restart glitch animation for each game over
        self.animation_phase = 0
        self.animation_timer = 0.0

    def _draw_title(self, surface: pygame.Surface, colors: Colors) -> None:
        # Game Over text with animation
        if self.animation_phase == 0:
            # Glitch effect
            if int(self.animation_timer * 20) % 3 == 0:
                return

        title = "GAME OVER"
        title_surf = self.font_title.render(title, True, colors.NEON_RED)
        title_x = (surface.get_width() - title_surf.get_width()) // 2
        surface.blit(title_surf, (title_x, 100))

    def _draw_menu_items(self, surface: pygame.Surface, colors: Colors) -> None:
        # Stats panel
        panel_y = 200
        panel_h = 220
        panel_w = 500
        panel_x = (surface.get_width() - panel_w) // 2

        # Panel background
        pygame.draw.rect(surface, (*colors.BG_DEEP[:3], 220), (panel_x, panel_y, panel_w, panel_h))
        pygame.draw.rect(surface, colors.NEON_MAGENTA, (panel_x, panel_y, panel_w, panel_h), 2)

        # Stats
        stats_lines = [
            f"SCORE: {self.stats.get('score', 0):,}",
            f"MAX COMBO: {self.stats.get('max_combo', 0)}",
            f"WPM: {self.stats.get('current_wpm', 0):.0f} (PEAK: {self.stats.get('peak_wpm', 0):.0f})",
            f"ACCURACY: {self.stats.get('accuracy', 0):.1f}%",
            f"WORDS TYPED: {self.stats.get('words_typed', 0)}",
            f"TIME: {self.stats.get('duration', 0)}s",
        ]

        for i, line in enumerate(stats_lines):
            color = colors.TEXT_BRIGHT
            if "SCORE" in line:
                color = colors.NEON_GREEN
            elif "COMBO" in line:
                color = colors.NEON_ORANGE
            surf = self.font_medium.render(line, True, color)
            x = panel_x + (panel_w - surf.get_width()) // 2
            surface.blit(surf, (x, panel_y + 20 + i * 28))

        # High score check
        if self.stats.get('score', 0) >= self.stats.get('high_score', 0) and self.stats.get('score', 0) > 0:
            hs_text = "NEW HIGH SCORE!"
            hs_surf = self.font_large.render(hs_text, True, colors.NEON_YELLOW)
            hs_x = (surface.get_width() - hs_surf.get_width()) // 2
            # Blink
            if int(self.animation_timer * 3) % 2 == 0:
                surface.blit(hs_surf, (hs_x, panel_y + panel_h + 20))

        # Menu items
        start_y = panel_y + panel_h + 80
        spacing = 55

        for i, (label, _) in enumerate(self.menu_items):
            y = start_y + i * spacing
            is_selected = i == self.selected_index

            color = colors.NEON_CYAN if is_selected else colors.TEXT_BRIGHT
            selector = "► " if is_selected else "  "
            text = f"{selector}{label}"

            surf = self.font_large.render(text, True, color)
            x = (surface.get_width() - surf.get_width()) // 2

            if is_selected:
                bar_rect = pygame.Rect(x - 20, y - 5, surf.get_width() + 40, surf.get_height() + 10)
                pygame.draw.rect(surface, (*colors.NEON_CYAN, 30), bar_rect)
                pygame.draw.rect(surface, colors.NEON_CYAN, bar_rect, 2)

            surface.blit(surf, (x, y))

    def update(self, dt: float) -> None:
        super().update(dt)
        self.animation_timer += dt
        if self.animation_timer > 0.5:
            self.animation_phase = 1

    def on_select(self, index: int) -> None:
        _, action = self.menu_items[index]
        if action == "retry":
            self.game.state_machine.change("playing")
        elif action == "menu":
            self.game.state_machine.change("main_menu")

    def on_escape(self) -> None:
        self.game.state_machine.change("main_menu")


class StatsState(MenuStateBase):
    """Statistics screen."""

    def __init__(self, game: Game) -> None:
        super().__init__(game)
        self.tab = 0  # 0: overview, 1: by difficulty, 2: recent runs
        self.tabs = ["OVERVIEW", "BY DIFFICULTY", "RECENT RUNS"]

    def _draw_title(self, surface: pygame.Surface, colors: Colors) -> None:
        title = "STATISTICS"
        title_surf = self.font_title.render(title, True, colors.NEON_CYAN)
        title_x = (surface.get_width() - title_surf.get_width()) // 2
        surface.blit(title_surf, (title_x, 40))

    def _draw_menu_items(self, surface: pygame.Surface, colors: Colors) -> None:
        y = 110
        total_width = 0
        tab_surfs = []

        for i, tab in enumerate(self.tabs):
            color = colors.NEON_CYAN if i == self.tab else colors.TEXT_DIM
            surf = self.font_medium.render(tab, True, color)
            tab_surfs.append(surf)
            total_width += surf.get_width() + 40

        start_x = (surface.get_width() - total_width) // 2
        x = start_x

        for i, surf in enumerate(tab_surfs):
            tab_y = y
            if i == self.tab:
                # Active tab indicator
                bar_rect = pygame.Rect(x - 10, tab_y + surf.get_height() + 4, surf.get_width() + 20, 3)
                pygame.draw.rect(surface, colors.NEON_CYAN, bar_rect)
            surface.blit(surf, (x, tab_y))
            x += surf.get_width() + 40

        if self.tab == 0:
            self._draw_overview(surface, colors)
        elif self.tab == 1:
            self._draw_by_difficulty(surface, colors)
        else:
            self._draw_recent(surface, colors)

    def _draw_overview(self, surface: pygame.Surface, colors: Colors) -> None:
        summary = self.game.stats_manager.get_summary()

        lines = [
            f"TOTAL RUNS:     {summary.total_runs}",
            f"BEST SCORE:     {summary.best_score:,}",
            f"AVG WPM:        {summary.avg_wpm:.1f}",
            f"AVG ACCURACY:   {summary.avg_accuracy:.1f}%",
            f"TOTAL WORDS:    {summary.total_words:,}",
            f"TOTAL TIME:     {self._format_time(summary.total_time)}",
            f"BEST WPM:       {summary.best_wpm:.1f}",
            f"BEST COMBO:     {summary.best_combo}",
            f"FAV DIFFICULTY: {summary.favorite_difficulty.upper()}",
            f"FAV LANGUAGE:   {summary.favorite_language.upper()}",
        ]

        start_y = 180
        for i, line in enumerate(lines):
            label, value = line.split(":", 1)
            label_surf = self.font_medium.render(label + ":", True, colors.TEXT_DIM)
            value_surf = self.font_medium.render(value.strip(), True, colors.NEON_GREEN)
            x = (surface.get_width() - label_surf.get_width() - value_surf.get_width() - 20) // 2
            surface.blit(label_surf, (x, start_y + i * 35))
            surface.blit(value_surf, (x + label_surf.get_width() + 20, start_y + i * 35))

    def _draw_by_difficulty(self, surface: pygame.Surface, colors: Colors) -> None:
        from falling_words.config import Difficulty

        difficulties = [Difficulty.NOVICE, Difficulty.ADVANCED, Difficulty.BEAST]
        start_y = 180

        for diff in difficulties:
            stats = self.game.stats_manager.get_difficulty_stats(diff.value)
            if not stats:
                continue

            from falling_words.config import DIFFICULTY_PROFILES
            profile = DIFFICULTY_PROFILES[diff.value]
            diff_color = profile.color

            # Difficulty header
            header = f"{profile.label} ({profile.target_max_wpm} WPM)"
            header_surf = self.font_large.render(header, True, diff_color)
            hx = (surface.get_width() - header_surf.get_width()) // 2
            surface.blit(header_surf, (hx, start_y))
            start_y += 40

            lines = [
                f"RUNS:       {stats['runs']}",
                f"BEST SCORE: {stats['best_score']:,}",
                f"AVG SCORE:  {stats['avg_score']:,.0f}",
                f"BEST WPM:   {stats['best_wpm']:.1f}",
                f"AVG WPM:    {stats['avg_wpm']:.1f}",
                f"AVG ACC:    {stats['avg_accuracy']:.1f}%",
                f"BEST COMBO: {stats['best_combo']}",
            ]

            for line in lines:
                label, value = line.split(":", 1)
                label_surf = self.font_small.render(label + ":", True, colors.TEXT_DIM)
                value_surf = self.font_small.render(value.strip(), True, colors.TEXT_BRIGHT)
                x = (surface.get_width() - label_surf.get_width() - value_surf.get_width() - 20) // 2
                surface.blit(label_surf, (x, start_y))
                surface.blit(value_surf, (x + label_surf.get_width() + 20, start_y))
                start_y += 25

            start_y += 20

    def _draw_recent(self, surface: pygame.Surface, colors: Colors) -> None:
        runs = self.game.stats_manager.get_recent_runs(10)
        if not runs:
            text = "NO RUNS YET"
            surf = self.font_large.render(text, True, colors.TEXT_DIM)
            x = (surface.get_width() - surf.get_width()) // 2
            surface.blit(surf, (x, 250))
            return

        # Table header
        headers = ["#", "DIFF", "LANG", "SCORE", "WPM", "ACC", "COMBO", "TIME"]
        col_widths = [30, 80, 60, 80, 60, 60, 60, 60]
        start_x = (surface.get_width() - sum(col_widths)) // 2
        y = 180

        # Header row
        x = start_x
        for i, header in enumerate(headers):
            surf = self.font_small.render(header, True, colors.NEON_CYAN)
            surface.blit(surf, (x + (col_widths[i] - surf.get_width()) // 2, y))
            x += col_widths[i]

        y += 25
        pygame.draw.line(surface, colors.NEON_CYAN, (start_x, y), (start_x + sum(col_widths), y), 1)
        y += 5

        # Data rows
        for idx, run in enumerate(runs):
            x = start_x
            values = [
                str(idx + 1),
                run.difficulty[:4].upper(),
                run.language.upper(),
                f"{run.score:,}",
                f"{run.wpm:.0f}",
                f"{run.accuracy * 100:.0f}%",
                str(run.max_combo),
                self._format_time(run.duration_seconds),
            ]

            row_color = colors.NEON_GREEN if idx == 0 else colors.TEXT_BRIGHT

            for i, value in enumerate(values):
                surf = self.font_small.render(value, True, row_color)
                surface.blit(surf, (x + (col_widths[i] - surf.get_width()) // 2, y))
                x += col_widths[i]

            y += 25

    def _draw_footer(self, surface: pygame.Surface, colors: Colors) -> None:
        hints = ["← → SWITCH TABS", "ESC BACK"]
        y = surface.get_height() - 60
        for i, hint in enumerate(hints):
            surf = self.font_small.render(hint, True, colors.TEXT_DIM)
            x = (surface.get_width() - surf.get_width()) // 2
            surface.blit(surf, (x, y + i * 20))

    def _format_time(self, seconds: int) -> str:
        m = seconds // 60
        s = seconds % 60
        h = m // 60
        m = m % 60
        if h > 0:
            return f"{h}h {m}m"
        return f"{m}m {s}s"

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.tab = (self.tab - 1) % len(self.tabs)
                self.game.asset_loader.play_sfx("menu_nav")
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.tab = (self.tab + 1) % len(self.tabs)
                self.game.asset_loader.play_sfx("menu_nav")
            elif event.key == pygame.K_ESCAPE:
                self.game.state_machine.change("main_menu")
