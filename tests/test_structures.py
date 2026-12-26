import unittest
import pygame
from game_data import TRADING_POSTS
from rendering.structures import BOSS_STYLES, POST_ART, boss_surface, obstacle_surface, station_surface

class StructuresTests(unittest.TestCase):
    def test_boss_art(self):
        images=[boss_surface(key,180,120) for key in BOSS_STYLES]
        self.assertEqual(len(set(pygame.image.tostring(s,"RGBA") for s in images)),8)
        self.assertTrue(all(s.get_size()==(180,120) and s.get_bounding_rect().width>0 for s in images))
        self.assertIs(boss_surface("future_boss",180,120),boss_surface("future_boss",180,120))

    def test_props(self):
        images=[obstacle_surface(key,40) for key in ("rock","debris","mine","barrier")]
        self.assertEqual(len(set(pygame.image.tostring(s,"RGBA") for s in images)),4)

    def test_stations(self):
        self.assertEqual(set(POST_ART),set(TRADING_POSTS))
        images=[station_surface(key,132,100) for key in TRADING_POSTS]
        self.assertEqual(len(set(pygame.image.tostring(s,"RGBA") for s in images)),8)
        self.assertTrue(all(s.get_bounding_rect().width>0 for s in images))
