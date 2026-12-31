import os
import unittest
from unittest.mock import patch
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import pygame
from rendering.opening import Opening, LOGO_PATH, TITLE_AT, DURATION, play_opening


class OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.screen=pygame.display.set_mode((720,680))

    def test_original_logo_and_cards(self):
        original=pygame.image.load(str(LOGO_PATH))
        self.assertEqual(original.get_size(),(2172,724))
        opening=Opening(self.screen.get_size())
        self.assertAlmostEqual(opening.logo.get_width()/opening.logo.get_height(),3,places=1)
        opening.draw(self.screen,1.0)
        first=pygame.image.tostring(self.screen,'RGB')
        opening.draw(self.screen,TITLE_AT+.1)
        second=pygame.image.tostring(self.screen,'RGB')
        self.assertNotEqual(first,second)
        self.assertGreater(DURATION,TITLE_AT)

    def test_skip_consumed_and_close(self):
        for event,expected in [(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RETURN),True), (pygame.event.Event(pygame.QUIT),False)]:
            with patch('pygame.event.get',return_value=[event]):
                self.assertEqual(play_opening(self.screen),expected)
