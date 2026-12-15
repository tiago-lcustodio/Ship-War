import unittest
import pygame
from rendering.backgrounds import planetary_background

class BackgroundTests(unittest.TestCase):
    def test_initial_planets(self):
        images=[planetary_background(i,720,680) for i in (1,2,3)]
        self.assertTrue(all(s.get_size()==(720,680) for s in images))
        self.assertEqual(len({pygame.image.tostring(s,"RGB") for s in images}),3)
        self.assertIs(images[0],planetary_background(1,720,680))
