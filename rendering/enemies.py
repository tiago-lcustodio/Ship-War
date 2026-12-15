"""Original top-down enemy silhouettes, facing down the playfield."""
from functools import lru_cache
import pygame

# Coordinates in a 160 x 160 design space. Each silhouette is distinct.
DESIGNS = {
    "basic": ([(80,150),(58,108),(12,86),(24,37),(58,54),(80,12),(102,54),(136,37),(148,86),(102,108)], (110,133,145), (241,169,73)),
    "fast": ([(80,155),(65,94),(8,22),(57,46),(80,10),(103,46),(152,22),(95,94)], (104,157,180), (94,228,248)),
    "diver": ([(80,157),(42,101),(21,23),(61,43),(80,7),(99,43),(139,23),(118,101)], (155,105,85), (255,104,64)),
    "armored": ([(52,10),(108,10),(148,42),(148,116),(113,145),(47,145),(12,116),(12,42)], (137,146,126), (240,190,82)),
    "ace": ([(80,151),(53,118),(6,105),(37,54),(20,12),(66,39),(80,9),(94,39),(140,12),(123,54),(154,105),(107,118)], (146,117,173), (223,151,255)),
    "formation": ([(80,145),(12,95),(12,49),(42,23),(80,49),(118,23),(148,49),(148,95)], (105,151,135), (115,245,174)),
    "heavy": ([(40,9),(120,9),(150,35),(156,117),(130,146),(30,146),(4,117),(10,35)], (151,129,105), (255,151,65)),
    "elite": ([(80,156),(57,128),(7,146),(25,83),(8,21),(57,39),(80,5),(103,39),(152,21),(135,83),(153,146),(103,128)], (103,111,145), (244,92,147)),
}

@lru_cache(maxsize=64)
def enemy_surface(enemy_id, width, height):
    outline, alloy, light = DESIGNS[enemy_id]
    s = pygame.Surface((160,160), pygame.SRCALPHA)
    d = pygame.draw
    d.polygon(s, (25,34,44), outline)
    inner = [(round(80+(x-80)*.91),round(80+(y-80)*.91)) for x,y in outline]
    d.polygon(s, alloy, inner)
    d.lines(s, tuple(min(255,c+55) for c in alloy), True, inner, 2)
    for side in (-1,1):
        x = 80+side*19
        d.rect(s,(36,49,59),(x-6,30,12,35),border_radius=4)
        d.rect(s,light,(x-3,32,6,12),border_radius=2)
    d.ellipse(s,(38,51,65),(62,49,36,62))
    d.ellipse(s,(19,31,43),(67,58,26,44))
    d.ellipse(s,light,(72,65,8,15))
    if enemy_id == "basic":
        for x in (38,122):
            d.line(s,(48,65,76),(x,59),(x,86),5)
    elif enemy_id == "fast":
        d.line(s,light,(80,109),(80,139),5)
    elif enemy_id == "diver":
        d.polygon(s,light,[(80,144),(68,112),(92,112)])
    elif enemy_id in ("armored","heavy"):
        for x in (30,112):
            d.rect(s,(52,62,69),(x,49,18,65),border_radius=3)
            for y in (58,72,86):
                d.line(s,alloy,(x+3,y),(x+15,y),3)
            d.rect(s,light,(x+5,104,8,15))
        if enemy_id == "heavy":
            d.rect(s,(44,53,62),(72,111,16,32),border_radius=3)
            d.rect(s,light,(76,131,8,9))
    elif enemy_id == "ace":
        for x in (40,120):
            d.circle(s,light,(x,94),6)
    elif enemy_id == "formation":
        for x in (40,120):
            d.line(s,light,(x-8,67),(x,78),4)
            d.line(s,light,(x,78),(x+8,67),4)
    elif enemy_id == "elite":
        for x in (44,116):
            d.line(s,light,(x,83),(x,119),5)
        d.polygon(s,light,[(80,143),(73,125),(87,125)])
    return pygame.transform.smoothscale(s,(width,height))
