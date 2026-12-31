# TLC Software — reusable procedural audio architecture

Validated pattern in Ship War 1.0.3; applicable to TLC CIV, Coelho Happidoh and future Python/Pygame games. The game-specific score and event mapping remain separate from the playback infrastructure.

## Separation of responsibilities

- `systems/music.py`: pure deterministic composition and rendering. Tracks contain context-specific motifs, harmony, tempo and arrangement. Movements share equal sample lengths across seven stems; audio generation has no dependency on the game loop.
- `systems/sound_effects.py`: original deterministic sound effects keyed by events and equipment; effects use dedicated mixer channels and brief duplicate-event cooldowns.
- `systems/score_cache.py`: pure subprocess jobs, lossless WAV ZIP storage, atomic writes and validation. `SCORE_REVISION` must be incremented whenever score contents or stem format change. Do not share an unversioned cache between releases or games.
- `systems/sound_manager.py`: only mixer control, lightweight preview loading, results collection, crossfades, intensity and preferences in the main process. Never synthesize a track on the frame thread. A single spawned worker process performs CPU-heavy work without competing for the main Python interpreter's GIL. Call `multiprocessing.freeze_support()` before main initialization for Windows frozen builds.
- `game.py`: maps game context and events to cue IDs and updates one replaceable predicted destination. Do not change game physics or AI to drive audio; observe state instead.

## Startup and playback

1. Pre-render short context-specific intros in a separate process at first source launch, with progress, and package these intros in released builds. Later launches reuse the lossless on-disk archives. Source and installer use the identical score renderer.
2. Start the selected context immediately from its intro or an already cached movement. If a cache is damaged or inaccessible, fade unrelated music and generate the correct cue asynchronously; never keep an unrelated track playing indefinitely. Missing audio hardware must not block gameplay.
3. Render full movements in the background, prioritizing the current cue and likely destination (e.g. selected location or briefing). Advance through the original A/B/C/D movements and crossfade. Don't enqueue every hovered location.
4. Use small in-memory LRU caches for Pygame sound objects. Persist full movements losslessly with a separate bounded 256 MiB LRU; retain introductions separately. Store generated data in the user's local application directory, not the installation folder. Atomic replacement prevents partial cache files on interrupted jobs.
5. Keep the audio preferences independent of the game's saves. Verify distinct cues, event routing, transitions, cache reuse and device failure with automated tests; homologate the actual mix by ear on the target PC.

For TLC CIV, map screen/era/war/diplomacy contexts to independent cues and predict the next likely screen/era. For other games, map locations, bosses, exploration, inventory and outcomes accordingly. Preserve each game's original compositions rather than sharing music between titles merely because the engine is reusable.
