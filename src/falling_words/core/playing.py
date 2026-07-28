"""
Playing state - main gameplay logic.
"""

from __future__ import annotations

import random
import time
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from falling_words.config import Colors
    from falling_words.entities.falling_word import FallingWord
    from falling_words.entities.particle import ParticleSystem
    from falling_words.entities.word_spawner import WordSpawner
    from falling_words.main import Game
    from falling_words.systems.audio_system import AudioSystem
    from falling_words.systems.difficulty_system import DifficultySystem
    from falling_words.systems.input_system import InputSystem
    from falling_words.systems.scoring_system import ScoringSystem


class PlayingState:
    """Main gameplay state."""

    def __init__(self, game: Game) -> None:
        self.game = game
        self.asset_loader = game.asset_loader
        self.settings = game.settings
        self.hud = game.hud

        # Colors
        self.colors: Colors = {
            "bg_deep": (0x0A, 0x0A, 0x1A),
            "bg_grid": (0x1A, 0x1A, 0x3A),
            "neon_cyan": (0x00, 0xFF, 0xFF),
            "neon_magenta": (0xFF, 0x00, 0xFF),
            "neon_green": (0x00, 0xFF, 0x88),
            "neon_orange": (0xFF, 0x88, 0x00),
            "neon_red": (0xFF, 0x22, 0x44),
            "neon_yellow": (0xFF, 0xFF, 0x00),
            "text_bright": (0xFF, 0xFF, 0xFF),
            "text_dim": (0x88, 0x88, 0xAA),
            "typed_green": (0x00, 0xFF, 0x88),
            "cursor_white": (0xFF, 0xFF, 0xFF),
        }

        # Systems (initialized in enter())
        self.difficulty_system: DifficultySystem | None = None
        self.scoring_system: ScoringSystem | None = None
        self.input_system: InputSystem | None = None
        self.audio_system: AudioSystem | None = None

        # Entities
        self.active_words: list[FallingWord] = []
        self.word_spawner: WordSpawner | None = None
        self.particle_system: ParticleSystem | None = None

        # Game state
        self.lives: int = 0
        self.max_lives: int = 0
        self.running: bool = True
        self.paused: bool = False
        self.elapsed_time: float = 0.0
        self.start_time: float = 0.0

        # Background
        self.stars: list[tuple[float, float, float]] = []  # x, y, speed
        self._init_background()

    def _init_background(self) -> None:
        """Initialize starfield background."""
        w, h = 1280, 720
        for _ in range(150):
            self.stars.append((
                random.uniform(0, w),
                random.uniform(0, h),
                random.uniform(0.5, 3.0)
            ))

    def enter(self, **kwargs) -> None:
        """Initialize new game."""
        from falling_words.config import DIFFICULTY_PROFILES, Language
        from falling_words.entities.particle import ParticleSystem
        from falling_words.entities.word_spawner import WordSpawner
        from falling_words.systems.difficulty_system import DifficultySystem
        from falling_words.systems.input_system import InputSystem
        from falling_words.systems.scoring_system import ScoringSystem

        # Get difficulty profile
        diff_key = self.settings.difficulty
        profile = DIFFICULTY_PROFILES[diff_key]

        # Initialize systems
        self.difficulty_system = DifficultySystem(profile)
        self.scoring_system = ScoringSystem(profile)
        self.input_system = InputSystem()
        self.input_system.scoring = self.scoring_system
        self.audio_system = self.game.audio_system

        # Load high score
        best = self.game.data_storage.get_best_score(diff_key)
        if best:
            self.scoring_system.high_score = best[0]

        # Initialize entities
        try:
            lang_enum = Language(self.settings.language)
        except ValueError:
            lang_enum = Language.MIXED
        self.word_spawner = WordSpawner(
            asset_loader=self.asset_loader,
            difficulty_profile=profile,
            language=lang_enum,
            screen_width=1280,
            screen_height=720,
        )
        self.particle_system = ParticleSystem()

        # Game state
        self.active_words.clear()
        self.lives = profile.lives
        self.max_lives = profile.lives
        self.running = True
        self.paused = False
        self.elapsed_time = 0.0
        self.start_time = time.time()

        # Start music for this game session
        self.audio_system.play_music()

    def exit(self) -> None:
        """Clean up on exit."""
        self.audio_system.stop_music()

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle input events."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.paused = not self.paused
                if self.paused:
                    self.audio_system.pause_music()
                    self.game.state_machine.push("pause")
                else:
                    self.audio_system.resume_music()
                return

        if self.paused:
            return

        # Handle typing input
        consumed, action, outcome = self.input_system.handle_event(event, self.active_words)

        if consumed:
            if action == "typed":
                # Play key press sound
                self.audio_system.play_sfx("key_press")
                # Check if completed a word
                self._check_word_completion()
            elif action == "confirm":
                self._confirm_word()
            elif action == "backspace":
                self.audio_system.play_sfx("key_press")

    def _check_word_completion(self) -> None:
        """Check if any word was completed by typing."""
        active_word = self.input_system.active_word
        if active_word and active_word.is_completed:
            # Word completed!
            time_taken = time.time() - active_word.spawn_time
            self.scoring_system.on_word_completed(active_word, time_taken)
            self.audio_system.play_sfx("word_complete")
            active_word.spawn_particles(self.particle_system, self.colors)
            self.active_words.remove(active_word)
            self.input_system.clear_buffer()

    def _confirm_word(self) -> None:
        """Confirm current word with Enter/Space."""
        active_word = self.input_system.active_word
        if active_word and active_word.is_completed:
            time_taken = time.time() - active_word.spawn_time
            self.scoring_system.on_word_completed(active_word, time_taken)
            self.audio_system.play_sfx("word_complete")
            active_word.spawn_particles(self.particle_system, self.colors)
            self.active_words.remove(active_word)
            self.input_system.clear_buffer()

    def update(self, dt: float) -> None:
        """Update game logic."""
        if self.paused or not self.running:
            return

        self.elapsed_time += dt
        self.difficulty_system.update(dt)

        # Update input system (key repeat)
        self.input_system.update(dt, self.active_words)

        # Update active words
        for word in self.active_words[:]:
            word.update(dt, 720)
            if word.is_missed:
                self._on_word_missed(word)
                self.active_words.remove(word)

        # Spawn new words
        new_word = self.word_spawner.update(dt, self.difficulty_system, self.active_words)
        if new_word:
            new_word.spawn_time = time.time()
            self.active_words.append(new_word)

        # Update particles
        self.particle_system.update(dt)

        # Update background stars
        self._update_stars(dt)

        # Check game over
        if self.lives <= 0:
            self._game_over()

    def _on_word_missed(self, word: FallingWord) -> None:
        """Handle missed word."""
        self.lives -= 1
        self.scoring_system.on_word_missed(word)
        self.audio_system.play_sfx("word_missed")
        word.spawn_particles(self.particle_system, self.colors)

    def _update_stars(self, dt: float) -> None:
        """Update starfield."""
        new_stars = []
        for x, y, speed in self.stars:
            y += speed * 50 * dt
            if y > 720:
                y = -10
                x = random.uniform(0, 1280)
            new_stars.append((x, y, speed))
        self.stars = new_stars

    def _game_over(self) -> None:
        """Handle game over."""
        self.running = False
        self.audio_system.play_sfx("game_over")
        self.audio_system.stop_music()

        # Save run
        stats = self.scoring_system.get_stats()
        stats["elapsed_time"] = self.elapsed_time
        self.game.data_storage.save_run(
            self.settings.difficulty,
            self.settings.language,
            stats
        )

        # Prepare game over stats
        game_over_stats = {
            "score": stats["score"],
            "max_combo": stats["max_combo"],
            "current_wpm": stats["current_wpm"],
            "peak_wpm": stats["peak_wpm"],
            "accuracy": stats["accuracy"],  # get_stats() already returns a percentage
            "words_typed": stats["words_typed"],
            "duration": int(self.elapsed_time),
            "high_score": self.scoring_system.high_score,
        }

        self.game.state_machine.change("game_over", stats=game_over_stats)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw game state."""
        colors = self.colors

        # Draw background
        self._draw_background(surface, colors)

        # Draw active words
        word_font = self.asset_loader.get_font("word")
        target_word = self.input_system.active_word
        for word in self.active_words:
            word.draw(surface, word_font, colors, is_target=(word is target_word))

        # Draw particles
        self.particle_system.draw(surface)

        # HUD drawn by Game.draw() — not here to avoid double-draw

    def _draw_background(self, surface: pygame.Surface, colors: dict) -> None:
        """Draw animated background."""
        w, h = surface.get_size()
        surface.fill(colors["bg_deep"])

        # Draw stars
        for x, y, speed in self.stars:
            alpha = int(100 + speed * 50)
            color = (*colors["text_bright"][:3], alpha)
            pygame.draw.circle(surface, color, (int(x), int(y)), max(1, int(speed)))

        # Draw grid
        self._draw_grid(surface, colors)

    def _draw_grid(self, surface: pygame.Surface, colors: dict) -> None:
        """Draw perspective grid."""
        w, h = surface.get_size()
        time_offset = (self.elapsed_time * 30) % 60

        # Vertical lines
        for i in range(-2, 10):
            x = (w // 2) + (i - 4) * 80
            y_top = h // 2 - 100 + int(time_offset)
            y_bot = h + 100
            alpha = max(30, 100 - abs(i - 4) * 15)
            color = (*colors["bg_grid"][:3], alpha)
            pygame.draw.line(surface, color, (x, y_top), (x, y_bot), 1)

        # Horizontal lines
        for i in range(8):
            y = h // 2 - 100 + i * 60 + int(time_offset)
            if y > h // 2 - 100:
                alpha = max(20, 80 - i * 10)
                color = (*colors["bg_grid"][:3], alpha)
                pygame.draw.line(surface, color, (0, y), (w, y), 1)

    @property
    def current_layout(self) -> str:
        """Get current keyboard layout indicator."""
        return self.input_system.current_layout
