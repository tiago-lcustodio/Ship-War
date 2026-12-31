# Ship War

Retrofuturistic vertical shooter with exploration, trade and light RPG elements.

<img width="713" height="671" alt="image" src="https://github.com/user-attachments/assets/da6c6ead-83c1-4cee-88cd-bbb4163093b1" />


## Windows installation

Download the Windows 10/11 x64 installer from [Releases](https://github.com/tiago-lcustodio/Ship-War/releases). The installer bundles Python and Pygame, creates Start Menu shortcuts and offers a desktop shortcut. It is unsigned.

To build it yourself, install Python 3.12 x64 and Inno Setup 6, then run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build_windows.ps1
```

The finished installer is written to `dist-installer/`.

## Development
Current version: 1.0.4 (homologated release) (see `VERSION`). Python 3.8+ and Pygame 2.6.1 (Python 3.8–3.12 recommended).

```sh
python -m pip install -r requirements.txt
python main.py
python -m unittest discover -s tests -v
```

Development: `dev`; homologated releases: `main`. See [GDD](docs/GDD.md) and [baseline notes](docs/BASELINE.md).

All 14 campaign backgrounds are rendered procedurally in Pygame; legacy image assets remain in the repository for compatibility.

Trading posts, merchant portraits and equipment icons use procedural artwork. Boss and obstacle art is ready for future combat content; no new encounters are enabled by this release.

The main menu, map, mission briefings, combat HUD and both ending screens use procedural artwork. Campaign visuals no longer load PNG files. The original 24 PNG assets are retained for historical compatibility; audio is now generated procedurally and packaged in the Windows installer.

<img width="719" height="673" alt="image" src="https://github.com/user-attachments/assets/99b5240d-8016-4d7d-a6c2-6158677f3716" />


Version 1.0.0 packages the homologated 0.15.0 gameplay. Further RPG, boss encounters and campaign expansions remain future work, not features of this release.

## 1.0.1 — Audio update

Original procedural score: 14 planet-specific tracks and nine additional context cues (menu, map, market, briefing, boss, victory, defeat and both endings). Five synchronized stems combine pads, bass, drums, arpeggios, melody and brass/string accents; crossfades and combat intensity change the mix. Menu **AUDIO** adjusts music and effects independently; F10 toggles mute globally. Preferences persist locally. Nihl’s face replaces the saucer icon in the window, executable and installer. Gameplay remains unchanged.

## 1.0.2 — Audio refinement (source homologation)

The score now has four contrasting eight-bar movements per context, with seven independent stems. Every planet and trading post, menu, password, audio settings, briefing, loadout, map, pause, boss, mission result and ending has its own cue. The source version immediately plays a short cue-specific preview while its full first movement is rendered in the background; following movements are pre-rendered and sequenced. Score-v2 assets cannot be confused with the previous soundtrack. Distinct SFX cover all primary and secondary weapons, enemy types, defense responses, pickups and events. No gameplay rules changed. Windows installer publishing is manual until audio homologation.

## 1.0.3 — Audio performance

The score and sound effects are unchanged from 1.0.2. On the first source launch the game prepares the 38 introductions in a responsive progress screen and remembers them locally; every subsequent launch reuses them. Full movements render in a separate spawned process, not a Python thread in the game process. Briefings and the map predict/preload the next cue; the versioned on-disk movement cache is bounded to 256 MiB (introductions retained separately). No new dependencies. See [Audio architecture](docs/AUDIO_ARCHITECTURE.md). The game and audio performance are homologated. The Windows release includes pre-rendered introductions and first movements; additional movements are rendered in a separate process and cached locally. Installer builds are published on main when the release workflow or version changes, or by manual dispatch.

## 1.0.4 — TLC Software opening

A short studio ident displays the official TLC Software website logo and `presents...`, then cuts to `SHIP WAR` and the main menu. The 4.35-second sequence can be skipped with Enter, Space, Escape or a left click. Gameplay and the existing soundtrack are unchanged.
