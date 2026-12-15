import unittest
from rendering.ships import classic_saucer

class ShipArtTests(unittest.TestCase):
    def test_surface(self):
        s = classic_saucer(82)
        self.assertEqual(s.get_width(), 82)
        self.assertEqual(s.get_at((0, 0)).a, 0)
        self.assertGreater(s.get_at(s.get_rect().center).a, 0)
        self.assertIs(s, classic_saucer(82))
