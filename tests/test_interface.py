import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER","dummy")
os.environ.setdefault("SDL_AUDIODRIVER","dummy")

import pygame
from game import Game
from game_data import LEVELS, MAP_LOCATIONS, MAP_CONNECTIONS, TRADING_POSTS
from rendering.interface_art import map_node
from scenes.map_scene import MapScene
from scenes.market_scene import MarketScene
from password_system import GameProgress, generate_password


class InterfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.screen=pygame.display.set_mode((720,680))

    def test_map_art(self):
        imgs=[map_node(i) for i in MAP_LOCATIONS]
        self.assertEqual(len(set(pygame.image.tostring(s,"RGBA") for s in imgs)),14)
        self.assertTrue(all(s.get_size()==(40,40) for s in imgs))

    def test_map_clicks_and_visibility(self):
        game=Game(self.screen)
        game.progress=GameProgress()
        game.show_map()
        scene=game.current_scene
        scene.draw(self.screen)
        self.assertEqual(set(scene.node_rects),{1})
        for level in LEVELS:
            game.progress.discover(level)
        game.progress.next_level=4
        game.show_map()
        scene=game.current_scene
        scene.draw(self.screen)
        self.assertEqual(set(scene.node_rects),set(MAP_LOCATIONS))
        self.assertEqual(set(scene.market_rects),{p["location"] for p in TRADING_POSTS.values()})
        for rect in list(scene.node_rects.values())+list(scene.market_rects.values()):
            self.assertTrue(self.screen.get_rect().contains(rect))
        self.assertEqual(set(scene.get_neighbors(4)),{3,5,11})
        badge=scene.market_rects[4]
        scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=badge.center))
        self.assertIsInstance(game.current_scene,MarketScene)
        game.show_map()
        scene=game.current_scene
        scene.draw(self.screen)
        scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,button=1,pos=scene.node_rects[5].center))
        scene.update(10)
        self.assertEqual(scene.current_location,5)
        self.assertEqual(game.progress.next_level,5)
        self.assertTrue(all(a in LEVELS and b in LEVELS for a,b in MAP_CONNECTIONS))

    def test_campaign_without_image_loading(self):
        # Real scene initialization and rendering, including the original game flow.
        with patch("pygame.image.load",side_effect=AssertionError("Unexpected image-file dependency")):
            game=Game(self.screen)
            game.draw()
            game.new_game()
            game.draw()
            for level in LEVELS:
                game.show_briefing(level)
                game.draw()
                game.launch_level(level)
                scene=game.current_scene
                scene.draw(self.screen)
                scene.update(2.1)
                scene.update(1/60)
                buffer=scene.world_surface
                scene.draw(self.screen)
                self.assertIs(scene.world_surface,buffer)
                self.assertEqual(scene.background.get_width(),720)
            game.show_map()
            game.draw()
            for post in TRADING_POSTS:
                game.show_market(post)
                game.draw()
            game.show_loadout()
            game.draw()
            game.show_password_screen()
            game.current_scene.password=generate_password(game.progress)
            game.draw()
            game.current_scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RETURN,unicode=""))
            self.assertIsInstance(game.current_scene,MapScene)
            for ending in ("leave","stay"):
                game.show_ending(ending)
                game.draw()
