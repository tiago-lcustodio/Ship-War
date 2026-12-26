"""Deterministic, vertically tileable planetary scenery."""
import math
import random
from functools import lru_cache
import pygame
from rendering.structures import obstacle_surface


PROCEDURAL_LEVELS = frozenset(range(1, 15))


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


    # Dim wreckage in the asteroid field is scenery, never a hitbox.
    for x, y, size in ((int(w*.09),int(h*.34),24),(int(w*.91),int(h*.78),30)):
        prop = obstacle_surface("debris", size).copy()
        prop.set_alpha(105)
        wrapped_blit(surface, prop, (x,y))


def gas_globe(radius, palette, bands, tilt=0, storm=None):
    """A softly lit procedural sphere with curved atmospheric bands."""
    radius = max(4, radius)
    disk = pygame.Surface((2*radius+1, 2*radius+1), pygame.SRCALPHA)
    c, s = math.cos(tilt), math.sin(tilt)
    for y in range(2*radius+1):
        ny = (y-radius)/radius
        for x in range(2*radius+1):
            nx = (x-radius)/radius
            q = nx*nx + ny*ny
            if q > 1:
                continue
            z = math.sqrt(1-q)
            lon, lat = nx*c + ny*s, -nx*s + ny*c
            t = (lat + .05*math.sin(8*lon + 2*lat) + .06*(1-z))*bands
            i = math.floor(t)
            mix = (1 + math.cos(math.pi*(t-i)))*.5
            a, b = palette[i % len(palette)], palette[(i+1) % len(palette)]
            rgb = tuple(a[k]*mix + b[k]*(1-mix) for k in range(3))
            if storm:
                sx, sy, rx, ry, color = storm
                e = ((lon-sx)/rx)**2 + ((lat-sy)/ry)**2
                if e < 1:
                    blend = min(1, (1-e)*4) * (.78+.16*math.cos(15*e))
                    rgb = tuple(rgb[k]*(1-blend) + color[k]*blend for k in range(3))
            light = .30 + .70*max(0, -.5*nx - .35*ny + .79*z)
            disk.set_at((x,y), tuple(int(v*light) for v in rgb)+(255,))
    return disk


def ring_half(surface, center, radius, tilt, bands, front):
    """Draw a half-annulus in perspective; globe covers the far half."""
    c, s = math.cos(tilt), math.sin(tilt)
    start = 0 if front else math.pi
    angles = [start+math.pi*i/64 for i in range(65)]
    cx, cy = center
    def arc(r):
        return [(round(cx+r*(math.cos(a)*c-.37*math.sin(a)*s)),
                 round(cy+r*(math.cos(a)*s+.37*math.sin(a)*c))) for a in angles]
    for inner, outer, color in bands:
        pygame.draw.polygon(surface, color, arc(radius*outer) + arc(radius*inner)[::-1])


def jupiter(surface, rng):
    w,h = surface.get_size()
    starfield(surface, rng, 190)
    radius = max(4,int(w*.57))
    globe = gas_globe(radius, [(148,111,83),(108,72,58),(171,138,108),
                               (121,89,70),(191,158,126),(105,77,65)], 17, -.14,
                      (.30,.28,.31,.12,(163,77,53)))
    surface.blit(globe, globe.get_rect(center=(int(w*.23), int(h*.56))))
    wrapped_blit(surface, distant_world(int(w*.065),rng), (int(w*.85),int(h*.14)))


def saturn(surface, rng):
    w,h = surface.get_size()
    starfield(surface,rng,200)
    center = (int(w*.55),int(h*.49))
    radius = max(4,int(w*.27))
    tilt = -.32
    rings = [(1.22,1.38,(89,77,59)),(1.39,1.67,(123,108,80)),
             (1.69,1.76,(52,49,47)),(1.77,1.99,(104,93,74)),
             (2.00,2.12,(71,67,58))]
    ring_half(surface,center,radius,tilt,rings,False)
    globe = gas_globe(radius,[(158,134,98),(141,119,87),(163,144,109),
                             (123,107,82)],10,tilt)
    surface.blit(globe,globe.get_rect(center=center))
    ring_half(surface,center,radius,tilt,rings,True)


