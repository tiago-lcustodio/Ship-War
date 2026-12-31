"""Procedural SFX and two crossfading banks of five synchronized music stems."""
import io
import json
import math
import os
import random
from array import array
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pygame
from settings import BASE_DIR
from systems.music import LAYERS, RATE, TRACKS, render_wavs, wav_bytes


def preferences_path():
    home = Path(os.environ.get('LOCALAPPDATA', Path.home()/'.config'))
    return home/'TLC Software'/'Ship War'/'audio.json'


def effect(name):
    # duration, start/end pitch, noise fraction, oscillator type, amplitude
    specs = {
        'shot_player':(.105,950,280,.07,'laser',.25),
        'shot_enemy':(.15,380,95,.20,'laser',.22),
        'hit':(.09,210,65,.65,'sine',.24),
        'explosion':(.55,115,33,.77,'sine',.40),
        'player_hit':(.28,170,58,.42,'laser',.36),
        'pickup':(.29,440,1046,.00,'chime',.22),
        'level_start':(.60,330,880,.00,'chime',.26),
        'level_complete':(.75,392,1175,.00,'chime',.30),
        'select':(.067,520,680,.00,'sine',.16),
        'confirm':(.13,440,740,.00,'chime',.20),
        'purchase':(.36,660,1320,.00,'chime',.25),
        'travel':(.44,205,620,.10,'laser',.23),
        'boss_warning':(.68,140,70,.22,'laser',.32),
        'error':(.18,210,110,.00,'laser',.20),
    }
    duration, f0, f1, noise, voice, gain=specs[name]
    n=round(RATE*duration); rng=random.Random(name); out=array('h'); phase=0.; low=0.
    for i in range(n):
        t=i/n; phase+=math.tau*(f0+(f1-f0)*t)/RATE
        if voice=='chime':
            f=f0*(1,1.25,1.5,2)[min(3,int(t*4))]
            phase+=math.tau*(f-(f0+(f1-f0)*t))/RATE
        white=rng.uniform(-1,1); low=.88*low+.12*white
        value=math.sin(phase)
        if voice=='laser': value=.72*value+.20*math.sin(phase*2)+.08*math.sin(phase*3)
        if voice=='chime': value=.76*value+.24*math.sin(phase*2.01)
        noisy=low*1.8 if name=='explosion' else white
        envelope=min(1,i/max(1,RATE*.004))*(1-t)**(1.7 if name=='explosion' else 1.1)
        out.append(int(max(-1,min(1,((1-noise)*value+noise*noisy)*envelope*gain))*32767))
    return wav_bytes(out)


EFFECTS=('shot_player','shot_enemy','hit','explosion','player_hit','pickup','level_start',
         'level_complete','select','confirm','purchase','travel','boss_warning','error')


