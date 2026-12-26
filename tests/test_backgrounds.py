import unittest
import pygame
from rendering.backgrounds import PROCEDURAL_LEVELS, planetary_background, wrapped_polygon
from game_data import LEVELS
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, SLOW_BACKGROUND_EXTRA_HEIGHT


class BackgroundTests(unittest.TestCase):
    def test_planetary_backgrounds(self):
        self.assertEqual(PROCEDURAL_LEVELS, frozenset(range(1, 11)))
        images = []
        for level in sorted(PROCEDURAL_LEVELS):
            height = SCREEN_HEIGHT
            if LEVELS[level]["background_mode"] == "slow_scroll":
                height += SLOW_BACKGROUND_EXTRA_HEIGHT
            image = planetary_background(level, SCREEN_WIDTH, height)
            self.assertEqual(image.get_size(), (SCREEN_WIDTH, height))
            self.assertIs(image, planetary_background(level, SCREEN_WIDTH, height))
            images.append(pygame.image.tostring(image, "RGB"))
        self.assertEqual(len(set(images)), 10)

    def test_reproducible_after_cache_clear(self):
        for level in range(4, 11):
            original = pygame.image.tostring(planetary_background(level, 320, 240), "RGB")
            planetary_background.cache_clear()
            regenerated = pygame.image.tostring(planetary_background(level, 320, 240), "RGB")
            self.assertEqual(original, regenerated)

    def test_wrapped_polygon_crosses_boundary(self):
        surface = pygame.Surface((20, 20))
        surface.fill((0, 0, 0))
        wrapped_polygon(surface, (255, 255, 255), [(5, -3), (15, -3), (10, 5)])
        self.assertEqual(surface.get_at((10, 0))[:3], (255, 255, 255))
        self.assertEqual(surface.get_at((10, 19))[:3], (255, 255, 255))

    def test_unconverted_level_rejected(self):
        with self.assertRaises(ValueError):
            planetary_background(11, 720, 680)
