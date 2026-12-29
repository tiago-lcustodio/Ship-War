# Ship War

Retrofuturistic vertical shooter with exploration, trade and light RPG elements.

<img width="713" height="671" alt="image" src="https://github.com/user-attachments/assets/da6c6ead-83c1-4cee-88cd-bbb4163093b1" />


## Development
Current version: 0.15.0 (see `VERSION`). Python 3.8+ and Pygame 2.6.1 (Python 3.8–3.12 recommended).

```sh
python -m pip install -r requirements.txt
python main.py
python -m unittest discover -s tests -v
```

Development: `dev`; homologated releases: `main`. See [GDD](docs/GDD.md) and [baseline notes](docs/BASELINE.md).

All 14 campaign backgrounds are rendered procedurally in Pygame; legacy image assets remain in the repository for compatibility.

Trading posts, merchant portraits and equipment icons use procedural artwork. Boss and obstacle art is ready for future combat content; no new encounters are enabled by this release.

The main menu, map, mission briefings, combat HUD and both ending screens use procedural artwork. Campaign visuals no longer load PNG files. The original 24 PNG assets are retained for historical compatibility; audio assets remain in use.

<img width="719" height="673" alt="image" src="https://github.com/user-attachments/assets/99b5240d-8016-4d7d-a6c2-6158677f3716" />

