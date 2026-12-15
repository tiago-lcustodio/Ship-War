import unittest
import pygame
from rendering.projectiles import primary_projectile, secondary_projectile, enemy_projectile

class ProjectileArtTests(unittest.TestCase):
    def test_sizes_and_distinction(self):
        images = [primary_projectile(i) for i in range(7)]
        images += [secondary_projectile(i) for i in (1,2)]
        self.assertTrue(all(s.get_size() == (12,30) for s in images))
        self.assertEqual(len({pygame.image.tostring(s,"RGBA") for s in images}),9)
        self.assertEqual(enemy_projectile().get_size(),(12,28))
        self.assertIs(primary_projectile(0),primary_projectile(0))
