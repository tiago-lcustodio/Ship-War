"""Cached original portraits for the pilot HUD."""
from functools import lru_cache
import pygame


def portrait_state(hp, max_hp, invulnerable_timer=0):
    ratio = hp / max(1, max_hp)
    if ratio <= 0.34:
        return "critical"
    if ratio <= 0.60:
        return "wounded"
    if hp < max_hp and invulnerable_timer > 0.3:
        return "hit"
    if hp < max_hp:
        return "focused"
    return "normal"


@lru_cache(maxsize=32)
def nihl_portrait(state="normal", size=72):
    if state not in ("normal", "focused", "hit", "wounded", "critical"):
        raise ValueError("Unknown portrait state")
    s = pygame.Surface((216, 216), pygame.SRCALPHA)
    d = pygame.draw
    s.fill((15, 26, 35))
    d.rect(s, (65, 94, 105), (1, 1, 214, 214), 3)
    for y in range(12, 216, 12):
        d.line(s, (22, 37, 46), (5, y), (210, y))
    # Flight suit, collar and neck.
    d.polygon(s, (50, 70, 83), [(12,214),(22,183),(65,163),(151,163),(194,183),(204,214)])
    d.polygon(s, (95, 119, 128), [(25,185),(66,167),(89,192),(108,214),(12,214)])
    d.polygon(s, (71, 94, 107), [(191,185),(150,167),(127,192),(108,214),(204,214)])
    d.rect(s, (101, 128, 113), (87,145,42,38), border_radius=10)
    d.polygon(s, (28, 43, 53), [(65,166),(108,191),(151,166),(142,188),(108,207),(74,188)])
    d.line(s, (190, 159, 83), (32,192),(54,184),4)
    # Large cranium and tapered jaw, layered shading.
    outline = [(108,10),(70,13),(43,28),(30,52),(29,79),(38,110),
               (57,139),(80,161),(108,174),(136,161),(159,139),
               (178,110),(187,79),(186,52),(173,28),(146,13)]
    d.polygon(s, (61, 83, 76), outline)
    d.polygon(s, (151, 174, 157), [(108,14),(72,17),(46,32),(34,55),
        (35,80),(44,108),(62,137),(83,157),(108,169),(133,157),
        (154,137),(172,108),(181,80),(182,55),(170,32),(144,17)])
    d.ellipse(s, (177, 195, 176), (52,22,111,67))
    d.polygon(s, (117, 145, 131), [(148,39),(178,59),(177,91),(157,131),(133,156),(108,169),(129,139)])
    tense = state != "normal"
    for side in (-1, 1):
        def pts(coords):
            return [(108+side*x,y) for x,y in coords]
        eye = [(12,91),(27,70 if not tense else 78),(49,65 if not tense else 73),
               (67,73),(58,96),(40,111),(23,108)]
        d.polygon(s, (86, 111, 100), pts([(9,88),(25,65),(52,59),(73,70),(64,101),(40,118),(20,113)]))
        d.polygon(s, (12, 22, 28), pts(eye))
        d.lines(s, (89, 124, 130), False, pts([(30,78),(45,75),(55,79)]), 3)
    d.line(s, (92, 120, 106), (108,104),(103,124),3)
    d.ellipse(s, (55, 79, 72), (98,125,7,4))
    d.ellipse(s, (55, 79, 72), (111,125,7,4))
    if state == "normal":
        mouth = [(94,143),(108,146),(122,143)]
    elif state == "hit":
        mouth = [(94,148),(108,138),(122,148),(108,153),(94,148)]
    else:
        mouth = [(94,148),(108,143),(122,148)]
    d.lines(s, (54, 77, 70), False, mouth, 3)
    if state in ("wounded", "critical"):
        d.lines(s, (137, 68, 62), False, [(154,28),(143,42),(151,51)], 4)
        d.lines(s, (115, 63, 61), False, [(44,113),(56,124),(52,133)], 3)
    if state == "critical":
        d.ellipse(s, (111, 111, 126), (48,126,25,13))
        d.lines(s, (143, 66, 59), False, [(165,99),(159,119),(146,137)], 5)
        d.rect(s, (162, 70, 55), (1,1,214,214), 4)
    return pygame.transform.smoothscale(s, (size,size))
