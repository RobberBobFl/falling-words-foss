"""
HUD - Heads Up Display for gameplay.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from falling_words.assets.loader import AssetLoader
    from falling_words.core.playing import PlayingState


class HUD:
    """Game HUD showing score, WPM, combo, lives, etc."""

    def __init__(self, asset_loader: AssetLoader) -> None:
        self.asset_loader = asset_loader
        self.font_hud = asset_loader.get_font("hud")
        self.font_hud_large = asset_loader.get_font("hud_large")
        self.font_word = asset_loader.get_font("word")

        # Animation states
        self.combo_pop_timer: float = 0.0
        self.score_pop_timer: float = 0.0
        self.last_combo: int = 0

    def draw(self, surface: pygame.Surface, state: PlayingState, colors: dict | None = None) -> None:
        """Draw HUD elements."""
        if colors is None:
            colors = state.colors
        scoring = state.scoring_system
        difficulty = state.difficulty_system

        # Top bar background
        bar_height = 50
        bar_rect = pygame.Rect(0, 0, surface.get_width(), bar_height)
        pygame.draw.rect(surface, (*colors["bg_deep"][:3], 200), bar_rect)

        # Grid line at bottom of bar
        pygame.draw.line(surface, colors["bg_grid"], (0, bar_height), (surface.get_width(), bar_height), 1)

        # Left side: Score
        score_text = f"SCORE: {scoring.score:,}"
        score_surf = self.font_hud.render(score_text, True, colors["text_bright"])
        surface.blit(score_surf, (20, 12))

        # High score
        hs_text = f"BEST: {scoring.high_score:,}"
        hs_surf = self.font_hud_small.render(hs_text, True, colors["text_dim"])
        surface.blit(hs_surf, (20, 32))

        # Center: WPM (large)
        wpm_text = f"{scoring.current_wpm:.0f} WPM"
        wpm_color = colors["neon_green"] if scoring.current_wpm >= difficulty.get_current_wpm() * 0.8 else colors["text_bright"]
        wpm_surf = self.font_hud_large.render(wpm_text, True, wpm_color)
        wpm_x = (surface.get_width() - wpm_surf.get_width()) // 2
        surface.blit(wpm_surf, (wpm_x, 8))

        # Peak WPM
        peak_text = f"PEAK: {scoring.peak_wpm:.0f}"
        peak_surf = self.font_hud_small.render(peak_text, True, colors["text_dim"])
        peak_x = (surface.get_width() - peak_surf.get_width()) // 2
        surface.blit(peak_surf, (peak_x, 32))

        # Right side: Combo
        if scoring.combo > 1:
            combo_text = f"COMBO x{scoring.combo}"
            combo_color = colors["neon_orange"] if scoring.combo < 10 else colors["neon_magenta"]
            combo_surf = self.font_hud.render(combo_text, True, combo_color)
            combo_x = surface.get_width() - combo_surf.get_width() - 20
            surface.blit(combo_surf, (combo_x, 12))

            # Combo multiplier
            mult_text = f"{scoring.combo_multiplier:.1f}x"
            mult_surf = self.font_hud_small.render(mult_text, True, colors["text_dim"])
            surface.blit(mult_surf, (combo_x, 32))

        # Lives (bottom left area)
        self._draw_lives(surface, state, colors)

        # Difficulty indicator (bottom right)
        self._draw_difficulty_indicator(surface, state, colors)

        # Layout indicator (bottom center)
        self._draw_layout_indicator(surface, state, colors)

        # Progress bar (top, under bar)
        self._draw_progress_bar(surface, state, colors)

    def _draw_lives(self, surface: pygame.Surface, state: PlayingState, colors: dict) -> None:
        """Draw life indicators."""
        lives = state.lives
        max_lives = state.difficulty_system.get_lives()

        heart_size = 20
        spacing = 4
        start_x = 20
        y = surface.get_height() - 40

        for i in range(max_lives):
            x = start_x + i * (heart_size + spacing)
            if i < lives:
                # Filled heart
                pygame.draw.polygon(surface, colors["neon_red"], [
                    (x + heart_size // 2, y),
                    (x + heart_size, y + heart_size // 2),
                    (x + heart_size // 2, y + heart_size),
                    (x, y + heart_size // 2),
                ])
            else:
                # Empty heart outline
                pygame.draw.polygon(surface, colors["text_dim"], [
                    (x + heart_size // 2, y),
                    (x + heart_size, y + heart_size // 2),
                    (x + heart_size // 2, y + heart_size),
                    (x, y + heart_size // 2),
                ], 2)

    def _draw_difficulty_indicator(self, surface: pygame.Surface, state: PlayingState, colors: dict) -> None:
        """Draw current difficulty badge."""
        diff = state.difficulty_system.profile
        diff_text = diff.label
        diff_color = diff.color

        text_surf = self.font_hud_small.render(diff_text, True, diff_color)
        x = surface.get_width() - text_surf.get_width() - 20
        y = surface.get_height() - 30

        # Background
        bg_rect = pygame.Rect(x - 8, y - 4, text_surf.get_width() + 16, text_surf.get_height() + 8)
        pygame.draw.rect(surface, (*colors["bg_deep"][:3], 200), bg_rect)
        pygame.draw.rect(surface, diff_color, bg_rect, 1)

        surface.blit(text_surf, (x, y))

    def _draw_layout_indicator(self, surface: pygame.Surface, state: PlayingState, colors: dict) -> None:
        """Draw current language indicator (EN/RU)."""
        game_lang = state.settings.language  # "en", "ru", or "mixed"
        active_word = state.input_system.active_word

        # In mixed mode show the active word's language; otherwise the game language
        if game_lang == "mixed" and active_word:
            lang = active_word.language
        else:
            lang = game_lang

        layout_text = "RU" if lang == "ru" else "EN"
        layout_color = colors["neon_cyan"] if lang == "ru" else colors["neon_green"]

        text_surf = self.font_hud_small.render(layout_text, True, layout_color)
        x = (surface.get_width() - text_surf.get_width()) // 2
        y = surface.get_height() - 30
        surface.blit(text_surf, (x, y))

    def _draw_progress_bar(self, surface: pygame.Surface, state: PlayingState, colors: dict) -> None:
        """Draw difficulty progress bar."""
        progress = state.difficulty_system.get_progress()
        bar_width = surface.get_width() - 40
        bar_height = 4
        x = 20
        y = 50

        # Background
        bg_rect = pygame.Rect(x, y, bar_width, bar_height)
        pygame.draw.rect(surface, colors["bg_grid"], bg_rect)

        # Progress
        prog_width = int(bar_width * progress)
        prog_rect = pygame.Rect(x, y, prog_width, bar_height)
        diff_color = state.difficulty_system.profile.color
        pygame.draw.rect(surface, diff_color, prog_rect)

        # Glow effect
        if progress > 0:
            glow_surf = pygame.Surface((prog_width, bar_height + 2), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*diff_color, 100), glow_surf.get_rect())
            surface.blit(glow_surf, (x, y - 1))

    @property
    def font_hud_small(self) -> pygame.font.Font:
        return self.asset_loader.get_font("hud_small")
