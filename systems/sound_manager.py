"""Procedural SFX and two crossfading banks of seven synchronized music stems."""
import io
import json
import logging
import math
import os
import time
import tempfile
import uuid
from collections import OrderedDict
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
from pathlib import Path
import pygame
from settings import BASE_DIR
from systems.music import LAYERS, RATE, TRACKS, SECTIONS, SCORE_REVISION
from systems.score_cache import (read_preview, prepare_previews, ready_preview_count, render_job)


def preferences_path():
    home = Path(os.environ.get('LOCALAPPDATA', Path.home()/'.config'))
    return home/'TLC Software'/'Ship War'/'audio.json'


from systems.sound_effects import EFFECTS, effect


class SoundManager:
    def __init__(self, prefs=None, audio_dir=None, cache_dir=None):
        self.enabled=False; self.sounds={}; self.preferences=Path(prefs) if prefs else preferences_path()
        self.audio_dir=Path(audio_dir) if audio_dir else BASE_DIR/'audio'
        if not self.audio_dir.exists() and (BASE_DIR/'build'/'audio').is_dir():
            self.audio_dir=BASE_DIR/'build'/'audio'
        self.audio_dir=self.audio_dir/SCORE_REVISION
        self.cache_dir=(Path(cache_dir) if cache_dir else self.preferences.parent/'music-cache')/SCORE_REVISION
        self.music_volume=.55; self.effects_volume=.75; self.muted=False
        self._load_preferences()
        self.banks=[]; self.keys=[None,None]; self.gains=[0.,0.]; self.active=0
        self.desired=None; self.intensity=0.; self.layer_mix=[.8,.72,.4,.4,.72,.45,.05]
        self.sections=[None,None]; self.deadlines=[0.,0.]; self.fade=[.65,.65]
        self.music_channels=2*len(LAYERS)
        self.cache=OrderedDict(); self.intros=OrderedDict(); self.pending=None; self.worker=None; self.failed=set()
        self.predicted=None; self.warmup=None; self.worker_unavailable=False
        self.cancel_file=Path(tempfile.gettempdir())/('ship-war-warmup-'+uuid.uuid4().hex)
        self.last_play={}
        try:
            if not pygame.mixer.get_init(): pygame.mixer.init(RATE,-16,1,512)
            pygame.mixer.set_num_channels(self.music_channels+24); pygame.mixer.set_reserved(self.music_channels)
            self.banks=[tuple(pygame.mixer.Channel(bank*len(LAYERS)+i) for i in range(len(LAYERS))) for bank in range(2)]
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
            for index in range(self.music_channels,pygame.mixer.get_num_channels()): pygame.mixer.Channel(index).stop()

    def play(self,name):
        if not self.enabled or self.muted or not self.effects_volume or name not in self.sounds: return
        now=pygame.time.get_ticks()
        # Avoid stacking the exact same gunshot dozens of times in one frame.
        gap=55 if name.startswith(('primary_','enemy_')) or name in ('shot_player','shot_enemy','hit') else 35
        if now-self.last_play.get(name,-1000)<gap: return
        self.last_play[name]=now
        # pygame.mixer.find_channel can return a reserved music channel.
        # Explicitly allocate only the dedicated SFX bank.
        for index in range(self.music_channels,pygame.mixer.get_num_channels()):
            channel=pygame.mixer.Channel(index)
            if not channel.get_busy():
                channel.play(self.sounds[name]); channel.set_volume(self.effects_volume)
                break

    def set_context(self,key,intensity=0.):
        if key in TRACKS:
            self.desired=key; self.intensity=max(0.,min(1.,intensity))

    def _executor(self):
        if self.worker_unavailable: return None
        if self.worker is None:
            try:
                # Spawn, rather than fork, is safe with an initialized SDL mixer
                # and behaves identically under Windows/VS Code and Linux.
                self.worker=ProcessPoolExecutor(max_workers=1,mp_context=multiprocessing.get_context('spawn'))
            except (OSError,RuntimeError) as exc:
                self.worker_unavailable=True; logging.warning('Music worker unavailable: %s',exc)
        return self.worker

    def begin_warmup(self):
        if not self.enabled: return None
        if self.preview_ready_count()==len(TRACKS): return None
        worker=self._executor()
        if worker is not None:
            try: self.warmup=worker.submit(prepare_previews,self.audio_dir,self.cache_dir,self.cancel_file)
            except (OSError,RuntimeError) as exc: logging.warning('Preview warmup unavailable: %s',exc)
        return self.warmup

    def preview_ready_count(self):
        return ready_preview_count(self.audio_dir,self.cache_dir)

    def prefetch(self,key):
        # One replaceable prediction; hovering over ten map nodes never queues
        # ten irrelevant jobs ahead of the actual destination.
        self.predicted=key if key in TRACKS else None

    def _cached(self,identity):
        cache=self.intros if identity[1]==-1 else self.cache
        if identity in cache:
            cache.move_to_end(identity); return cache[identity]
        return None

    def _schedule(self,key,section):
        identity=(key,section)
        if self.pending is not None or identity in self.failed or self._cached(identity) is not None: return
        worker=self._executor()
        if worker is not None:
            try: self.pending=(identity,worker.submit(render_job,self.audio_dir,self.cache_dir,key,section))
            except (OSError,RuntimeError) as exc:
                self.failed.add(identity); logging.warning('Music job unavailable: %s',exc)

    def _load_track(self,key,section):
        identity=(key,section)
        cached=self._cached(identity)
        if cached is not None: return cached
        # Small pre-rendered introductions can be loaded immediately. No score
        # synthesis or multi-megabyte movement decoding happens on scene entry.
        if section==-1:
            data=read_preview(self.audio_dir,self.cache_dir,key)
            if data:
                try: return self._remember(identity,[pygame.mixer.Sound(file=io.BytesIO(b)) for b in data])
                except (pygame.error,OSError): pass
        return None

    def _remember(self,identity,sounds):
        cache=self.intros if identity[1]==-1 else self.cache
        cache[identity]=sounds; cache.move_to_end(identity)
        limit=12 if identity[1]==-1 else 6
        while len(cache)>limit: cache.popitem(last=False)
        return sounds

    def _start(self,key,section,sounds):
        other=1-self.active
        # The expiring bank belongs to the old context; keep its tail only.
        if self.gains[other]>self.gains[self.active]: other=self.active
        same=self.keys[self.active]==key
        for channel,sound in zip(self.banks[other],sounds):
            channel.stop(); channel.play(sound,loops=-1); channel.set_volume(0.)
        self.keys[other]=key; self.sections[other]=section; self.gains[other]=0.
        self.deadlines[other]=time.monotonic()+sounds[0].get_length()-.12
        self.fade[other]=self.fade[1-other]=.22 if same else .65
        self.active=other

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
            identity,future=self.pending; self.pending=None
            try: self._remember(identity,[pygame.mixer.Sound(file=io.BytesIO(b)) for b in future.result()])
            except Exception as exc:
                self.failed.add(identity)
                logging.warning('Unable to render score movement %s: %s',identity,exc)
        if self.desired:
            key=self.desired; current=self.keys[self.active]; section=self.sections[self.active]
            if current!=key:
                sounds=self._load_track(key,0)
                if sounds: self._start(key,0,sounds)
                else:
                    preview=self._load_track(key,-1)
                    if preview: self._start(key,-1,preview)
                    else:
                        # Cold/invalid preview: never retain an unrelated score.
                        # Fade the old banks while the new cue is prepared.
                        self._schedule(key,-1)
                        if (key,-1) in self.failed: self._schedule(key,0)
            elif section==-1:
                sounds=self._load_track(key,0)
                if sounds: self._start(key,0,sounds)
                else: self._schedule(key,0)
            else:
                next_section=(section+1)%SECTIONS
                sounds=self._load_track(key,next_section)
                remaining=self.deadlines[self.active]-time.monotonic()
                if sounds and remaining<=0: self._start(key,next_section,sounds)
                elif sounds is None and remaining<6: self._schedule(key,next_section)
                # During the briefing/pause/map, prepare the likely next cue
                # before its entrance, then the current cue's following movement.
                if self.predicted and self.predicted!=key:
                    self._schedule(self.predicted,0)
                self._schedule(key,(self.sections[self.active]+1)%SECTIONS)
            # If a ready intro was just started, queue its full movement now.
            if self.keys[self.active]==key and self.sections[self.active]==-1: self._schedule(key,0)
        dt=max(0.,min(.25,dt)); drive=self.intensity
        section=self.sections[self.active] or 0
        # Changes in orchestration follow both gameplay and the musical form.
        target=(.92,.58+.32*drive,.15+.77*drive,.36+.53*drive,.83,
                (.66 if section in (1,2,3) else .40)+.13*drive,.05+.83*drive)
        for i,v in enumerate(target): self.layer_mix[i]+=(v-self.layer_mix[i])*min(1.,dt*1.6)
        for i in range(2):
            target_gain=1. if i==self.active and self.keys[i] is not None and self.keys[i]==self.desired else 0.
            change=dt/self.fade[i]
            if self.gains[i]<target_gain: self.gains[i]=min(target_gain,self.gains[i]+change)
            else: self.gains[i]=max(target_gain,self.gains[i]-change)
            if self.gains[i]==0. and target_gain==0. and self.keys[i]:
                for channel in self.banks[i]: channel.stop()
                self.keys[i]=None; self.sections[i]=None
        self._apply_volumes()

    def close(self):
        if self.warmup is not None and not self.warmup.done():
            try: self.cancel_file.touch()
            except OSError: pass
        if self.worker:
            try: self.worker.shutdown(wait=True,cancel_futures=True)
            except TypeError: self.worker.shutdown(wait=True)  # Python 3.8
        try: self.cancel_file.unlink(missing_ok=True)
        except OSError: pass
        if self.enabled:
            for bank in self.banks:
                for channel in bank: channel.stop()
        self.enabled=False

    def verify_packaged_audio(self):
        """Fail a packaged smoke test if an audio cue or stem is absent/invalid."""
        if not self.enabled or set(self.sounds)!=set(EFFECTS): return False
        try:
            for key in TRACKS:
                sounds=[pygame.mixer.Sound(str(self.audio_dir/key/'0'/(layer+'.wav'))) for layer in LAYERS]
                durations=[s.get_length() for s in sounds]
                if min(durations)<5 or max(durations)-min(durations)>.01: return False
                if not read_preview(self.audio_dir,self.audio_dir,key): return False
            sounds=[pygame.mixer.Sound(str(self.audio_dir/"menu"/"0"/(layer+".wav"))) for layer in LAYERS]
            self._remember(("menu",0),sounds)
            self.set_context("menu",.48)
            self._start("menu",0,sounds)
            if self.keys[self.active]!="menu" or not all(ch.get_busy() for ch in self.banks[self.active]): return False
            # Verify the frozen Windows executable can spawn its isolated audio
            # worker, not just decode packaged stems in the parent process.
            worker=self._executor()
            if worker is None: return False
            data=worker.submit(render_job,self.audio_dir,self.cache_dir,"menu",1).result(timeout=30)
            movement=[pygame.mixer.Sound(file=io.BytesIO(b)) for b in data]
            return len(movement)==len(LAYERS) and all(s.get_length()>5 for s in movement)
        except Exception as exc:
            logging.warning("Packaged audio smoke test failed: %s",exc)
            return False
