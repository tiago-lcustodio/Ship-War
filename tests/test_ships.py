import unittest
from rendering.ships import classic_saucer

class ShipArtTests(unittest.TestCase):
    def test_surface(self):
        s = classic_saucer(82)
        self.assertEqual(s.get_width(), 82)
        self.assertEqual(s.get_at((0, 0)).a, 0)
        self.assertGreater(s.get_at(s.get_rect().center).a, 0)
        self.assertIs(s, classic_saucer(82))

    def test_all_ships(self):
        from rendering.ships import ship_surface
        import pygame
        surfaces = [ship_surface(i, 82) for i in range(3)]
        for i, surface in enumerate(surfaces):
            self.assertEqual(surface.get_size(), (82, 68))
            self.assertGreater(surface.get_at(surface.get_rect().center).a, 0)
            self.assertIs(surface, ship_surface(i, 82))
        self.assertEqual(len({pygame.image.tostring(s, 'RGBA') for s in surfaces}), 3)
