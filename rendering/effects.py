"""Procedural effects and collectible artwork; no external image assets."""
import math
import random
from functools import lru_cache
import pygame


def point(cx, cy, angle, radius):
    return (round(cx + math.cos(angle)*radius), round(cy + math.sin(angle)*radius))


@lru_cache(maxsize=8)
def explosion_frames(size):
    frames = []
    for frame in range(3):
        s = pygame.Surface((192,192), pygame.SRCALPHA)
        d = pygame.draw
        rng = random.Random(417)
        radius = (34,60,79)[frame]
        d.circle(s,(238,67,30,65-frame*17),(96,96),radius+9)
        d.circle(s,(255,151,56,180-frame*48),(96,96),radius,3+frame)
        for k in range(18):
            a = rng.uniform(0,math.tau)
            r = radius*rng.uniform(.45,.98)
            x,y = point(96,96,a,r)
            d.circle(s,(194,62,31,160-frame*38),(x,y),max(3,22-frame*5))
            d.circle(s,(255,153,55,220-frame*55),(x,y),max(2,12-frame*3))
        if frame < 2:
            d.circle(s,(255,188,77),(96,96),26-frame*7)
            d.circle(s,(255,248,202),(96,96),14-frame*6)
        for k in range(28):
            a = rng.uniform(0,math.tau)
            r = min(91,radius*rng.uniform(.8,1.25))
            d.line(s,(255,191,83,255-frame*65),point(96,96,a,max(0,r-13)),point(96,96,a,r),2)
        frames.append(pygame.transform.smoothscale(s,(size,size)))
    return tuple(frames)


@lru_cache(maxsize=8)
def impact_surface(variant):
    s = pygame.Surface((30,30),pygame.SRCALPHA)
    rng = random.Random(variant)
    for i in range(9):
        a = rng.uniform(0,math.tau)
        r = rng.randint(7,14)
        pygame.draw.line(s,(255,180+i*7,90+i*12),point(15,15,a,3),point(15,15,a,r),1+(i%2))
    pygame.draw.circle(s,(255,255,224),(15,15),3)
    return s


@lru_cache(maxsize=8)
def pickup_surface(kind):
    s = pygame.Surface((102,102),pygame.SRCALPHA)
    d = pygame.draw
    color = {"credits":(245,210,70),"health":(90,240,130)}.get(kind,(80,220,250))
    d.circle(s,(*color,45),(51,51),48)
    if kind == "credits":
        d.circle(s,(69,57,30),(51,51),39)
        d.circle(s,color,(51,51),35,5)
        d.circle(s,(154,112,43),(51,51),27)
        d.lines(s,color,False,[(65,35),(40,35),(35,45),(65,57),(60,67),(35,67)],6)
        d.line(s,color,(51,28),(51,74),4)
    elif kind == "health":
        poly = [(51,10),(87,30),(87,72),(51,92),(15,72),(15,30)]
        d.polygon(s,(31,65,53),poly)
        d.lines(s,color,True,poly,5)
        d.rect(s,color,(43,28,16,46),border_radius=2)
        d.rect(s,color,(28,43,46,16),border_radius=2)
    else:
        d.rect(s,(26,59,73),(23,20,56,62),border_radius=8)
        d.rect(s,color,(23,20,56,62),4,border_radius=8)
        for y in (29,43,57,71):
            d.line(s,color,(12,y),(23,y),4)
            d.line(s,color,(79,y),(90,y),4)
        d.rect(s,(95,181,192),(36,34,30,34),border_radius=4)
        d.lines(s,(220,255,255),False,[(42,59),(42,42),(60,59),(60,42)],3)
    return pygame.transform.smoothscale(s,(34,34))


@lru_cache(maxsize=12)
def core_surface(frame):
    s = pygame.Surface((144,144),pygame.SRCALPHA)
    d = pygame.draw
    phase = frame*math.tau/12
    d.circle(s,(61,213,241,35),(72,72),66)
    d.circle(s,(91,226,250,120),(72,72),57,2)
    for i in range(3):
        a = phase+i*math.tau/3
        d.circle(s,(157,246,255),point(72,72,a,57),4)
    hull = [(72,12),(106,49),(96,108),(72,132),(48,108),(38,49)]
    d.polygon(s,(38,78,101),hull)
    d.lines(s,(130,220,243),True,hull,4)
    d.polygon(s,(103,215,240),[(72,25),(91,53),(72,116),(53,53)])
    d.polygon(s,(47,136,171),[(72,25),(91,53),(72,116),(72,53)])
    d.line(s,(225,255,255),(72,34),(72,103),4)
    return pygame.transform.smoothscale(s,(48,48))