class SoundManager:
    def __init__(self, prefs=None, audio_dir=None):
        self.enabled=False; self.sounds={}; self.preferences=Path(prefs) if prefs else preferences_path()
        self.audio_dir=Path(audio_dir) if audio_dir else BASE_DIR/'audio'
        if not self.audio_dir.exists() and (BASE_DIR/'build'/'audio').is_dir():
            self.audio_dir=BASE_DIR/'build'/'audio'
        self.music_volume=.55; self.effects_volume=.75; self.muted=False
        self._load_preferences()
        self.banks=[]; self.keys=[None,None]; self.gains=[0.,0.]; self.active=0
        self.desired=None; self.intensity=0.; self.layer_mix=[.8,.45,.4,.65,.05]
        self.cache=OrderedDict(); self.pending=None; self.worker=None; self.failed=set()
        self.last_play={}
        try:
            if not pygame.mixer.get_init(): pygame.mixer.init(RATE,-16,1,512)
            pygame.mixer.set_num_channels(28); pygame.mixer.set_reserved(10)
            self.banks=[tuple(pygame.mixer.Channel(bank*5+i) for i in range(5)) for bank in range(2)]
            self.sounds={name:pygame.mixer.Sound(file=io.BytesIO(effect(name))) for name in EFFECTS}
            self.enabled=True
        except (pygame.error,OSError):
            # No device must never prevent playing the game.
            self.enabled=False

    def _load_preferences(self):
        try:
            data=json.loads(self.preferences.read_text(encoding='utf-8'))
            for key in ('music_volume','effects_volume'):
                v=float(data.get(key,getattr(self,key)))
                if math.isfinite(v): setattr(self,key,max(0.,min(1.,v)))
            self.muted=data.get('muted',False) is True
        except (OSError,ValueError,TypeError,AttributeError): pass

    def save(self):
        try:
            self.preferences.parent.mkdir(parents=True,exist_ok=True)
            tmp=self.preferences.with_suffix('.tmp')
            tmp.write_text(json.dumps({'music_volume':self.music_volume,'effects_volume':self.effects_volume,'muted':self.muted}),encoding='utf-8')
            tmp.replace(self.preferences)
        except OSError: pass

    def adjust(self, key, delta):
        if key not in ('music_volume','effects_volume'): return
        setattr(self,key,max(0.,min(1.,round(getattr(self,key)+delta,2))))
        self.save(); self._apply_volumes()

    def toggle_mute(self):
        self.muted=not self.muted; self.save(); self._apply_volumes()
        if self.enabled and self.muted:
            for index in range(10,pygame.mixer.get_num_channels()): pygame.mixer.Channel(index).stop()

    def play(self,name):
        if not self.enabled or self.muted or not self.effects_volume or name not in self.sounds: return
        now=pygame.time.get_ticks()
        # Avoid stacking the exact same gunshot dozens of times in one frame.
        gap=55 if name in ('shot_player','shot_enemy','hit') else 35
        if now-self.last_play.get(name,-1000)<gap: return
        self.last_play[name]=now
        # pygame.mixer.find_channel can return a reserved music channel.
        # Explicitly allocate only the dedicated SFX bank.
        for index in range(10,pygame.mixer.get_num_channels()):
            channel=pygame.mixer.Channel(index)
            if not channel.get_busy():
                channel.play(self.sounds[name]); channel.set_volume(self.effects_volume)
                break

    def set_context(self,key,intensity=0.):
        if key in TRACKS:
            self.desired=key; self.intensity=max(0.,min(1.,intensity))

    def _load_track(self,key):
        if key in self.cache:
            self.cache.move_to_end(key); return self.cache[key]
        paths=[self.audio_dir/key/(layer+'.wav') for layer in LAYERS]
        if all(p.is_file() for p in paths):
            try: return self._remember(key,[pygame.mixer.Sound(str(p)) for p in paths])
            except (pygame.error,OSError): pass
        # The source-game renderer runs away from the frame loop. The packaged
        # build already contains every stem, so it requires no synthesis delay.
        if self.pending is None and key not in self.failed:
            if self.worker is None: self.worker=ThreadPoolExecutor(max_workers=1)
            self.pending=(key,self.worker.submit(render_wavs,key))
        return None

    def _remember(self,key,sounds):
        self.cache[key]=sounds; self.cache.move_to_end(key)
        while len(self.cache)>4: self.cache.popitem(last=False)
        return sounds

    def _start(self,key,sounds):
        other=1-self.active
        if self.keys[other]==key and all(ch.get_busy() for ch in self.banks[other]):
            self.active=other; return
        # Keep the currently louder bank when a third cue is requested rapidly.
        if self.gains[other]>self.gains[self.active]: other=self.active
        for channel,sound in zip(self.banks[other],sounds):
            channel.stop(); channel.play(sound,loops=-1); channel.set_volume(0.)
        self.keys[other]=key; self.gains[other]=0.; self.active=other

    def _apply_volumes(self):
        if not self.enabled: return
        master=0. if self.muted else self.music_volume
        # Conservative headroom for both music banks and simultaneous SFX.
        for i,bank in enumerate(self.banks):
            for channel,mix in zip(bank,self.layer_mix):
                channel.set_volume(master*self.gains[i]*mix*.72)

    def update(self,dt):
        if not self.enabled: return
        if self.pending and self.pending[1].done():
            key,future=self.pending; self.pending=None
            try: self._remember(key,[pygame.mixer.Sound(file=io.BytesIO(b)) for b in future.result()])
            except (pygame.error,OSError,ValueError,RuntimeError): self.failed.add(key)
        if self.desired and self.keys[self.active]!=self.desired:
            sounds=self._load_track(self.desired)
            if sounds: self._start(self.desired,sounds)
        dt=max(0.,min(.25,dt)); drive=self.intensity
        target=(.92,.25+.72*drive,.3+.65*drive,.68+.27*drive,.05+.90*drive)
        for i,v in enumerate(target): self.layer_mix[i]+=(v-self.layer_mix[i])*min(1.,dt*1.6)
        for i in range(2):
            target_gain=1. if i==self.active and self.keys[i] else 0.
            change=dt/1.35
            if self.gains[i]<target_gain: self.gains[i]=min(target_gain,self.gains[i]+change)
            else: self.gains[i]=max(target_gain,self.gains[i]-change)
            if self.gains[i]==0. and target_gain==0. and self.keys[i]:
                for channel in self.banks[i]: channel.stop()
                self.keys[i]=None
        self._apply_volumes()

    def close(self):
        if self.worker: self.worker.shutdown(wait=True)
        if self.enabled:
            for bank in self.banks:
                for channel in bank: channel.stop()
        self.enabled=False

    def verify_packaged_audio(self):
        """Fail a packaged smoke test if an audio cue or stem is absent/invalid."""
        if not self.enabled or set(self.sounds)!=set(EFFECTS): return False
        try:
            for key in TRACKS:
                sounds=[pygame.mixer.Sound(str(self.audio_dir/key/(layer+'.wav'))) for layer in LAYERS]
                durations=[s.get_length() for s in sounds]
                if min(durations)<5 or max(durations)-min(durations)>.01: return False
            self.set_context("menu",.48)
            self.update(.25)
            return self.keys[self.active]=="menu" and all(ch.get_busy() for ch in self.banks[self.active])
        except (pygame.error,OSError): return False
