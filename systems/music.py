"""Original, deterministic multi-stem score for Ship War (no external samples).
Each cue has eight bars, five phase-aligned stems and its own harmony/motif.
The same renderer is used by the Windows build and source-game fallback.
"""
import math
import random
import io
import wave
from array import array
from functools import lru_cache
from pathlib import Path
from collections import namedtuple

RATE = 22050
LAYERS = ('foundation', 'drums', 'pulse', 'melody', 'tension')
Track = namedtuple('Track', 'bpm root scale harmony motif voice drive')
MINOR = (0,2,3,5,7,8,10)
MAJOR = (0,2,4,5,7,9,11)
DORIAN = (0,2,3,5,7,9,10)
PHRYGIAN = (0,1,3,5,7,8,10)
LYDIAN = (0,2,4,6,7,9,11)
# Original thematic material; degree numbers are relative to each cue's scale.
TRACKS = {
    'menu': Track(94,48,DORIAN,(0,5,3,4),(0,4,2,6,5,3,2,4),'lead',.48),
    'map': Track(76,50,LYDIAN,(0,2,5,1),(4,6,2,3,7,6,4,1),'bell',.20),
    'market': Track(102,45,DORIAN,(0,3,4,1),(2,4,5,7,6,4,3,1),'pluck',.36),
    'briefing': Track(72,47,MINOR,(0,5,2,4),(0,2,4,3,1,2,6,4),'bell',.18),
    'boss': Track(146,41,PHRYGIAN,(0,1,5,4),(0,1,4,3,7,5,1,0),'brass',1.0),
    'victory': Track(106,48,MAJOR,(0,3,1,4),(0,2,4,7,6,4,5,7),'brass',.45),
    'defeat': Track(62,45,MINOR,(0,5,3,4),(4,2,1,0,-1,-3,1,0),'bell',.12),
    'ending_leave': Track(78,53,LYDIAN,(0,4,5,3),(0,4,7,6,4,2,3,0),'lead',.25),
    'ending_stay': Track(86,48,MAJOR,(0,5,3,4),(4,2,0,3,5,4,2,0),'pluck',.30),
    'level_1': Track(112,48,DORIAN,(0,3,5,4),(0,2,4,6,7,4,3,2),'lead',.60),
    'level_2': Track(120,50,MINOR,(0,5,6,4),(4,2,5,3,7,6,4,2),'pluck',.67),
    'level_3': Track(92,45,LYDIAN,(0,2,5,4),(7,4,6,3,2,4,1,0),'bell',.50),
    'level_4': Track(124,47,DORIAN,(0,4,3,1),(0,3,2,5,4,6,7,2),'lead',.72),
    'level_5': Track(128,43,PHRYGIAN,(0,1,5,4),(0,4,1,5,7,3,1,0),'brass',.78),
    'level_6': Track(136,46,MINOR,(0,6,3,5),(2,0,5,2,7,4,6,3),'pluck',.85),
    'level_7': Track(116,41,DORIAN,(0,4,5,3),(4,7,5,2,0,3,6,4),'brass',.78),
    'level_8': Track(108,52,LYDIAN,(0,2,4,1),(0,3,6,7,9,6,4,2),'bell',.65),
    'level_9': Track(132,44,MINOR,(0,5,1,4),(7,6,4,2,5,3,1,0),'lead',.90),
    'level_10': Track(142,42,PHRYGIAN,(0,5,1,4),(0,1,3,4,8,7,5,1),'brass',.95),
    'level_11': Track(122,49,DORIAN,(0,1,3,4),(3,5,4,7,6,2,4,1),'pluck',.75),
    'level_12': Track(98,51,LYDIAN,(0,3,2,4),(6,4,7,9,5,3,2,0),'bell',.64),
    'level_13': Track(104,46,MINOR,(0,3,6,5),(0,5,2,7,4,6,3,1),'lead',.72),
    'level_14': Track(90,40,PHRYGIAN,(0,1,3,5),(7,3,4,1,5,2,1,0),'bell',.66),
}


def pitch(track, degree, octave=0):
    div, index = divmod(degree, 7)
    return track.root + track.scale[index] + 12*(div+octave)


