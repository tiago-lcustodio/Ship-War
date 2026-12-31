"""Original, deterministic multi-stem score for Ship War (no external samples).
Each cue has four eight-bar movements of seven synchronized stems.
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
LAYERS = ('pad', 'bass', 'drums', 'arpeggio', 'lead', 'counterpoint', 'tension')
SECTIONS = 4
SCORE_REVISION = 'score-v2'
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
    'password': Track(69,49,DORIAN,(0,2,4,5),(6,2,4,1,7,5,3,0),'bell',.14),
    'audio': Track(88,55,MAJOR,(0,1,3,4),(2,5,7,4,6,3,1,0),'pluck',.24),
    'loadout': Track(108,44,DORIAN,(0,4,1,3),(0,5,3,6,4,7,2,0),'brass',.40),
    'pause': Track(64,51,MINOR,(0,2,5,3),(5,2,0,1,4,6,3,0),'bell',.10),
    'ending_choice': Track(68,43,DORIAN,(0,3,1,4),(0,6,4,2,5,3,1,0),'strings',.16),
    'game_over': Track(60,42,PHRYGIAN,(0,3,1,4),(4,3,1,0,-1,2,1,0),'strings',.10),
    'coming_soon': Track(82,54,LYDIAN,(0,4,2,5),(2,6,7,4,1,3,5,0),'lead',.25),
}

# Independent trading-post identities, not a single shared market loop.
for location, profile in {
    4:(98,45,DORIAN,(0,3,4,1),(2,4,5,7,6,4,3,1),'pluck'),
    6:(112,46,MINOR,(0,5,3,4),(0,3,6,4,2,7,5,1),'lead'),
    8:(86,52,LYDIAN,(0,2,4,5),(7,4,6,2,5,3,1,0),'bell'),
    9:(94,43,DORIAN,(0,4,1,3),(4,2,5,7,3,6,1,0),'strings'),
    11:(110,49,DORIAN,(0,1,3,4),(3,5,7,4,2,6,1,0),'pluck'),
    12:(80,51,LYDIAN,(0,3,2,4),(6,2,4,7,5,1,3,0),'bell'),
    13:(90,46,MINOR,(0,6,3,5),(2,7,4,1,6,3,5,0),'lead'),
    14:(75,41,PHRYGIAN,(0,1,5,4),(0,4,1,5,2,7,3,0),'strings'),
}.items():
    TRACKS[f'market_{location}'] = Track(*profile,.33)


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


def render_track(key, section=0, bars=8):
    """A/B/C/D forms: exposition, development, bridge, recapitulation.
    Each movement changes harmony, rhythm, orchestration, melodic phrasing and
    register. All stems within it have the exact same sample count.
    A one-bar preview is used only while source-mode renders the full movement.
    """
    track=TRACKS[key]; section %= SECTIONS
    beat=round(RATE*60/track.bpm); length=beat*4*bars
    stems=[array('f',[0])*length for _ in LAYERS]
    signature=sum(ord(c) for c in key)%4
    calm=track.drive<.40
    def put(layer,pos,samples,gain):
        start=round(pos*beat); buf=stems[layer]
        for i in range(min(len(samples),length-start)):
            buf[start+i]+=samples[i]*gain
    def play(layer,pos,dur,deg,voice,gain,octave=0):
        put(layer,pos,note(voice,pitch(track,deg,octave),max(1,round(dur*beat))),gain)
    harmony=track.harmony
    harmonies=(harmony, (harmony[1],2,harmony[0],harmony[3]),
               (5,3,1,4), (harmony[0],harmony[2],harmony[1],harmony[3]))
    rhythm_patterns=((0,1.5,2.5),(0,.75,2,3.25),(0,2),(0,1,2.5,3.5))
    motifs=(track.motif, tuple(track.motif[(i+3)%8]+(1 if i%3==0 else 0) for i in range(8)),
            tuple(reversed(track.motif)),tuple(v+(7 if i in (2,5) else 0) for i,v in enumerate(track.motif)))
    motif=motifs[section]
    for bar in range(bars):
        pos=bar*4; chord=harmonies[section][bar%4]
        # A long pad, moving inner intervals, and independent bass movement.
        for index,degree in enumerate((chord,chord+2,chord+4,chord+6)):
            play(0,pos,3.91,degree,'strings' if section==2 or signature==1 else 'pad',.09,1+(index==3 and section==1))
        for j,b in enumerate(rhythm_patterns[(section+signature)%4] if section!=2 else rhythm_patterns[2]):
            degree=chord+(0,4,2,6)[j]
            play(1,pos+b,.65 if section!=2 else 1.65,degree,'bass',.30,-1)
        # Percussion changes from sparse groove to driving fills to half-time.
        for b in range(4):
            if b in ((0,2) if calm or section==2 else ((0,1,2,3) if section==1 else ((0,3) if signature==1 else (0,2)))):
                put(2,pos+b,percussion('kick'),.36 if not calm else .18)
            if b in ((2,) if section==2 else (1,3)):
                put(2,pos+b,percussion('snare'),.23 if not calm else .13)
            if section!=2 or b%2==0:
                for off in ((0,.5,.75) if section==3 and not calm else (0,.5)):
                    put(2,pos+b+off,percussion('hat'),(.085 if off else .05)*(0.65 if calm else 1))
        if bar in (3,7):
            for j in range(3): put(2,pos+3+j*.25,percussion('tom'),.13+.02*j)
        # Arpeggios alternate density, direction, and voicing.
        arp=(0,4,2,6,4,2,7,4) if section in (0,3) else (6,2,4,0,7,4,2,0)
        if signature==2: arp=(0,2,4,7,6,4,2,4)
        elif signature==3: arp=(4,0,6,2,7,2,4,0)
        steps=range(0,8,2) if section==2 else range(8)
        for j in steps:
            degree=chord+arp[(j+bar%2)%8]
            play(3,pos+j*.5,.40 if section!=2 else .78,degree,'bell' if section in (1,2) else 'pluck',.26,1+(j%4==3))
        # Designed phrase shapes, rests, motivic development, bridge and cadence.
        phrasing=(((0,.88),(1.25,.62),(2.25,1.22),(3.5,.42)),
                  ((0,.45),(.75,1.0),(2,.45),(2.75,1.02)),
                  ((0,1.65),(2,1.7)),
                  ((0,.68),(1,.68),(2,1.05),(3.5,.42)))[section]
        for j,(off,dur) in enumerate(phrasing):
            deg=motif[(bar*(2 if section!=2 else 1)+j)%8]
            if bar==7 and j==len(phrasing)-1: deg=chord+4
            voice=track.voice if section!=2 else ('bell' if track.voice!='bell' else 'strings')
            play(4,pos+off,dur,deg,voice,.34,1+(section==3 and bar>=4 and j==0))
        # Countermelody is a separate instrument and deliberately enters/leaves.
        if (bar>=2 and section in (0,1)) or section in (2,3):
            for j,off in enumerate((.5,2.5) if section!=2 else (1,3)):
                deg=chord+(2,4,6,1)[(bar+j+section)%4]
                play(5,pos+off,1.05 if section!=2 else .82,deg,'strings' if section!=2 else 'pluck',.26,1)
        # Brass accents/toms rise dynamically in combat, with changing patterns.
        if section!=2 or not calm:
            for j in range(2 if calm else 4):
                off=j*(2 if calm else 1)
                play(6,pos+off,.65,chord+(0,4,2,6)[j],'brass',.20,0)
                if not calm and (j%2==0 or section==3): put(6,pos+off+.5,percussion('tom'),.18)
        if bar in (3,7): play(6,pos+2,1.7,chord+6,'strings',.13,2)
    result=[]; fade=round(RATE*.012)
    for samples in stems:
        result.append(array('h',(int(max(-.98,min(.98,s*min(1,i/fade,(length-1-i)/fade)))*32767)
                                 for i,s in enumerate(samples))))
    return result


def wav_bytes(samples):
    b=io.BytesIO()
    with wave.open(b,'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed'))
        w.writeframes(samples.tobytes())
    return b.getvalue()


def render_wavs(key, section=0, bars=8):
    return [wav_bytes(s) for s in render_track(key,section,bars)]


def export_all(folder):
    # Only the first movement is bundled; all subsequent movements use the same
    # renderer in source and installed copies, keeping the installer compact.
    folder=Path(folder)/SCORE_REVISION
    for key in TRACKS:
        dest=folder/key/'0'; dest.mkdir(parents=True,exist_ok=True)
        for layer,data in zip(LAYERS,render_wavs(key,0)):
            (dest/(layer+'.wav')).write_bytes(data)
        print('Rendered',key,flush=True)
    note.cache_clear()
