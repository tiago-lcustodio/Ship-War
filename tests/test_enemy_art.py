import unittest
import pygame
from game_data import ENEMY_TYPES
from rendering.enemies import enemy_surface

class EnemyArtTests(unittest.TestCase):
    def test_all_enemies(self):
        images = []
        for key, cfg in ENEMY_TYPES.items():
            size = (cfg["width"], cfg["height"])
            s = enemy_surface(key, *size)
            self.assertEqual(s.get_size(), size)
            self.assertGreater(s.get_at(s.get_rect().center).a, 0)
            self.assertIs(s, enemy_surface(key, *size))
            images.append(pygame.image.tostring(enemy_surface(key,64,64),"RGBA"))
        self.assertEqual(len(set(images)), len(ENEMY_TYPES))
