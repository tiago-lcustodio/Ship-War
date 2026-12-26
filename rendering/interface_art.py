"""Procedural interface illustrations; all generated once and cached."""
from functools import lru_cache
import random
import math
import pygame
from rendering.backgrounds import gas_globe, distant_world, starfield, ring_half
from rendering.ships import ship_surface
from rendering.structures import station_surface


@lru_cache(maxsize=8)
def space_backdrop(width, height, seed=42):
    s=pygame.Surface((max(1,width//2),max(1,height//2)))
    starfield(s,random.Random(seed),320)
    return pygame.transform.smoothscale(s,(width,height))


@lru_cache(maxsize=4)
def menu_backdrop(width,height):
    s=space_backdrop(width,height,91).copy()
    rng=random.Random(91)
    earth=distant_world(int(width*.23),rng,earth=True)
    earth=pygame.transform.smoothscale(earth,(int(width*.60),int(width*.60)))
    s.blit(earth,earth.get_rect(center=(int(width*.23),int(height*.39))))
    ship=ship_surface(0,int(width*.36))
    s.blit(ship,ship.get_rect(center=(width//2,int(height*.40))))
    for y in (12,height-13):
        pygame.draw.line(s,(63,93,109),(22,y),(width-22,y),1)
    return s


@lru_cache(maxsize=4)
def ending_backdrop(ending,width,height):
    s=space_backdrop(width,height,122 if ending=="leave" else 123).copy()
    if ending=="leave":
        for i in range(35):
            a=i*2*math.pi/35
            inner=95+(i%5)*16
            outer=inner+100+(i%4)*25
            center=(width//2, int(height*.47))
            pts=[(center[0]+int(r*math.cos(a)),center[1]+int(r*math.sin(a))) for r in (inner,outer)]
            pygame.draw.line(s,(40,66,88),*pts,2)
    else:
        earth=distant_world(int(width*.26),random.Random(123),earth=True)
        s.blit(earth,earth.get_rect(center=(int(width*.21),int(height*.59))))
    ship=ship_surface(0,int(width*.24))
    s.blit(ship,ship.get_rect(center=(width//2,int(height*.38))))
    return s


@lru_cache(maxsize=32)
def map_node(level,size=40):
    s=pygame.Surface((80,80),pygame.SRCALPHA)
    rng=random.Random(400+level)
    d=pygame.draw
    if level in (1,3,4,5,11,14):
        if level==1:
            globe=distant_world(33,rng,earth=True)
        elif level in (3,4):
            globe=distant_world(26 if level==4 else 34,rng)
        else:
            palette={5:[(151,70,44),(117,48,35),(186,101,65)],
                     11:[(195,160,85),(154,115,56),(218,182,105)],
                     14:[(141,119,110),(184,169,158),(111,87,80)]}[level]
            globe=gas_globe(32,palette,5,.18)
        s.blit(globe,globe.get_rect(center=(40,40)))
        if level==4:
            st=station_surface("lunar_exchange",38,29)
            s.blit(st,(40,8))
    elif level==2:
        for r,color in ((34,(45,92,146)),(28,(77,148,195)),(22,(28,63,94))):
            d.circle(s,color,(40,40),r)
        d.arc(s,(158,216,235),(10,10,60,60),.4,2.7,4)
    elif level==6:
        for x,y,r in ((24,25,11),(53,17,8),(48,47,16),(18,53,8),(67,65,7)):
            points=[(int(x+r*math.cos(a)),int(y+r*.8*math.sin(a))) for a in [0,1.3,2.4,3.5,4.8,5.7]]
            d.polygon(s,(121,128,137),points)
            d.line(s,(63,72,84),points[0],points[3],4)
    elif level in (7,8,12,13):
        palette={7:[(167,118,75),(191,155,109),(116,77,58)],
                 8:[(187,163,114),(150,125,83),(210,185,133)],
                 12:[(99,166,171),(113,183,185)],
                 13:[(64,109,179),(95,144,203),(51,85,152)]}[level]
        ringed=level in (8,12)
        radius=21 if ringed else 34
        tilt=-.28 if level!=12 else 1.18
        rings=[(1.21,1.45,(151,142,104)),(1.51,1.76,(118,117,101))] if level==8 else [(1.3,1.37,(95,146,154)),(1.52,1.59,(105,155,163))]
        if ringed:ring_half(s,(40,40),radius,tilt,rings,False)
        globe=gas_globe(radius,palette,9 if level!=12 else 3,tilt)
        s.blit(globe,globe.get_rect(center=(40,40)))
        if ringed:ring_half(s,(40,40),radius,tilt,rings,True)
    elif level==9:
        for x,y,r in ((15,21,4),(44,15,5),(62,39,7),(25,55,9),(53,65,3)):
            d.circle(s,(135,164,201),(x,y),r)
        d.arc(s,(81,107,144),(7,7,66,66),0,5,2)
    elif level==10:
        st=station_surface("ringward_bazaar",77,64)
        s.blit(st,st.get_rect(center=(40,40)))
    else:
        raise ValueError("Unknown map node")
    return pygame.transform.smoothscale(s,(size,size))
