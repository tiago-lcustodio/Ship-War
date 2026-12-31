"""Disk audio catalog and subprocess jobs; intentionally independent of Pygame.

All PCM comes from the unchanged score renderer. A version namespace prevents
stale compositions from being reused. Atomic archives make interrupted jobs safe.
"""
import io
import os
import tempfile
import wave
import zipfile
from pathlib import Path
from systems.music import LAYERS, RATE, TRACKS, render_wavs

CACHE_LIMIT = 256 * 1024 * 1024


def intro_path(root,key):
    return Path(root)/'previews'/(key+'.zip')


def movement_path(root,key,section):
    return Path(root)/'movements'/f'{key}-{section}.zip'


def valid_stems(stems):
    if len(stems)!=len(LAYERS): return False
    try:
        lengths=[]
        for data in stems:
            with wave.open(io.BytesIO(data),'rb') as w:
                if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(1,2,RATE): return False
                lengths.append(w.getnframes())
        return min(lengths)>0 and len(set(lengths))==1
    except (wave.Error,EOFError,ValueError): return False


def read_archive(path):
    try:
        with zipfile.ZipFile(path) as archive:
            stems=[archive.read(layer+'.wav') for layer in LAYERS]
        return stems if valid_stems(stems) else None
    except (OSError,ValueError,KeyError,zipfile.BadZipFile,RuntimeError): return None


def write_archive(path,stems):
    path=Path(path); tmp=None
    try:
        path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent,suffix='.tmp',delete=False) as handle: tmp=Path(handle.name)
        with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as archive:
            for layer,data in zip(LAYERS,stems): archive.writestr(layer+'.wav',data)
        os.replace(tmp,path)
        return True
    except OSError: return False
    finally:
        if tmp is not None:
            try: tmp.unlink(missing_ok=True)
            except OSError: pass


def trim_movements(root,limit=CACHE_LIMIT):
    """Only evict full movements, never the introductions. Best effort LRU."""
    try:
        entries=[]
        for file in (Path(root)/'movements').glob('*.zip'):
            try:
                info=file.stat(); entries.append((info.st_mtime,info.st_size,file))
            except OSError: pass
        total=sum(size for _,size,_ in entries)
        for _,size,file in sorted(entries):
            if total<=limit: break
            try: file.unlink(); total-=size
            except OSError: pass
    except OSError: pass


def read_preview(packaged,cache,key):
    for root in (packaged,cache):
        data=read_archive(intro_path(root,key))
        if data is not None: return data
    return None


def ready_preview_count(packaged,cache):
    # Fast progress indicator. The actual reader still validates the archives.
    return sum(intro_path(packaged,key).is_file() or intro_path(cache,key).is_file() for key in TRACKS)


def prepare_previews(packaged,cache,cancel_file=None):
    """Warm the whole one-bar catalog once, off the game/UI process."""
    ready=0
    for key in TRACKS:
        if cancel_file is not None and Path(cancel_file).is_file(): break
        if read_preview(packaged,cache,key) is not None: ready+=1; continue
        data=render_wavs(key,0,bars=1)
        if write_archive(intro_path(cache,key),data): ready+=1
        else: break  # read-only home: don't waste time rendering unusable files
    return ready


def render_job(packaged,cache,key,section):
    """Resolve packaged assets, then disk cache, then render and persist."""
    if section==-1:
        data=read_preview(packaged,cache,key)
        if data is None:
            data=render_wavs(key,0,bars=1); write_archive(intro_path(cache,key),data)
        return data
    paths=[Path(packaged)/key/str(section)/(layer+'.wav') for layer in LAYERS]
    try:
        data=[p.read_bytes() for p in paths]
        if valid_stems(data): return data
    except OSError: pass
    path=movement_path(cache,key,section); data=read_archive(path)
    if data is not None:
        try: os.utime(path,None)
        except OSError: pass
        return data
    data=render_wavs(key,section)
    if write_archive(path,data): trim_movements(cache)
    return data
