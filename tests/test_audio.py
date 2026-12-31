import io
import os
import tempfile
import unittest
import wave
import time
from pathlib import Path
from unittest.mock import patch
from hashlib import sha256

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import pygame
from game import Game
from game_data import LEVELS, TRADING_POSTS, PRIMARY_WEAPONS, SECONDARY_WEAPONS, ENEMY_TYPES
from systems.music import TRACKS, LAYERS, SECTIONS, SCORE_REVISION, render_wavs
from systems.sound_manager import SoundManager, EFFECTS, effect
from systems.score_cache import (intro_path,movement_path,read_archive,write_archive,render_job,trim_movements,prepare_previews)


class AudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.mixer.pre_init(22050,-16,1,512)
        pygame.init()
        cls.screen=pygame.display.set_mode((720,680))
        cls.temp=tempfile.TemporaryDirectory(); cls.folder=Path(cls.temp.name)
        cls.assets=cls.folder/SCORE_REVISION
        for key in ('menu','map'):
            for section in (0,1):
                dest=cls.assets/key/str(section); dest.mkdir(parents=True)
                for layer,data in zip(LAYERS,render_wavs(key,section)):
                    (dest/(layer+'.wav')).write_bytes(data)
        # Prepared source-mode cache: no packaged full movements.
        cls.source_cache=cls.folder/'source-cache'
        for key in ('menu','level_1','map','market_4','level_2'):
            write_archive(intro_path(cls.source_cache/SCORE_REVISION,key),render_wavs(key,0,bars=1))

    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()

    def manager(self,source=False):
        return SoundManager(prefs=self.folder/'prefs.json', audio_dir=self.folder/'empty' if source else self.folder,cache_dir=self.source_cache if source else self.folder/'test-cache')

    def test_score(self):
        self.assertEqual(len(LAYERS),7); self.assertEqual(SECTIONS,4)
        self.assertEqual(len({TRACKS[f'level_{n}'] for n in LEVELS}),14)
        self.assertEqual(len({TRACKS[f'market_{p["location"]}'] for p in TRADING_POSTS.values()}),8)
        for key in ('menu','map'):
            hashes=[]
            for section in (0,1):
                durations=[]; payloads=[]
                for layer in LAYERS:
                    with wave.open(str(self.assets/key/str(section)/(layer+'.wav')),'rb') as w:
                        self.assertEqual((w.getframerate(),w.getnchannels(),w.getsampwidth()),(22050,1,2))
                        durations.append(w.getnframes()); data=w.readframes(w.getnframes()); payloads.append(data)
                        self.assertEqual(data[:2],b'\x00\x00'); self.assertEqual(data[-2:],b'\x00\x00')
                        self.assertTrue(any(data))
                self.assertEqual(len(set(durations)),1); self.assertEqual(len(set(payloads)),len(LAYERS)); hashes.append(sha256(payloads[4]).digest())
            self.assertNotEqual(*hashes)

    def test_sfx_preferences(self):
        sound=self.manager()
        try:
            self.assertTrue(sound.enabled); self.assertEqual(set(sound.sounds),set(EFFECTS))
            effects=[effect(key) for key in EFFECTS]
            self.assertEqual(len(set(map(sha256_bytes,effects))),len(EFFECTS))
            for key in PRIMARY_WEAPONS: self.assertIn(f'primary_{key}',EFFECTS)
            for key in SECONDARY_WEAPONS:
                if key: self.assertIn(f'secondary_{key}',EFFECTS)
            for key in ENEMY_TYPES: self.assertIn(f'enemy_{key}',EFFECTS)
            sound.music_volume=.5; sound.adjust('music_volume',.2)
            sound.effects_volume=.5; sound.adjust('effects_volume',-.1)
            sound.muted=False; sound.toggle_mute()
            other=self.manager()
            self.assertEqual((other.music_volume,other.effects_volume,other.muted),(.7,.4,True)); other.close()
        finally:
            sound.close(); (self.folder/'prefs.json').unlink(missing_ok=True)

    def test_crossfade_and_sections(self):
        sound=self.manager()
        try:
            for key in ('menu','map'):
                for section in (0,1):
                    sound._remember((key,section),[pygame.mixer.Sound(str(self.assets/key/str(section)/(layer+'.wav'))) for layer in LAYERS])
            sound.set_context('menu',.4)
            for _ in range(8): sound.update(.25)
            former=sound.active; self.assertEqual(sound.keys[former],'menu')
            self.assertTrue(all(ch.get_busy() for ch in sound.banks[former]))
            music_sounds=[ch.get_sound() for ch in sound.banks[former]]
            sound.muted=False; sound.play('primary_0')
            self.assertTrue(any(pygame.mixer.Channel(i).get_busy() for i in range(sound.music_channels,pygame.mixer.get_num_channels())))
            self.assertEqual([ch.get_sound() for ch in sound.banks[former]],music_sounds)
            sound.deadlines[former]=0; sound.update(.25)
            self.assertEqual(sound.sections[sound.active],1)
            for _ in range(4): sound.update(.25)
            former=sound.active; sound.set_context('map',.75); sound.update(.25)
            self.assertNotEqual(sound.active,former); self.assertEqual(sound.keys[sound.active],'map')
            self.assertGreater(sound.gains[former],0)
            for _ in range(8): sound.update(.25)
            self.assertIsNone(sound.keys[former]); self.assertFalse(any(ch.get_busy() for ch in sound.banks[former]))
            self.assertFalse(sound.verify_packaged_audio())
        finally: sound.close()

    def test_actual_source_rapid_switch(self):
        # No packaged files. Simulate exactly the VS Code source path, including
        # switching before the preceding context's background job finishes.
        sound=self.manager(source=True)
        try:
            for key in ('menu','level_1','map','market_4','level_2'):
                sound.set_context(key,.6); started=time.monotonic(); sound.update(.12)
                self.assertLess(time.monotonic()-started,.25,'scene must not synthesize synchronously')
                self.assertEqual(sound.keys[sound.active],key)
                self.assertTrue(all(ch.get_busy() for ch in sound.banks[sound.active]))
                self.assertEqual(sound.sections[sound.active],-1)
            deadline=time.monotonic()+20
            while sound.sections[sound.active]==-1 and time.monotonic()<deadline:
                sound.update(.1); time.sleep(.025)
            self.assertEqual(sound.keys[sound.active],'level_2')
            self.assertEqual(sound.sections[sound.active],0)
            self.assertTrue(movement_path(sound.cache_dir,'level_2',0).is_file())
        finally: sound.close()

    def test_contexts(self):
        with patch('game.SoundManager',return_value=self.manager()): game=Game(self.screen)
        try:
            self.assertEqual(game.sound.desired,'menu')
            game.show_audio(); self.assertEqual(game.sound.desired,'audio'); game.draw()
            game.show_password_screen(); self.assertEqual(game.sound.desired,'password')
            game.show_map(); self.assertEqual(game.sound.desired,'map')
            game.show_loadout(); self.assertEqual(game.sound.desired,'loadout')
            for market,post in TRADING_POSTS.items():
                game.show_market(market); self.assertEqual(game.sound.desired,f'market_{post["location"]}')
            for number in LEVELS:
                game.show_briefing(number); self.assertEqual(game.sound.desired,'briefing')
                self.assertEqual(game.sound.predicted,f'level_{number}')
                game.launch_level(number); self.assertEqual(game.sound.desired,f'level_{number}')
                game.current_scene.paused=True; game._update_audio_context(); self.assertEqual(game.sound.desired,'pause')
                game.current_scene.paused=False; game.current_scene.boss_spawned=True; game._update_audio_context(); self.assertEqual(game.sound.desired,'boss')
            game.show_ending_choice(); self.assertEqual(game.sound.desired,'ending_choice')
            game.show_ending('stay'); self.assertEqual(game.sound.desired,'ending_stay')
            game.show_ending('leave'); self.assertEqual(game.sound.desired,'ending_leave')
        finally: game.sound.close()

    def test_prediction_priority(self):
        sound=self.manager()
        try:
            full=[pygame.mixer.Sound(str(self.assets/'menu'/'0'/(layer+'.wav'))) for layer in LAYERS]
            sound._remember(('briefing',0),full)
            sound.set_context('briefing',.2); sound.prefetch('level_1'); sound.update(.1)
            # After the current cue starts, the predicted first movement must
            # be ahead of the background briefing's second movement.
            sound.update(.1)
            self.assertEqual(sound.pending[0],('level_1',0))
            sound.prefetch('level_2'); sound.prefetch('level_3')
            self.assertEqual(sound.predicted,'level_3')
            self.assertEqual(sound.pending[0],('level_1',0))
        finally: sound.close()

    def test_lossless_disk_cache(self):
        root=self.folder/'disk-cache'; packaged=self.folder/'missing'; key='menu'
        preview=render_wavs(key,0,bars=1)
        path=intro_path(root,key); self.assertTrue(write_archive(path,preview))
        self.assertEqual(read_archive(path),preview)
        with patch('systems.score_cache.render_wavs',side_effect=AssertionError('must reuse disk')):
            self.assertEqual(render_job(packaged,root,key,-1),preview)
        full=[(self.assets/key/'0'/(layer+'.wav')).read_bytes() for layer in LAYERS]
        movement=movement_path(root,key,0); self.assertTrue(write_archive(movement,full))
        with patch('systems.score_cache.render_wavs',side_effect=AssertionError('must reuse disk')):
            self.assertEqual(render_job(packaged,root,key,0),full)
        trim_movements(root,limit=0); self.assertFalse(movement.exists()); self.assertTrue(path.exists())
        path.write_bytes(b'broken'); self.assertIsNone(read_archive(path))
        regenerated=render_job(packaged,root,key,-1); self.assertEqual(regenerated,preview)

    def test_cold_preview_no_previous_track(self):
        sound=SoundManager(prefs=self.folder/'prefs.json',audio_dir=self.folder/'empty',cache_dir=self.folder/'cold-cache')
        try:
            # No disk assets available. Request goes to worker and UI returns.
            sound.set_context('menu',.4); started=time.monotonic(); sound.update(.1)
            self.assertLess(time.monotonic()-started,.25)
            self.assertIsNone(sound.keys[sound.active]); self.assertEqual(sound.pending[0],('menu',-1))
            deadline=time.monotonic()+12
            while sound.keys[sound.active]!='menu' and time.monotonic()<deadline:
                sound.update(.1); time.sleep(.02)
            self.assertEqual(sound.keys[sound.active],'menu')
            self.assertTrue(intro_path(sound.cache_dir,'menu').is_file())
            sound.set_context('level_3',.5)
            for _ in range(4): sound.update(.25)
            self.assertNotIn('menu',sound.keys)
        finally: sound.close()

    def test_unavailable_mixer(self):
        with patch('pygame.mixer.get_init',return_value=None), patch('pygame.mixer.init',side_effect=pygame.error('no audio')):
            sound=self.manager()
        self.assertFalse(sound.enabled); sound.play('shot_player'); sound.update(.1); sound.close()


def sha256_bytes(data): return sha256(data).digest()
