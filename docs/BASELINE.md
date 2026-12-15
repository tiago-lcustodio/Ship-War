# A.03 — Baseline 0.01.0

Existing gameplay unchanged. LevelScene already falls back to player.png for missing player_02.png/player_03.png and background_01.png for missing Venus/Uranus/Neptune/Pluto backgrounds. These are temporary visual substitutions, not completed assets. Replace in block B. No PNG deletion yet.

Homologation: install dependencies, run unit tests, launch menu, start Earth, move/fire/pause, finish or lose mission, check map and password. Runtime and performance must be verified locally; static inspection is not a gameplay test.

Rendering boundary introduced without changing existing callers. Future artwork uses cached surfaces; collision dimensions remain explicit.
