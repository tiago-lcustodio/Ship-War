import pygame


def transparent_surface(size):
    """Create an alpha surface for procedural artwork without display conversion."""
    return pygame.Surface(size, pygame.SRCALPHA)
