"""
Game configuration constants.
All tunable parameters in one place for easy balancing.
"""

from dataclasses import dataclass
from enum import StrEnum
from typing import Final

# =============================================================================
# Display & Window
# =============================================================================
VIRTUAL_WIDTH: Final[int] = 1280
VIRTUAL_HEIGHT: Final[int] = 720
BASE_WIDTH: Final[int] = VIRTUAL_WIDTH
BASE_HEIGHT: Final[int] = VIRTUAL_HEIGHT
TARGET_FPS: Final[int] = 60
WINDOW_TITLE: Final[str] = "FALLING WORDS FOSS"

# =============================================================================
# Database
# =============================================================================
DB_FILENAME: Final[str] = "falling_words.db"

# =============================================================================
# Colors (Neon Palette)
# =============================================================================
class Colors:
    """Neon arcade color palette."""
    BG_DEEP = (0x0A, 0x0A, 0x1A)
    BG_GRID = (0x1A, 0x1A, 0x3A)
    NEON_CYAN = (0x00, 0xFF, 0xFF)
    NEON_MAGENTA = (0xFF, 0x00, 0xFF)
    NEON_GREEN = (0x00, 0xFF, 0x88)
    NEON_ORANGE = (0xFF, 0x88, 0x00)
    NEON_RED = (0xFF, 0x22, 0x44)
    NEON_YELLOW = (0xFF, 0xFF, 0x00)
    NEON_BLUE = (0x00, 0x88, 0xFF)
    TEXT_BRIGHT = (0xFF, 0xFF, 0xFF)
    TEXT_DIM = (0x88, 0x88, 0xAA)
    SCANLINE_DARK = (0x00, 0x00, 0x00, 0x40)
    VIGNETTE = (0x00, 0x00, 0x00, 0x60)

    @classmethod
    def difficulty_color(cls, difficulty: str) -> tuple[int, int, int]:
        return {
            "novice": cls.NEON_GREEN,
            "advanced": cls.NEON_CYAN,
            "beast": cls.NEON_MAGENTA,
        }.get(difficulty, cls.NEON_CYAN)


# =============================================================================
# Enums
# =============================================================================
class Difficulty(StrEnum):
    NOVICE = "novice"
    ADVANCED = "advanced"
    BEAST = "beast"

    @property
    def label(self) -> str:
        return {
            Difficulty.NOVICE: "НОВИЧОК",
            Difficulty.ADVANCED: "ПРОДВИНУТЫЙ",
            Difficulty.BEAST: "ЗВЕРЬ",
        }[self]



class Language(StrEnum):
    EN = "en"
    RU = "ru"
    MIXED = "mixed"

    @property
    def label(self) -> str:
        return {
            Language.EN: "ENGLISH",
            Language.RU: "РУССКИЙ",
            Language.MIXED: "MIXED",
        }[self]


# =============================================================================
# Difficulty Profiles
# =============================================================================
@dataclass(frozen=True, slots=True)
class DifficultyProfile:
    """Complete difficulty configuration."""
    key: str
    label: str  # English description
    color: tuple[int, int, int]
    target_max_wpm: int
    base_wpm: int
    max_wpm: int
    time_to_max_sec: float
    speed_curve_exp: float
    spawn_curve_exponent: float
    spawn_interval_range: tuple[float, float]
    max_words_on_screen: int
    lives: int
    score_multiplier: float


DIFFICULTY_PROFILES: Final[dict[str, DifficultyProfile]] = {
    "novice": DifficultyProfile(
        key="novice",
        label="BEGINNER",
        color=Colors.NEON_GREEN,
        target_max_wpm=25,
        base_wpm=8,
        max_wpm=25,
        time_to_max_sec=120.0,
        speed_curve_exp=1.2,
        spawn_curve_exponent=1.2,
        spawn_interval_range=(3.0, 0.8),
        max_words_on_screen=4,
        lives=3,
        score_multiplier=1.0,
    ),
    "advanced": DifficultyProfile(
        key="advanced",
        label="ADVANCED",
        color=Colors.NEON_CYAN,
        target_max_wpm=50,
        base_wpm=15,
        max_wpm=50,
        time_to_max_sec=90.0,
        speed_curve_exp=1.4,
        spawn_curve_exponent=1.4,
        spawn_interval_range=(2.0, 0.5),
        max_words_on_screen=6,
        lives=3,
        score_multiplier=1.5,
    ),
    "beast": DifficultyProfile(
        key="beast",
        label="BEAST",
        color=Colors.NEON_MAGENTA,
        target_max_wpm=135,
        base_wpm=30,
        max_wpm=135,
        time_to_max_sec=60.0,
        speed_curve_exp=1.6,
        spawn_curve_exponent=1.6,
        spawn_interval_range=(1.2, 0.3),
        max_words_on_screen=8,
        lives=2,
        score_multiplier=2.5,
    ),
}