def outer_system(surface, rng):
    w,h = surface.get_size()
    starfield(surface,rng,380)
    # Distant Sun and a faint dust stream, not projectiles.
    sun = (int(w*.14),int(h*.19))
    for r,color in [(15,(19,24,36)),(9,(39,42,48)),(4,(108,105,88)),(2,(172,160,117))]:
        wrapped_ellipse(surface,color,(sun[0]-r,sun[1]-r,2*r,2*r))
    for _ in range(65):
        x=rng.randrange(w)
        y=int(h*(.72-.25*x/max(w,1)))+rng.randint(-35,35)
        radius=rng.randint(1,5)
        wrapped_ellipse(surface,rng.choice([(30,36,51),(43,45,57),(56,55,65)]),
                        (x-radius,y-radius,2*radius,2*radius))
    wrapped_blit(surface,distant_world(int(w*.17),rng), (int(w*.92),int(h*.68)))


def deep_space_station(surface, rng):
    w,h = surface.get_size()
    starfield(surface,rng,210)
    # Original orbital megastructure, a distant backdrop behind the battle.
    center=(int(w*.23),int(h*.50))
    radius=max(5,int(w*.34))
    tilt=-.42
    bands=[(.93,1.06,(48,55,67)),(.96,1.01,(64,70,79))]
    ring_half(surface,center,radius,tilt,bands,False)
    cx,cy=center
    draw=pygame.draw
    for angle in (0,math.pi/2,math.pi,3*math.pi/2):
        a=angle+tilt
        end=(int(cx+radius*math.cos(a)),int(cy+radius*.37*math.sin(a)))
        draw.line(surface,(33,41,53),(cx,cy),end,13)
        draw.line(surface,(63,69,80),(cx,cy),end,3)
    # Long central docking spine with modular habitation decks.
    draw.polygon(surface,(38,45,58),[(cx-18,cy-113),(cx+19,cy-113),
                                     (cx+30,cy+98),(cx-29,cy+98)])
    for dy in (-92,-57,-22,21,58,89):
        width=30 if abs(dy)>60 else 43
        rect=pygame.Rect(cx-width,cy+dy-8,2*width,16)
        draw.rect(surface,(55,62,76),rect,border_radius=3)
        draw.rect(surface,(76,81,91),rect,1,border_radius=3)
        for dx in range(-width+5,width-3,8):
            draw.rect(surface,(100,107,100),(cx+dx,cy+dy-2,3,2))
    draw.ellipse(surface,(79,85,97),(cx-25,cy-22,50,44))
    draw.ellipse(surface,(38,49,67),(cx-18,cy-14,36,29))
    ring_half(surface,center,radius,tilt,bands,True)
    for dx,dy in ((105,-104),(115,92)):
        rect=pygame.Rect(cx+dx-24,cy+dy-6,48,12)
        draw.rect(surface,(40,51,68),rect)
        for k in range(rect.left+4,rect.right,6):
            draw.line(surface,(64,75,89),(k,rect.top),(k,rect.bottom-1))
        draw.line(surface,(48,54,66),(cx,cy),(cx+dx,cy+dy),2)


