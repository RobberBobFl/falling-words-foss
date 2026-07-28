## Screenshots

<details>
<summary>Click to view screenshots</summary>

![](screenshots/screen1.png)
![](screenshots/screen2.png)
![](screenshots/screen3.png)
![](screenshots/screen4.png)
![](screenshots/screen5.png)
![](screenshots/screen6.png)
</details>


# FALLING WORDS FOSS

**Retro Arcade Typing Trainer** — Words fall from the sky, you type them before they hit the ground.

## Features

- 🎮 **Retro Arcade Aesthetic** — Neon colors, scanlines, CRT effects (toggleable)
- ⌨️ **Touch Typing Practice** — English, Russian, or mixed vocabulary
- 📈 **Three Difficulty Levels — from 8 WPM to 135 WPM**
- 📊 **Local Statistics** — Track WPM, accuracy, combos, high scores per difficulty
- 🎵 **Procedural Audio** — Zero-dependency chiptune SFX + optional OGG music tracks
- ♿ **Accessibility** — CRT effects toggle, high contrast mode, adaptive resolution
- 📦 **Single Executable** — Built with PyInstaller, runs without Python installed

## Quick Start

### Requirements

- Python 3.12+
- pygame-ce
- numpy
- uv (recommended)

### From Source
```bash
git clone https://github.com/RobberBobF/falling-words
cd falling-words
uv sync
uv run falling-words
```

## Controls

| Key | Action |
|-----|--------|
| `A-Z`, `А-Я`, `0-9`, `Space`, `-`, `'` | Type letters |
| `Backspace` | Delete last character |
| `Enter` / `Space` | Confirm word (when fully typed) |
| `Esc` | Pause / Menu |
| `F11` | Toggle fullscreen |
| `↑/↓` or `W/S` | Navigate menus |
| `←/→` or `A/D` | Switch tabs (Stats screen), adjust volume |

## Gameplay

1. **Select Difficulty** — Novice / Advanced / Beast
2. **Select Language** — English / Russian / Mixed
3. **Type Falling Words** — Words appear at top, fall down
4. **Don't Let Them Hit Bottom** — Each miss costs a life
5. **Build Combos** — Consecutive correct words multiply score
6. **Survive As Long As Possible** — Speed increases over time

### Difficulty Progression

| Difficulty | Start WPM | Max WPM | Time to Max | Lives | Score Multiplier |
|------------|-----------|---------|-------------|-------|------------------|
| **Novice** | 8 | 25 | 120s | 3 | 1.0x |
| **Advanced** | 15 | 50 | 90s | 3 | 1.5x |
| **Beast** | 30 | 135 | 60s | 2 | 2.5x |

## Project Structure

```
falling-words/
├── pyproject.toml           # Project config, dependencies
├── README.md                # This file
├── assets/                  # Runtime data (fonts, shaders, music, word lists)
│   ├── fonts/               # VT323, PressStart2P, JetBrainsMono Nerd Font
│   ├── audio/music/         # OGG synthwave tracks (optional)
│   ├── shaders/             # GLSL shaders (CRT, glow)
│   └── data/word_lists/     # Word databases (txt, one per line)
├── src/falling_words/
│   ├── main.py              # Entry point, game loop
│   ├── config.py            # All constants, difficulty profiles
│   ├── assets/loader.py     # Asset loading & SFX generation
│   ├── shaders/                 # Shader compilation & CRT post-processing  
│   ├── crt.glsl             # CRT GLSL fragment shader
│   └── glow.glsl            # Glow/bloom GLSL fragment shader
│   ├── core/
│   │   ├── game_state.py    # Base state class
│   │   ├── state_machine.py # Stack-based state management
│   │   ├── settings.py      # Settings with SQLite persistence
│   │   └── playing.py       # Main gameplay logic
│   ├── entities/
│   │   ├── falling_word.py  # Word entity
│   │   ├── particle.py      # Particle system
│   │   └── word_spawner.py  # Word pool management
│   ├── systems/
│   │   ├── input_system.py  # Keyboard handling
│   │   ├── scoring_system.py# Score, combo, WPM, accuracy
│   │   ├── difficulty_system.py# Speed/spawn progression
│   │   └── audio_system.py  # Music & SFX playback
│   ├── ui/
│   │   ├── hud.py           # In-game HUD
│   │   └── menus.py         # All menu states
│   └── data/
│       ├── storage.py       # SQLite storage
│       └── stats.py         # Stats aggregation
└── tests/                   # Pytest tests
```

## Configuration

Settings are stored in `falling_words.db` (SQLite) next to the executable:

| Setting | Default | Description |
|---------|---------|-------------|
| `difficulty` | `novice` | `novice`, `advanced`, `beast` |
| `language` | `mixed` | `en`, `ru`, `mixed` |
| `sfx_volume` | `0.7` | 0.0–1.0 |
| `music_volume` | `0.4` | 0.0–1.0 |
| `crt_enabled` | `true` | Scanlines, vignette, curvature |
| `fullscreen` | `false` | Borderless fullscreen |
| `show_fps` | `false` | Debug FPS counter |
| `high_contrast` | `false` | Accessibility mode |

## Adding Custom Word Lists

Create `.txt` files in `assets/data/word_lists/` (one word per line).  
The game loads all `.txt` files from that directory automatically — no code changes needed.

## Building Fonts & Assets

The game uses these free fonts (download to `assets/fonts/`):

- **VT323** (main pixel font) — `VT323-Regular.ttf`
- **Press Start 2P** (titles) — `PressStart2P-Regular.ttf`
- **JetBrains Mono Nerd Font** (HUD) — `JetBrainsMonoNerdFont-Regular.ttf`


## License

MIT License — see [LICENSE](LICENSE) for details.

## Credits

- **Fonts**: VT323 (Google Fonts), Press Start 2P (CodeMan38), JetBrains Mono (JetBrains)
- **Inspiration**: Classic arcade games, Typing of the Dead, modern synthwave aesthetic
- **Built with**: Python, pygame-ce, numpy, uv
