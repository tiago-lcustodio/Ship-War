import unittest
from game_data import LEVELS, MAINLINE_LEVELS, SECRET_LEVELS, ENEMY_TYPES, MAP_CONNECTIONS, SHIPS
from password_system import GameProgress, generate_password, decode_password

class BaselineTests(unittest.TestCase):
    def test_campaign(self):
        self.assertEqual(set(LEVELS), set(MAINLINE_LEVELS + SECRET_LEVELS))
        self.assertEqual([n for n in MAINLINE_LEVELS if LEVELS[n]["nav_core_piece"]], [3, 6, 10])
        for level in LEVELS.values():
            self.assertTrue(set(level["enemy_types"]) <= set(ENEMY_TYPES))
        for a, b in MAP_CONNECTIONS:
            self.assertIn(a, LEVELS)
            self.assertIn(b, LEVELS)

    def test_progress(self):
        p = GameProgress()
        p.mark_completed(1)
        p.discover(2)
        self.assertTrue(p.is_completed(1))
        self.assertTrue(p.is_discovered(2))
        self.assertIn(p.ship_id, SHIPS)
        self.assertEqual(p.clone(), p)
        self.assertEqual(decode_password(generate_password(p)), p)

    def test_rendering_surface(self):
        from rendering.surfaces import transparent_surface
        s = transparent_surface((32, 32))
        self.assertEqual(s.get_size(), (32, 32))
        self.assertEqual(s.get_at((0, 0)).a, 0)
