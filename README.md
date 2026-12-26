# Ship War

Retrofuturistic vertical shooter with exploration, trade and light RPG elements.

## Development
Current version: 0.14.0 (see `VERSION`). Python 3.8+ and Pygame 2.6.1 (Python 3.8–3.12 recommended).

```sh
python -m pip install -r requirements.txt
python main.py
python -m unittest discover -s tests -v
```

Development: `dev`; homologated releases: `main`. See [GDD](docs/GDD.md) and [baseline notes](docs/BASELINE.md).

All 14 campaign backgrounds are rendered procedurally in Pygame; legacy image assets remain in the repository for compatibility.

Trading posts, merchant portraits and equipment icons use procedural artwork. Boss and obstacle art is ready for future combat content; no new encounters are enabled by this release.
