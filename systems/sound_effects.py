"""Original procedural weapon and event sounds."""
import math
import random
from array import array
from systems.music import RATE, wav_bytes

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
        'primary_0':(.108,1050,360,.05,'laser',.24),
        'primary_1':(.084,1550,550,.09,'laser',.23),
        'primary_2':(.16,1100,300,.07,'twin',.24),
        'primary_3':(.25,240,62,.34,'heavy',.35),
        'primary_4':(.19,830,160,.22,'spread',.26),
        'primary_5':(.23,1350,220,.14,'plasma',.29),
        'primary_6':(.17,1700,85,.22,'alien',.30),
        'secondary_1':(.32,140,790,.55,'rocket',.29),
        'secondary_2':(.34,650,140,.22,'plasma',.30),
        'secondary_3':(.50,95,370,.30,'alien',.32),
        'secondary_4':(.38,320,950,.08,'chime',.27),
        'secondary_5':(.45,1800,180,.62,'electric',.34),
        'enemy_basic':(.13,390,105,.17,'laser',.20),
        'enemy_fast':(.085,760,240,.12,'laser',.19),
        'enemy_diver':(.14,540,140,.30,'rocket',.22),
        'enemy_armored':(.18,260,90,.25,'twin',.25),
        'enemy_ace':(.14,680,110,.17,'plasma',.22),
        'enemy_formation':(.12,450,200,.07,'twin',.18),
        'enemy_heavy':(.25,190,66,.4,'spread',.31),
        'enemy_elite':(.19,1000,280,.24,'alien',.26),
        'enemy_boss':(.34,150,50,.45,'heavy',.34),
        'explosion_heavy':(.68,86,28,.82,'heavy',.42),
        'explosion_boss':(.95,100,22,.86,'heavy',.43),
        'explosion_player':(.85,175,32,.78,'heavy',.40),
        'missile_hit':(.28,220,65,.60,'heavy',.29),
        'plasma_detonation':(.65,430,40,.48,'plasma',.40),
        'shield_1':(.16,850,480,.06,'chime',.24),
        'shield_2':(.20,1150,400,.12,'twin',.26),
        'shield_recharge':(.33,330,880,.03,'chime',.21),
        'reactive_armor':(.22,165,60,.45,'heavy',.28),
        'emergency_repair':(.46,440,990,.04,'chime',.27),
        'phase_shield':(.27,1600,420,.09,'alien',.25),
        'overheat':(.34,340,85,.20,'electric',.23),
        'cooled':(.19,300,620,.00,'chime',.18),
        'credits':(.17,740,1480,.00,'chime',.20),
        'health':(.30,330,700,.02,'chime',.22),
        'nav_chip':(.45,540,1210,.02,'alien',.23),
        'core_piece':(.72,392,1568,.00,'chime',.29),
        'equip':(.22,260,740,.05,'twin',.20),
        'pause':(.13,520,220,.00,'sine',.17),
        'resume':(.14,220,520,.00,'sine',.17),
        'arrive':(.32,520,1040,.00,'chime',.21),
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
        elif voice=='twin': value=(.55*value+.45*math.sin(phase*1.17))* (.62+.38*math.sin(t*math.tau*3)**2)
        elif voice=='spread': value=.52*value+.26*math.sin(phase*.72)+.22*math.sin(phase*1.45)
        elif voice=='plasma': value=math.sin(phase+2.6*math.sin(phase*.31))*.75+.25*math.sin(phase*.5)
        elif voice=='alien': value=math.sin(phase+3.2*math.sin(phase*.51))* (.60+.40*math.sin(t*math.tau*7)**2)
        elif voice=='electric': value=.55*math.sin(phase+2*white)+.45*math.sin(phase*2.7)
        elif voice=='heavy': value=.7*math.sin(phase*.5)+.3*math.sin(phase*1.8)
        elif voice=='rocket': value=.58*math.sin(phase)+.42*math.sin(phase*.48)
        noisy=low*1.8 if name.startswith('explosion') or voice=='heavy' else white
        envelope=min(1,i/max(1,RATE*.004))*(1-t)**(1.7 if name.startswith('explosion') else 1.1)
        out.append(int(max(-1,min(1,((1-noise)*value+noise*noisy)*envelope*gain))*32767))
    return wav_bytes(out)


EFFECTS=('shot_player','shot_enemy','hit','explosion','player_hit','pickup','level_start',
         'level_complete','select','confirm','purchase','travel','boss_warning','error',
         *(f'primary_{i}' for i in range(7)),*(f'secondary_{i}' for i in range(1,6)),
         *(f'enemy_{i}' for i in ('basic','fast','diver','armored','ace','formation','heavy','elite','boss')),
         'explosion_heavy','explosion_boss','explosion_player','missile_hit','plasma_detonation',
         'shield_1','shield_2','shield_recharge','reactive_armor','emergency_repair','phase_shield',
         'overheat','cooled','credits','health','nav_chip','core_piece','equip','pause','resume','arrive')