def venus(surface, rng):
    w,h = surface.get_size()
    # Seen from within the dense cloud deck. All filaments repeat vertically.
    surface.fill((75,54,32))
    for y in range(h):
        for x in range(w):
            phase=2*math.pi*y/h
            wave=math.sin(x/max(1,w)*13 + 2.4*math.sin(phase))
            fine=math.sin(x/max(1,w)*29 - 1.7*math.cos(2*phase))
            t=(wave+1)*.5*.7+(fine+1)*.5*.3
            surface.set_at((x,y),(int(81+39*t),int(57+31*t), int(35+17*t)))
    for _ in range(110):
        x,y=rng.randrange(w),rng.randrange(h)
        width=rng.randint(22,88)
        height=rng.randint(3,13)
        wrapped_ellipse(surface,rng.choice([(109,83,46),(98,73,42),(127,99,57)]),
                        (x-width//2,y-height//2,width,height))
    # A few low-contrast translucent-looking cloud streaks, spaced vertically.
    for k in range(9):
        y0=int(h*k/9)
        points=[(x,y0+int(9*math.sin(x/max(1,w)*5+k))) for x in range(w+1)]
        for offset in (-h,0,h):
            pygame.draw.lines(surface,(130,101,59),False,
                              [(x,y+offset) for x,y in points],2)


def uranus(surface, rng):
    w,h=surface.get_size()
    starfield(surface,rng,190)
    center=(int(w*.57),int(h*.49))
    radius=max(4,int(w*.32))
    tilt=1.27
    rings=[(1.24,1.28,(52,72,82)),(1.39,1.43,(80,99,105)),
           (1.54,1.59,(47,68,79)),(1.69,1.72,(54,73,82))]
    ring_half(surface,center,radius,tilt,rings,False)
    globe=gas_globe(radius,[(89,149,154),(100,158,160),(94,151,155),
                           (81,139,147)],7,tilt)
    surface.blit(globe,globe.get_rect(center=center))
    ring_half(surface,center,radius,tilt,rings,True)
    wrapped_blit(surface,distant_world(int(w*.035),rng),(int(w*.12),int(h*.79)))


def neptune(surface, rng):
    w,h=surface.get_size()
    starfield(surface,rng,220)
    radius=max(4,int(w*.46))
    globe=gas_globe(radius,[(64,101,159),(55,84,141),(76,116,168),
                            (49,77,134),(91,128,177)],15,-.26,
                    (-.23,-.16,.32,.17,(27,42,93)))
    surface.blit(globe,globe.get_rect(center=(int(w*.72),int(h*.55))))
    wrapped_blit(surface,distant_world(int(w*.065),rng),(int(w*.17),int(h*.18)))


def pluto(surface, rng):
    w,h=surface.get_size()
    starfield(surface,rng,280)
    r=max(4,int(w*.38))
    size=2*r+1
    disk=pygame.Surface((size,size),pygame.SRCALPHA)
    # Broad pale ice region inspired by Pluto's heart-shaped plain.
    for y in range(size):
        ny=(y-r)/r
        for x in range(size):
            nx=(x-r)/r
            q=nx*nx+ny*ny
            if q>1:
                continue
            z=math.sqrt(1-q)
            a=math.sin(16*nx+3*math.cos(9*ny))*math.cos(13*ny)
            b=math.sin(25*ny+7*nx)*.5
            ice=min(((nx+.20)/.36)**2+((ny+.20)/.28)**2,
                    ((nx-.16)/.34)**2+((ny+.17)/.31)**2,
                    ((nx+.015)/.35)**2+((ny-.14)/.39)**2)
            frost=max(0,min(1,(1.1-ice+ .15*a)*3))
            rgb=(95+28*a+13*b,76+21*a+9*b,72+16*a+7*b)
            color=tuple(rgb[k]*(1-frost)+(168,157,145)[k]*frost for k in range(3))
            light=.32+.68*max(0,-.55*nx-.3*ny+.78*z)
            disk.set_at((x,y),tuple(max(0,int(v*light)) for v in color)+(255,))
    wrapped_blit(surface,disk,(int(w*.35),int(h*.58)))
    wrapped_blit(surface,distant_world(int(w*.13),rng),(int(w*.80),int(h*.19)))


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
    elif level == 7:
        jupiter(s, rng)
    elif level == 8:
        saturn(s, rng)
    elif level == 9:
        outer_system(s, rng)
    elif level == 10:
        deep_space_station(s, rng)
    elif level == 11:
        venus(s, rng)
    elif level == 12:
        uranus(s, rng)
    elif level == 13:
        neptune(s, rng)
    elif level == 14:
        pluto(s, rng)
    return pygame.transform.smoothscale(s,(width,height))
