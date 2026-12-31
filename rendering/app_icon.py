"""The game's own procedural saucer used for window and installer icons."""
from functools import lru_cache
import pygame
from rendering.ships import ship_surface


@lru_cache(maxsize=8)
def app_icon(size=64):
    if size < 16:
        raise ValueError("Icon size must be at least 16")
    icon=pygame.Surface((size,size),pygame.SRCALPHA)
    art=ship_surface(0,max(12,round(size*.94)))
    icon.blit(art,art.get_rect(center=(size//2,size//2)))
    return icon
