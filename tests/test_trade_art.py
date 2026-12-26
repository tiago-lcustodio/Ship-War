import unittest
from types import SimpleNamespace
import pygame
from game_data import (MARKET_ITEMS, TRADING_POSTS, MERCHANT_SPECIES, MERCHANT_MOODS,
                       PRIMARY_WEAPONS, SECONDARY_WEAPONS, DEFENSE_MODULES, SHIPS)
from rendering.trade_art import merchant_portrait, equipment_icon
from password_system import GameProgress
from scenes.market_scene import MarketScene
from scenes.loadout_scene import LoadoutScene

class TradeArtTests(unittest.TestCase):
    def test_merchant_variants(self):
        imgs=[merchant_portrait(s,m,"TEST") for s in MERCHANT_SPECIES for m in MERCHANT_MOODS]
        self.assertEqual(len(set(pygame.image.tostring(s,"RGB") for s in imgs)),9)
        self.assertTrue(all(s.get_size()==(110,140) for s in imgs))
        self.assertIs(merchant_portrait("gray","happy","TEST"),imgs[0])

    def test_equipment_icons(self):
        for item in MARKET_ITEMS.values():
            self.assertEqual(equipment_icon(item["type"],item.get("equipment_id",0)).get_size(),(34,34))
        for kind, catalog in (("primary",PRIMARY_WEAPONS),("secondary",SECONDARY_WEAPONS),
                              ("defense",DEFENSE_MODULES),("ship",SHIPS)):
            images=[equipment_icon(kind,i) for i in catalog]
            self.assertEqual(len(set(pygame.image.tostring(s,"RGBA") for s in images)),len(catalog))

    def test_all_market_and_loadout_screens(self):
        pygame.font.init()
        screen=pygame.Surface((720,680))
        progress=GameProgress(money=10000)
        game=SimpleNamespace(progress=progress)
        for post in TRADING_POSTS:
            scene=MarketScene(game,post)
            scene.draw(screen)
            self.assertEqual(len(scene.item_rects),len(TRADING_POSTS[post]["stock"]))
            self.assertTrue(all(screen.get_rect().contains(r) for r in scene.item_rects))
        for catalog,own in ((PRIMARY_WEAPONS,progress.own_primary),(SECONDARY_WEAPONS,progress.own_secondary),
                            (DEFENSE_MODULES,progress.own_defense),(SHIPS,progress.own_ship)):
            for key in catalog:
                own(key)
        scene=LoadoutScene(game)
        for i in range(4):
            scene.category_index=i
            scene.draw(screen)
            self.assertEqual(len(scene.item_rects),len(scene.get_items()))
