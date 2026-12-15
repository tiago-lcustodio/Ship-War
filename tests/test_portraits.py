import unittest
from rendering.portraits import nihl_portrait, portrait_state
import pygame

class PortraitTests(unittest.TestCase):
    def test_states(self):
        self.assertEqual(portrait_state(3,3), "normal")
        self.assertEqual(portrait_state(2,3), "focused")
        self.assertEqual(portrait_state(2,3,.8), "hit")
        self.assertEqual(portrait_state(3,5), "wounded")
        self.assertEqual(portrait_state(1,3), "critical")

    def test_art(self):
        states = ("normal","focused","hit","wounded","critical")
        surfaces = [nihl_portrait(state) for state in states]
        self.assertTrue(all(s.get_size() == (72,72) for s in surfaces))
        self.assertEqual(len({pygame.image.tostring(s,"RGBA") for s in surfaces}),5)
        self.assertIs(surfaces[0], nihl_portrait("normal"))