# =============================================================================
# Gameplay Constants
# =============================================================================
# Word settings
MIN_WORD_LENGTH: Final[int] = 3
MAX_WORD_LENGTH: Final[int] = 10
WORD_POOL_SIZE: Final[int] = 50  # Unique words per session

# Scoring
BASE_POINTS_PER_CHAR: Final[int] = 10
COMBO_BONUS_PER_HIT: Final[int] = 50
MAX_COMBO_MULTIPLIER: Final[float] = 5.0
ACCURACY_BONUS_THRESHOLD: Final[float] = 0.95
ACCURACY_BONUS_MULTIPLIER: Final[float] = 1.5

# WPM calculation
WPM_STANDARD_WORD_LENGTH: Final[int] = 5  # Standard: 5 chars = 1 word
WPM_SMOOTHING_FACTOR: Final[float] = 0.1  # Exponential smoothing

# Input
KEY_REPEAT_DELAY: Final[int] = 250  # ms
KEY_REPEAT_INTERVAL: Final[int] = 50  # ms

# Particles
MAX_PARTICLES: Final[int] = 200
PARTICLE_LIFETIME: Final[float] = 1.5  # seconds

# CRT Shader
CRT_SCANLINE_INTENSITY: Final[float] = 0.3
CRT_VIGNETTE_INTENSITY: Final[float] = 0.5
CRT_NOISE_INTENSITY: Final[float] = 0.05
CRT_CURVATURE: Final[float] = 0.02

# Audio
SAMPLE_RATE: Final[int] = 44100
SFX_VOLUME_DEFAULT: Final[float] = 0.7
MUSIC_VOLUME_DEFAULT: Final[float] = 0.4

# =============================================================================
# Settings Keys (for persistence)
# =============================================================================
SETTINGS_KEYS: Final[list[str]] = [
    "difficulty",
    "language",
    "sfx_volume",
    "music_volume",
    "crt_enabled",
    "fullscreen",
    "show_fps",
    "high_contrast",
]

DEFAULT_SETTINGS: Final[dict] = {
    "difficulty": "novice",
    "language": "mixed",
    "sfx_volume": 0.7,
    "music_volume": 0.4,
    "crt_enabled": True,
    "fullscreen": False,
    "show_fps": False,
    "high_contrast": False,
}


# =============================================================================
# Asset Paths
# =============================================================================
ASSETS_DIR: Final[str] = "assets"
FONTS_DIR: Final[str] = "assets/fonts"
AUDIO_DIR: Final[str] = "assets/audio"
SHADERS_DIR: Final[str] = "assets/shaders"
DATA_DIR: Final[str] = "data"
WORD_LISTS_DIR: Final[str] = "assets/data/word_lists"

# Font files (to be downloaded)
FONT_VT323: Final[str] = "VT323-Regular.ttf"
FONT_PRESS_START_2P: Final[str] = "PressStart2P-Regular.ttf"
FONT_JETBRAINS_MONO: Final[str] = "JetBrainsMonoNerdFont-Regular.ttf"

# Shader files
SHADER_CRT: Final[str] = "crt.glsl"
SHADER_GLOW: Final[str] = "glow.glsl"

# Word list files
WORDLIST_EN_COMMON: Final[str] = "en_common.txt"
WORDLIST_EN_TECH: Final[str] = "en_tech.txt"
WORDLIST_RU_COMMON: Final[str] = "ru_common.txt"
WORDLIST_RU_TECH: Final[str] = "ru_tech.txt"


# =============================================================================
# Helper Functions
# =============================================================================
def lerp(a: float, b: float, t: float) -> float:
    """Linear interpolation."""
    return a + (b - a) * t


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp value between min and max."""
    return max(min_val, min(max_val, value))


def wpm_to_pixels_per_sec(wpm: float, word_length: int, screen_height: int) -> float:
    """Convert WPM to pixel velocity for given screen height."""
    # Standard WPM: 5 chars = 1 word
    # Time per word = 60 / wpm seconds
    # Distance = screen_height pixels
    # Velocity = distance / time
    effective_length = max(WPM_STANDARD_WORD_LENGTH, word_length)
    time_per_word = 60.0 / max(1.0, wpm)
    return screen_height / time_per_word * (effective_length / WPM_STANDARD_WORD_LENGTH)


def calculate_current_wpm(profile: DifficultyProfile, elapsed_time: float) -> float:
    """Calculate current WPM based on difficulty profile and elapsed time."""
    t = clamp(elapsed_time / profile.time_to_max_sec, 0.0, 1.0)
    # Ease in with exponent
    eased = t ** profile.speed_curve_exp
    return lerp(profile.base_wpm, profile.max_wpm, eased)


def calculate_spawn_interval(profile: DifficultyProfile, elapsed_time: float) -> float:
    """Calculate current spawn interval based on difficulty and time."""
    t = clamp(elapsed_time / profile.time_to_max_sec, 0.0, 1.0)
    eased = t ** profile.speed_curve_exp
    min_interval, max_interval = profile.spawn_interval_range
    return lerp(max_interval, min_interval, eased)  # Note: reversed because interval decreases
