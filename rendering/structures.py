"""Original cached art for massive spacecraft, scenery props and trade stations."""
from functools import lru_cache
from zlib import crc32
import math
import pygame

BOSS_STYLES = {
    "dreadnought": ([(100,8),(155,20),(185,70),(190,145),(150,190),(50,190),(10,145),(15,70),(45,20)], (123,141,153),(255,112,70)),
    "carrier": ([(100,15),(135,12),(195,28),(190,151),(156,180),(130,140),(100,185),(70,140),(44,180),(10,151),(5,28),(65,12)], (123,130,113),(245,187,80)),
    "interdictor": ([(100,5),(130,54),(192,25),(176,115),(192,177),(135,152),(100,194),(65,152),(8,177),(24,115),(8,25),(70,54)], (101,145,161),(86,222,243)),
    "siege": ([(43,10),(157,10),(157,52),(192,52),(192,153),(141,153),(141,190),(59,190),(59,153),(8,153),(8,52),(43,52)], (147,116,92),(255,184,81)),
    "sentinel": ([(100,5),(150,23),(190,78),(177,150),(100,195),(23,150),(10,78),(50,23)], (124,115,156),(221,133,250)),
    "hive": ([(100,7),(132,31),(170,20),(190,78),(173,120),(192,165),(150,182),(100,192),(50,182),(8,165),(27,120),(10,78),(30,20),(68,31)], (142,137,91),(173,240,98)),
    "corsair": ([(100,12),(125,61),(195,8),(167,112),(190,160),(126,148),(100,193),(74,148),(10,160),(33,112),(5,8),(75,61)], (153,98,94),(255,140,104)),
    "overseer": ([(100,5),(138,40),(180,40),(195,96),(160,143),(138,190),(62,190),(40,143),(5,96),(20,40),(62,40)], (96,132,143),(255,99,190)),
}


@lru_cache(maxsize=32)
def boss_surface(style, width, height):
    # Unknown future IDs have a stable art assignment, not a gameplay assignment.
    if style not in BOSS_STYLES:
        style = tuple(BOSS_STYLES)[crc32(str(style).encode()) % len(BOSS_STYLES)]
    hull, alloy, light = BOSS_STYLES[style]
    s=pygame.Surface((200,200), pygame.SRCALPHA)
    d=pygame.draw
    d.polygon(s,(25,34,45),hull)
    inside=[(round(100+(x-100)*.92),round(100+(y-100)*.92)) for x,y in hull]
    d.polygon(s,alloy,inside)
    d.lines(s,tuple(min(255,c+45) for c in alloy),True,inside,3)
    for side in (-1,1):
        x=100+side*35
        d.rect(s,(38,49,59),(x-13,39,26,84),border_radius=6)
        for y in range(48,108,13):
            d.line(s,alloy,(x-9,y),(x+9,y),4)
        d.rect(s,(21,32,41),(x-8,110,16,29),border_radius=4)
        d.rect(s,light,(x-5,127,10,9),border_radius=3)
    d.ellipse(s,(29,40,53),(73,48,54,80))
    d.ellipse(s,light,(86,61,28,32),3)
    d.ellipse(s,(65,83,97),(92,67,16,20))
    for y in (146,157,168):
        d.line(s,light,(91,y),(109,y),3)
    return pygame.transform.smoothscale(s,(width,height))