@lru_cache(maxsize=256)
def note(voice, midi, length):
    """Band-limited additive voices with envelopes and subtle modulation."""
    freq = 440 * 2**((midi-69)/12)
    # harmonic weights, attack, release. A voice is not just a different pitch.
    profiles = {
        'pad': ((1,.19,.13,.08),.15,.25),
        'bass': ((1,.36,.14,.07),.012,.08),
        'pluck': ((1,.48,.20,.10,.07),.005,.17),
        'bell': ((1,.0,.24,.11,.10),.006,.25),
        'lead': ((1,.29,.26,.11),.025,.10),
        'brass': ((1,.48,.29,.14,.08),.045,.12),
        'strings': ((1,.25,.31,.10,.08,.04),.08,.17),
    }
    weights, attack, release = profiles[voice]
    partials = [(k+1,w) for k,w in enumerate(weights) if w and freq*(k+1)<RATE*.43]
    scale = 1/max(1,sum(w for _,w in partials))
    weights = tuple(w if freq*(i+1)<RATE*.43 else 0 for i,w in enumerate(weights))+(0,)*(6-len(weights))
    w1,w2,w3,w4,w5,w6 = weights
    step = math.tau*freq/RATE
    a = max(1,min(length//3,int(RATE*attack)))
    r = max(1,min(length//2,int(RATE*release)))
    out = array('f')
    sin = math.sin
    for i in range(length):
        env = min(1,i/a,(length-1-i)/r)
        phase = step*i
        if voice in ('pad','strings','lead','brass'):
            phase += .12*sin(i*math.tau*5/RATE)
        val = (w1*sin(phase)+w2*sin(phase*2)+w3*sin(phase*3)+w4*sin(phase*4)+w5*sin(phase*5)+w6*sin(phase*6))*scale
        if voice in ('pluck','bell'):
            env *= math.exp(-2.5*i/length)
        out.append(val*env)
    return out


@lru_cache(maxsize=12)
def percussion(kind):
    duration = {'kick':.22,'snare':.16,'hat':.065,'tom':.28}[kind]
    n = int(RATE*duration); rng=random.Random(730+len(kind))
    out=array('f'); phase=0.; low=0.
    for i in range(n):
        t=i/n; noise=rng.uniform(-1,1); low=.82*low+.18*noise
        freq = (124-80*t) if kind=='kick' else (180-99*t)
        phase+=math.tau*freq/RATE
        if kind=='kick': val=.9*math.sin(phase)+.10*noise*(1-t)
        elif kind=='snare': val=.28*math.sin(phase)+.72*(noise-low)
        elif kind=='hat': val=(noise-low)*.85
        else: val=.82*math.sin(phase)+.18*low
        out.append(val*min(1,i/40)*(1-t)**3)
    return out


def render_track(key):
    """Return equal-length signed PCM arrays, with a silent loop seam per stem."""
    track=TRACKS[key]; beat=round(RATE*60/track.bpm); length=beat*32
    stems=[array('f',[0])*length for _ in LAYERS]
    def put(layer, pos, samples, gain):
        start=round(pos*beat)
        buf=stems[layer]
        for i in range(min(len(samples),length-start)):
            buf[start+i]+=samples[i]*gain
    def play(layer, pos, dur, deg, voice, gain, oct=0):
        put(layer,pos,note(voice,pitch(track,deg,oct),max(1,round(dur*beat))),gain)
    for bar in range(8):
        pos=bar*4; chord=track.harmony[bar%4]
        for deg in (chord,chord+2,chord+4,chord+6):
            play(0,pos,3.92,deg,'pad',.095,1)
        for b in (0,1.5,2,3):
            play(0,pos+b,.76 if b==0 else .44,chord+(4 if b==3 else 0),'bass',.27,-1)
        for b in range(4):
            if b in (0,2) or (track.drive>.7 and b==3):
                put(1,pos+b,percussion('kick'),.42)
            if b in (1,3): put(1,pos+b,percussion('snare'),.26)
            for off in (0,.5): put(1,pos+b+off,percussion('hat'),.11 if off else .07)
        for j in range(8):
            deg=chord+(0,4,2,6,4,2,7,4)[(j+bar%2)%8]
            play(2,pos+j*.5,.42,deg,'pluck' if track.voice!='pluck' else 'bell',.29,1+(j%4==3))
        # A/B phrase, harmonic resolution and a short answer voice.
        for j,(off,dur) in enumerate(((0,1.25),(1.5,.45),(2,1.25),(3.5,.42))):
            deg=track.motif[(bar*2+j)%len(track.motif)]
            if j==0 and bar in (3,7): deg=chord+4
            if bar==7 and j==3: deg=0
            play(3,pos+off,dur,deg,track.voice,.32,1)
            if bar>=4 and j in (0,2): play(3,pos+off+.25,.68,deg-2,'strings',.12,0)
        for j in range(4):
            play(4,pos+j,.71,chord+(0,4,0,6)[j],'brass',.20,0)
            if j%2==0 or track.drive>.7: put(4,pos+j+.5,percussion('tom'),.20)
        if bar%2==1: play(4,pos+2,1.7,chord+6,'strings',.15,2)
    result=[]
    for samples in stems:
        # Small end ramp holds even transient tails inside the loop boundary.
        fade=round(RATE*.012)
        result.append(array('h',(int(max(-.98,min(.98,s*min(1,i/fade,(length-1-i)/fade)))*32767)
                                 for i,s in enumerate(samples))))
    return result


def wav_bytes(samples):
    b=io.BytesIO()
    with wave.open(b,'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed'))
        w.writeframes(samples.tobytes())
    return b.getvalue()


def render_wavs(key):
    return [wav_bytes(s) for s in render_track(key)]


def export_all(folder):
    folder=Path(folder)
    for key in TRACKS:
        dest=folder/key; dest.mkdir(parents=True,exist_ok=True)
        for layer,data in zip(LAYERS,render_wavs(key)):
            (dest/(layer+'.wav')).write_bytes(data)
        print('Rendered',key,flush=True)
    note.cache_clear()
