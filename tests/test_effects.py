import unittest
import pygame
from rendering.effects import explosion_frames, impact_surface, pickup_surface, core_surface

class EffectsTests(unittest.TestCase):
    def test_explosion(self):
        frames = explosion_frames(64)
        self.assertEqual(len(frames),3)
        self.assertTrue(all(s.get_size()==(64,64) for s in frames))
        self.assertEqual(len({pygame.image.tostring(s,"RGBA") for s in frames}),3)

    def test_collectibles(self):
        items = [pickup_surface(k) for k in ("credits","health","nav_chip")]
        self.assertTrue(all(s.get_size()==(34,34) for s in items))
        self.assertEqual(len({pygame.image.tostring(s,"RGBA") for s in items}),3)
        self.assertEqual(core_surface(0).get_size(),(48,48))
        self.assertNotEqual(pygame.image.tostring(core_surface(0),"RGBA"),pygame.image.tostring(core_surface(1),"RGBA"))
        self.assertEqual(impact_surface(0).get_size(),(30,30))