@lru_cache(maxsize=32)
def obstacle_surface(kind, size):
    s=pygame.Surface((100,100),pygame.SRCALPHA)
    d=pygame.draw
    if kind=="rock":
        pts=[(44,5),(80,15),(96,45),(83,80),(54,96),(15,77),(5,42),(21,14)]
        d.polygon(s,(67,70,82),pts)
        d.polygon(s,(104,105,112),[(44,5),(80,15),(70,50),(39,44),(21,14)])
        d.polygon(s,(43,47,60),[(70,50),(83,80),(54,96),(15,77),(39,44)])
        d.ellipse(s,(47,52,62),(23,29,18,12))
    elif kind=="debris":
        d.polygon(s,(84,94,107),[(6,26),(55,8),(91,39),(72,60),(91,77),(50,91),(17,66)])
        d.polygon(s,(33,43,53),[(12,30),(54,18),(65,34),(53,70),(25,63)])
        for x in (28,39,50):
            d.line(s,(120,130,137),(x,28),(x+9,54),3)
        d.line(s,(43,53,64),(58,48),(83,83),5)
    elif kind=="mine":
        for i in range(8):
            a=i*math.pi/4
            d.line(s,(116,126,137),(50,50),(50+43*math.cos(a),50+43*math.sin(a)),8)
        d.circle(s,(38,48,59),(50,50),31)
        d.circle(s,(118,132,140),(50,50),28,4)
        d.circle(s,(242,143,74),(50,50),10)
    elif kind=="barrier":
        d.rect(s,(43,55,67),(8,22,84,56),border_radius=7)
        d.rect(s,(132,148,156),(13,27,74,46),3,border_radius=5)
        for x in range(23,78,13):
            d.line(s,(111,186,206),(x,34),(x,65),5)
    else:
        raise ValueError("Unknown obstacle type")
    return pygame.transform.smoothscale(s,(size,size))


# Distinct construction, paint and window lighting per existing trading post.
POST_ART = {
    "lunar_exchange": ("hub",(130,151,165),(103,213,228)),
    "ceres_market": ("scrap",(140,110,78),(235,172,83)),
    "ringward_bazaar": ("ring",(160,143,103),(244,212,131)),
    "outer_depot": ("dock",(102,135,147),(101,216,196)),
    "venus_market": ("domes",(157,130,81),(247,200,104)),
    "uranus_market": ("spindle",(98,151,157),(123,241,222)),
    "neptune_market": ("twin",(96,115,166),(135,169,250)),
    "pluto_market": ("outpost",(136,139,144),(223,205,175)),
}


@lru_cache(maxsize=32)
def station_surface(post_id, width, height):
    style,metal,light=POST_ART[post_id]
    s=pygame.Surface((240,180),pygame.SRCALPHA)
    d=pygame.draw
    dark=tuple(max(0,c-50) for c in metal)
    def block(rect):
        d.rect(s,dark,rect,border_radius=6)
        d.rect(s,metal,rect,3,border_radius=6)
        x,y,w,h=rect
        for px in range(x+8,x+w-5,13):
            d.rect(s,light,(px,y+h//2-2,5,4))
    def dome(x,y,r):
        d.circle(s,dark,(x,y),r)
        d.circle(s,metal,(x,y),r-3,4)
        d.ellipse(s,light,(x-r//2,y-r//4,r,r//2),3)
    d.line(s,dark,(20,90),(220,90),12)
    if style=="ring":
        d.ellipse(s,metal,(12,36,216,108),12)
        d.ellipse(s,dark,(24,47,192,86),4)
        dome(120,90,34)
    elif style=="scrap":
        for x,y,w,h in [(19,54,60,47),(81,70,66,66),(150,40,69,41),(158,94,49,37)]:
            block((x,y,w,h))
    elif style=="dock":
        block((20,58,200,64))
        for x in (35,87,140,192):
            d.rect(s,(30,41,53),(x,39,20,102))
            d.rect(s,metal,(x,39,20,102),3)
    elif style=="domes":
        for x,y,r in [(49,90,29),(120,75,43),(190,90,29)]:
            dome(x,y,r)
        block((66,116,108,24))
    elif style=="spindle":
        block((95,12,50,156))
        d.ellipse(s,metal,(27,60,186,60),9)
        dome(120,90,30)
    elif style=="twin":
        dome(64,90,47)
        dome(176,90,47)
        block((100,77,40,26))
    elif style=="outpost":
        block((76,65,88,55))
        for x in (19,175):
            block((x,76,46,28))
        d.line(s,metal,(120,66),(120,19),5)
        d.arc(s,light,(96,5,48,34),math.pi,2*math.pi,4)
    else:
        for x in (28,162):
            block((x,67,50,46))
        block((94,18,52,144))
        dome(120,90,39)
    for x in (13,227):
        d.circle(s,light,(x,90),4)
    return pygame.transform.smoothscale(s,(width,height))
