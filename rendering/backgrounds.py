"""Deterministic, vertically tileable planetary scenery."""
import math
import random
from functools import lru_cache
import pygame


def wrapped_ellipse(surface, color, rect, width=0):
    h = surface.get_height()
    for offset in (-h,0,h):
        pygame.draw.ellipse(surface,color,pygame.Rect(rect).move(0,offset),width)


def terrain(surface, rng, palette, count, size):
    w,h = surface.get_size()
    for _ in range(count):
        x,y = rng.randrange(w),rng.randrange(h)
        rx = rng.randint(*size)
        ry = rng.randint(max(3,rx//3),max(4,rx))
        wrapped_ellipse(surface,rng.choice(palette),(x-rx,y-ry,rx*2,ry*2))


@lru_cache(maxsize=4)
def planetary_background(level, width, height):
    if level not in (1,2,3):
        raise ValueError("Unsupported planetary background")
    # Render once at half resolution; smoothscale keeps distant terrain subdued.
    w,h = max(1,width//2),max(1,height//2)
    s = pygame.Surface((w,h))
    rng = random.Random(2026+level)
    d = pygame.draw
    if level == 1:
        s.fill((16,40,57))
        terrain(s,rng,[(23,54,64),(28,65,66),(39,75,66),(52,83,65),(63,85,62)],90,(16,58))
        terrain(s,rng,[(34,60,53),(45,72,57),(69,86,64),(78,91,70)],250,(3,19))
        # Mountain ridges and scattered settlement lights.
        for _ in range(55):
            x,y=rng.randrange(w),rng.randrange(h)
            for offset in (-h,0,h):
                d.lines(s,(83,96,81),False,[(x-8,y+offset+4),(x,y+offset-5),(x+9,y+offset+3)],1)
        for _ in range(120):
            x,y=rng.randrange(w),rng.randrange(h)
            if s.get_at((x,y)).g>65:
                d.circle(s,rng.choice([(112,108,72),(144,128,81)]),(x,y),1)
        clouds=[(68,91,99),(79,101,108),(94,113,117)]
        for _ in range(32):
            x,y=rng.randrange(w),rng.randrange(h)
            for k in range(5):
                wrapped_ellipse(s,rng.choice(clouds),(x+k*7-20,y+k*2-4,35,9))
    elif level == 2:
        # Horizontal atmospheric limb: vertically periodic, no scrolling seam.
        for x in range(w):
            t=x/max(1,w-1)
            glow=math.exp(-((t-.24)/.17)**2)
            blue=max(0,1-t*1.5)
            d.line(s,(int(7+17*blue+21*glow),int(12+33*blue+50*glow),int(26+60*blue+66*glow)),(x,0),(x,h))
        for _ in range(150):
            x,y=rng.randrange(w),rng.randrange(h)
            if x>w*.43:
                d.circle(s,rng.choice([(98,122,148),(142,158,177),(195,205,218)]),(x,y),1)
        for _ in range(38):
            x,y=rng.randrange(max(1,w//3)),rng.randrange(h)
            wrapped_ellipse(s,(54,88,120),(x-18,y-3,40,7))
    else:
        s.fill((43,45,53))
        terrain(s,rng,[(48,50,59),(54,55,63),(61,62,69),(37,39,47)],130,(8,44))
        for _ in range(65):
            x,y=rng.randrange(w),rng.randrange(h)
            r=rng.randint(4,28)
            wrapped_ellipse(s,(78,79,84),(x-r,y-r,r*2,r*2))
            wrapped_ellipse(s,(31,33,41),(x-r+2,y-r+2,max(1,r*2-4),max(1,r*2-4)))
            wrapped_ellipse(s,(49,50,58),(x-r+4,y-r+5,max(1,r*2-7),max(1,r*2-7)))
        for _ in range(450):
            x,y=rng.randrange(w),rng.randrange(h)
            d.circle(s,rng.choice([(66,67,74),(33,35,42),(83,83,88)]),(x,y),1)
    return pygame.transform.smoothscale(s,(width,height))
