"""Nihl's canonical face as the window, taskbar, executable and installer icon."""
from functools import lru_cache
import pygame
from rendering.portraits import nihl_portrait


@lru_cache(maxsize=8)
def app_icon(size=64):
    if size<16: raise ValueError('Icon size must be at least 16')
    canvas=pygame.Surface((216,216),pygame.SRCALPHA)
    portrait=nihl_portrait('normal',216).subsurface((25,5,166,174))
    face=pygame.transform.smoothscale(portrait,(191,200))
    canvas.blit(face,(12,8))
    mask=pygame.Surface((216,216),pygame.SRCALPHA)
    pygame.draw.rect(mask,(255,255,255,255),(3,3,210,210),border_radius=32)
    canvas.blit(mask,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.rect(canvas,(96,142,151),(3,3,210,210),3,border_radius=32)
    return pygame.transform.smoothscale(canvas,(size,size))
