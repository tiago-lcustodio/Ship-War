import io
import os
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import pygame
from game import Game
from game_data import LEVELS, TRADING_POSTS
from systems.music import TRACKS, LAYERS, render_wavs
from systems.sound_manager import SoundManager, EFFECTS, effect


class AudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.mixer.pre_init(22050,-16,1,512)
        pygame.init()
        cls.screen=pygame.display.set_mode((720,680))
        cls.temp=tempfile.TemporaryDirectory()
        cls.folder=Path(cls.temp.name)
        for key in ('menu','map'):
            dest=cls.folder/key; dest.mkdir()
            for layer,data in zip(LAYERS,render_wavs(key)):
                (dest/(layer+'.wav')).write_bytes(data)

    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()

    def manager(self):
        return SoundManager(prefs=self.folder/'prefs.json', audio_dir=self.folder)

    def test_score(self):
        self.assertEqual(len(TRACKS),23)
        self.assertEqual(len({TRACKS[f'level_{n}'] for n in LEVELS}),14)
        for key in ('menu','map'):
            durations=[]; payloads=[]
            for layer in LAYERS:
                with wave.open(str(self.folder/key/(layer+'.wav')),'rb') as w:
                    self.assertEqual((w.getframerate(),w.getnchannels(),w.getsampwidth()),(22050,1,2))
                    durations.append(w.getnframes()); data=w.readframes(w.getnframes()); payloads.append(data)
                    self.assertEqual(data[:2],b'\x00\x00'); self.assertEqual(data[-2:],b'\x00\x00')
                    self.assertNotEqual(data,b'\x00'*len(data))
            self.assertEqual(len(set(durations)),1); self.assertEqual(len(set(payloads)),5)

    def test_sfx_preferences(self):
        sound=self.manager()
        try:
            self.assertTrue(sound.enabled); self.assertEqual(set(sound.sounds),set(EFFECTS))
            for key in EFFECTS:
                with wave.open(io.BytesIO(effect(key))) as w: self.assertGreater(w.getnframes(),100)
            sound.music_volume=.5; sound.adjust('music_volume',.2)
            sound.effects_volume=.5; sound.adjust('effects_volume',-.1)
            sound.muted=False; sound.toggle_mute()
            other=self.manager()
            self.assertEqual((other.music_volume,other.effects_volume,other.muted),(.7,.4,True))
            other.close()
        finally:
            sound.close(); (self.folder/'prefs.json').unlink(missing_ok=True)

    def test_crossfade_and_contexts(self):
        sound=self.manager()
        try:
            sound.set_context('menu',.4)
            for _ in range(8): sound.update(.25)
            former=sound.active; self.assertEqual(sound.keys[former],'menu')
            self.assertTrue(all(ch.get_busy() for ch in sound.banks[former]))
            music_sounds=[ch.get_sound() for ch in sound.banks[former]]
            sound.muted=False; sound.play("shot_player")
            self.assertTrue(any(pygame.mixer.Channel(i).get_busy() for i in range(10,28)))
            self.assertEqual([ch.get_sound() for ch in sound.banks[former]],music_sounds)
            sound.set_context('map',.75); sound.update(.25)
            self.assertNotEqual(sound.active,former)
            self.assertGreater(sound.gains[former],0); self.assertGreater(sound.gains[sound.active],0)
            for _ in range(8): sound.update(.25)
            self.assertIsNone(sound.keys[former]); self.assertEqual(sound.keys[sound.active],'map')
            self.assertFalse(any(ch.get_busy() for ch in sound.banks[former]))
            self.assertFalse(sound.verify_packaged_audio()) # only two cues in test fixture
        finally: sound.close()
        with patch('game.SoundManager',return_value=self.manager()):
            game=Game(self.screen)
        try:
            self.assertEqual(game.sound.desired,'menu')
            game.show_audio(); self.assertEqual(game.sound.desired,'menu'); game.draw()
            game.show_map(); self.assertEqual(game.sound.desired,'map')
            game.show_market(next(iter(TRADING_POSTS))); self.assertEqual(game.sound.desired,'market')
            for number in LEVELS:
                game.launch_level(number); self.assertEqual(game.sound.desired,f'level_{number}')
                game.current_scene.boss_spawned=True; game._update_audio_context()
                self.assertEqual(game.sound.desired,'boss')
            game.show_ending('stay'); self.assertEqual(game.sound.desired,'ending_stay')
            game.show_ending('leave'); self.assertEqual(game.sound.desired,'ending_leave')
        finally: game.sound.close()

    def test_unavailable_mixer(self):
        with patch('pygame.mixer.get_init',return_value=None), patch('pygame.mixer.init',side_effect=pygame.error('no audio')):
            sound=self.manager()
        self.assertFalse(sound.enabled); sound.play('shot_player'); sound.update(.1); sound.close()
