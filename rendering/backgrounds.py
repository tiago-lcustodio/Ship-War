"""Deterministic, vertically tileable planetary scenery."""
import math
import random
from functools import lru_cache
import pygame


PROCEDURAL_LEVELS = frozenset(range(1, 7))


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


def wrapped_polygon(surface, color, points, width=0):
    h = surface.get_height()
    for offset in (-h, 0, h):
        pygame.draw.polygon(surface, color, [(x, y + offset) for x, y in points], width)


def wrapped_blit(surface, image, center):
    rect = image.get_rect(center=center)
    h = surface.get_height()
    for offset in (-h, 0, h):
        surface.blit(image, rect.move(0, offset))


def starfield(surface, rng, count):
    w, h = surface.get_size()
    surface.fill((7, 12, 25))
    # Subtle, periodic dust lane, with stars below the contrast of gameplay sprites.
    for y in range(h):
        for x in range(0, w, 4):
            lane = x / max(1, w) - .45 - .18 * math.sin(2 * math.pi * y / h)
            glow = int(12 * math.exp(-18 * lane * lane))
            pygame.draw.line(surface, (7 + glow // 2, 12 + glow // 2, 25 + glow),
                             (x, y), (min(x + 3, w - 1), y))
    for _ in range(count):
        x, y = rng.randrange(w), rng.randrange(h)
        color = rng.choice([(48, 63, 87), (76, 89, 113), (114, 128, 150)])
        surface.set_at((x, y), color)


def distant_world(radius, rng, earth=False):
    """Generate a shaded disk; texture is clipped to the visible globe."""
    radius = max(4, radius)
    size = 2 * radius + 1
    disk = pygame.Surface((size, size), pygame.SRCALPHA)
    base = (42, 76, 105) if earth else (68, 72, 83)
    disk.fill((*base, 255))
    for _ in range(40 if earth else 80):
        x, y = rng.randrange(size), rng.randrange(size)
        r = rng.randint(2, max(2, radius // (3 if earth else 7)))
        if earth:
            color = rng.choice([(52, 87, 77), (73, 94, 79), (101, 115, 110)])
            pygame.draw.ellipse(disk, color, (x-r, y-r//2, 2*r, max(2, r)))
        else:
            pygame.draw.circle(disk, (43, 46, 56), (x, y), r)
            pygame.draw.arc(disk, (98, 100, 109), (x-r, y-r, 2*r, 2*r),
                            math.pi / 4, math.pi * 1.25, 1)
    # One-time per-pixel lighting, no work in the gameplay loop.
    for y in range(size):
        ny = (y - radius) / radius
        for x in range(size):
            nx = (x - radius) / radius
            q = nx*nx + ny*ny
            if q > 1:
                disk.set_at((x, y), (0, 0, 0, 0))
                continue
            nz = math.sqrt(1-q)
            light = max(0, -.68*nx - .35*ny + .64*nz)
            shade = .25 + .75 * light
            c = disk.get_at((x, y))
            disk.set_at((x, y), (int(c.r*shade), int(c.g*shade), int(c.b*shade), 255))
    return disk


def lunar_orbit(surface, rng):
    w, h = surface.get_size()
    starfield(surface, rng, 240)
    moon = distant_world(max(4, int(w*.47)), rng)
    wrapped_blit(surface, moon, (int(w*.04), int(h*.58)))
    earth = distant_world(max(4, int(w*.095)), rng, earth=True)
    wrapped_blit(surface, earth, (int(w*.79), int(h*.20)))
    # Distant orbital station silhouette, deliberately not a collidable object.
    station = pygame.Surface((66, 26), pygame.SRCALPHA)
    pygame.draw.rect(station, (37, 49, 64), (3, 8, 60, 10))
    for x in (3, 43):
        pygame.draw.rect(station, (32, 52, 77), (x, 3, 20, 20))
        for k in range(x+3, x+20, 5):
            pygame.draw.line(station, (48, 64, 82), (k, 4), (k, 22))
    pygame.draw.rect(station, (67, 72, 81), (26, 6, 14, 14))
    pygame.draw.circle(station, (91, 96, 102), (33, 13), 3)
    wrapped_blit(surface, station, (int(w*.72), int(h*.70)))


def mars(surface, rng):
    w, h = surface.get_size()
    surface.fill((63, 31, 29))
    terrain(surface, rng, [(70, 36, 30), (85, 42, 31), (94, 48, 35),
                           (107, 55, 39), (79, 38, 30)], 150, (12, 58))
    terrain(surface, rng, [(94, 49, 34), (113, 63, 43), (77, 39, 33)],
            250, (3, 17))
    # Sinuous canyon with periodic centerline, so the two scrolling tiles meet.
    points = []
    for y in range(h+1):
        phase = 2 * math.pi * y / h
        x = w * (.32 + .10*math.sin(phase) + .045*math.sin(3*phase + .7))
        points.append((int(x), y))
    for color, width, dx in [((122, 68, 46), 29, 2), ((59, 31, 29), 22, 0),
                              ((44, 25, 27), 11, -2)]:
        for offset in (-h, 0, h):
            pygame.draw.lines(surface, color, False,
                              [(x+dx, y+offset) for x,y in points], width)
    for _ in range(38):
        x, y = rng.randrange(w), rng.randrange(h)
        r = rng.randint(4, 23)
        wrapped_ellipse(surface, (126, 71, 48), (x-r, y-r, 2*r, 2*r))
        wrapped_ellipse(surface, (64, 33, 28), (x-r+2, y-r+2, 2*r-4, 2*r-4))
        wrapped_ellipse(surface, (88, 46, 32), (x-r+4, y-r+4, max(1,2*r-6), max(1,2*r-6)))
    # Far settlements: subdued lights, small enough not to resemble pickups.
    for _ in range(10):
        x, y = rng.randrange(w), rng.randrange(h)
        for dx, dy in ((0, 0), (3, 1), (1, 3)):
            wrapped_ellipse(surface, (129, 101, 68), (x+dx, y+dy, 2, 2))


def asteroid_belt(surface, rng):
    w, h = surface.get_size()
    starfield(surface, rng, 260)
    # Two depth bands; rocks are far scenery, not hitboxes or enemies.
    for count, low, high, palette in [
        (100, 2, 7, ((27, 34, 49), (42, 47, 58), (20, 26, 39))),
        (32, 8, 26, ((42, 44, 54), (65, 64, 70), (27, 31, 43))),
    ]:
        for _ in range(count):
            x, y = rng.randrange(w), rng.randrange(h)
            r = rng.randint(low, high)
            angle = rng.random() * 2 * math.pi
            points = []
            for k in range(9):
                a = angle + 2 * math.pi * k / 9
                rr = r * rng.uniform(.68, 1.14)
                points.append((int(x + rr*math.cos(a)), int(y + rr*.79*math.sin(a))))
            wrapped_polygon(surface, palette[0], points)
            center = (x-r//5, y-r//6)
            wrapped_polygon(surface, palette[1], [center, *points[:4]])
            wrapped_polygon(surface, palette[2], [center, *points[4:], points[0]])
            if r >= 12:
                rr = max(2, r//5)
                wrapped_ellipse(surface, palette[2], (x-rr, y-rr, rr*2, rr))


@lru_cache(maxsize=4)
def planetary_background(level, width, height):
    if level not in PROCEDURAL_LEVELS:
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
    elif level == 3:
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
    elif level == 4:
        lunar_orbit(s, rng)
    elif level == 5:
        mars(s, rng)
    elif level == 6:
        asteroid_belt(s, rng)
    return pygame.transform.smoothscale(s,(width,height))
