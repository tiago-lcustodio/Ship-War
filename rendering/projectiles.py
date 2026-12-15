"""Cached projectile artwork. Preserve legacy collision surface sizes."""
from functools import lru_cache
import pygame

COLORS = ((120,220,255),(80,255,255),(100,255,150),(255,170,70),
          (255,100,190),(190,100,255),(255,245,170))


def canvas():
    return pygame.Surface((48,120), pygame.SRCALPHA)


def finish(s, height=30):
    return pygame.transform.smoothscale(s,(12,height))


@lru_cache(maxsize=16)
def primary_projectile(weapon_id):
    c = COLORS[weapon_id]
    s = canvas()
    d = pygame.draw
    if weapon_id == 3:
        d.ellipse(s, (*c,70),(1,3,46,114))
        d.ellipse(s,c,(5,8,38,99))
        d.ellipse(s,(255,244,210),(14,12,20,76))
    elif weapon_id == 5:
        d.polygon(s,(*c,80),[(24,0),(47,34),(35,117),(13,117),(1,34)])
        d.polygon(s,c,[(24,1),(37,31),(28,112),(20,112),(11,31)])
        d.line(s,(246,230,255),(24,9),(24,94),7)
    elif weapon_id == 6:
        d.polygon(s,(*c,85),[(24,0),(47,35),(24,119),(1,35)])
        d.polygon(s,c,[(24,3),(37,36),(24,111),(11,36)])
        d.polygon(s,(255,255,244),[(24,7),(29,35),(24,78),(19,35)])
        for y in (42,70):
            d.line(s,c,(7,y),(41,y),3)
    else:
        w = (20,28,22,0,26)[weapon_id]
        d.ellipse(s,(*c,70),(24-w//2-6,1,w+12,117))
        d.rect(s,c,(24-w//2,6,w,100),border_radius=w//2)
        d.rect(s,(230,255,255),(20,9,8,76),border_radius=4)
        if weapon_id == 4:
            d.line(s,c,(5,40),(43,40),4)
    return finish(s)


@lru_cache(maxsize=8)
def secondary_projectile(weapon_id):
    s = canvas()
    d = pygame.draw
    if weapon_id == 1:
        d.polygon(s,(255,177,65),[(12,80),(36,80),(24,119)])
        d.polygon(s,(255,244,170),[(19,82),(29,82),(24,105)])
        d.polygon(s,(112,132,145),[(24,2),(36,25),(36,82),(12,82),(12,25)])
        d.polygon(s,(231,239,242),[(24,2),(32,26),(16,26)])
        d.polygon(s,(183,196,203),[(12,56),(2,88),(12,83)])
        d.polygon(s,(183,196,203),[(36,56),(46,88),(36,83)])
        d.rect(s,(230,170,63),(12,34,24,9))
    elif weapon_id == 2:
        d.ellipse(s,(220,75,240,75),(0,20,48,80))
        d.ellipse(s,(220,75,240),(4,29,40,62))
        d.ellipse(s,(255,212,250),(13,40,22,36))
        d.ellipse(s,(255,255,255),(19,48,10,15))
    else:
        return primary_projectile(0)
    return finish(s)


@lru_cache(maxsize=1)
def enemy_projectile():
    s = canvas()
    d = pygame.draw
    d.ellipse(s,(255,58,35,75),(1,1,46,118))
    d.polygon(s,(255,77,42),[(24,5),(43,78),(24,116),(5,78)])
    d.polygon(s,(255,218,135),[(24,25),(34,78),(24,105),(14,78)])
    return finish(s,28)
