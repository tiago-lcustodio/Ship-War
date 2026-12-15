"""Original procedural spacecraft artwork. No external image dependencies."""
import pygame
from functools import lru_cache


@lru_cache(maxsize=16)
def classic_saucer(width):
    """Render a top-down metallic saucer with an opaque instrument dome."""
    if width < 8:
        raise ValueError("width must be at least 8")
    s = pygame.Surface((240, 200), pygame.SRCALPHA)
    d = pygame.draw
    # Dark lower hull, beveled outer rim and layered alloy plating.
    d.ellipse(s, (22, 34, 46), (5, 22, 230, 174))
    d.ellipse(s, (86, 105, 119), (5, 12, 230, 174))
    d.ellipse(s, (180, 195, 203), (9, 8, 222, 164))
    d.ellipse(s, (52, 70, 84), (15, 15, 210, 150), 3)
    for i in range(18):
        shade = 115 + i * 3
        d.ellipse(s, (shade, shade + 12, shade + 20),
                  (20+i, 20+i, 200-2*i, 140-2*i))
    # Segmented plating and recessed propulsion ports.
    for x in (48, 192):
        d.polygon(s, (53, 71, 83), [(x-13, 62), (x+13, 62),
                                   (x+17, 126), (x-17, 126)])
        d.line(s, (191, 207, 213), (x-10, 66), (x-10, 119), 2)
        d.rect(s, (24, 46, 61), (x-10, 111, 20, 17), border_radius=4)
        d.rect(s, (75, 192, 221), (x-7, 117, 14, 6), border_radius=2)
    # Solid blue-black sensor dome, not a transparent cockpit.
    d.ellipse(s, (49, 66, 80), (77, 34, 86, 108))
    d.ellipse(s, (201, 213, 218), (81, 35, 78, 99), 3)
    d.ellipse(s, (28, 51, 67), (89, 43, 62, 82))
    d.ellipse(s, (48, 87, 105), (94, 47, 52, 66))
    d.ellipse(s, (105, 155, 173), (101, 52, 22, 13))
    d.line(s, (20, 37, 48), (120, 48), (120, 118), 2)
    # Navigation lights and forward cannon.
    for x, y in ((31, 85), (209, 85), (65, 37), (175, 37),
                 (65, 146), (175, 146)):
        d.circle(s, (44, 53, 59), (x, y), 7)
        d.circle(s, (235, 189, 88), (x, y), 4)
    d.rect(s, (47, 63, 74), (111, 5, 18, 32), border_radius=4)
    d.rect(s, (123, 215, 232), (116, 5, 8, 12), border_radius=2)
    return pygame.transform.smoothscale(s, (width, round(width * 200 / 240)))


@lru_cache(maxsize=16)
def interceptor(width):
    """Swept-wing interceptor with twin engines and a narrow armored spine."""
    if width < 8:
        raise ValueError("width must be at least 8")
    s = pygame.Surface((240, 200), pygame.SRCALPHA)
    d = pygame.draw
    outline = [(120, 5), (143, 58), (225, 151), (231, 181),
               (150, 153), (142, 191), (98, 191), (90, 153),
               (9, 181), (15, 151), (97, 58)]
    d.polygon(s, (28, 40, 52), outline)
    for side in (-1, 1):
        def pts(coords):
            return [(120 + side*x, y) for x,y in coords]
        d.polygon(s, (112, 132, 145), pts([(16,62),(101,154),(105,171),(29,140)]))
        d.polygon(s, (185, 201, 211), pts([(19,68),(95,154),(32,127)]))
        d.lines(s, (49, 69, 85), False, pts([(30,95),(70,145),(91,156)]), 3)
        d.polygon(s, (65, 83, 99), pts([(12,105),(34,118),(31,180),(12,190)]))
        d.polygon(s, (24, 45, 62), pts([(14,158),(29,158),(28,184),(14,184)]))
        d.line(s, (80, 212, 245), (120+side*17,178), (120+side*26,178), 6)
        d.circle(s, (237, 167, 75), (120+side*86,155), 4)
    d.polygon(s, (183, 197, 205), [(120,9),(143,78),(137,153),(120,177),(103,153),(97,78)])
    d.polygon(s, (75, 97, 114), [(120,17),(135,82),(128,147),(120,157)])
    d.ellipse(s, (22, 45, 62), (108,54,24,55))
    d.ellipse(s, (76, 143, 172), (112,59,9,30))
    d.line(s, (110, 223, 241), (120,12), (120,32), 5)
    return pygame.transform.smoothscale(s, (width, round(width * 200 / 240)))


@lru_cache(maxsize=16)
def heavy_saucer(width):
    """Broad armored saucer with segmented hull and heavy gun housings."""
    if width < 8:
        raise ValueError("width must be at least 8")
    s = pygame.Surface((240, 200), pygame.SRCALPHA)
    d = pygame.draw
    hull = [(60,18),(180,18),(232,58),(238,132),(192,182),
            (48,182),(2,132),(8,58)]
    d.polygon(s, (29,38,47), hull)
    d.polygon(s, (112,125,134), [(62,22),(178,22),(226,61),(230,125),
                                 (188,173),(52,173),(10,125),(14,61)])
    d.ellipse(s, (62,77,89), (37,29,166,132))
    d.ellipse(s, (147,160,167), (43,34,154,122), 5)
    for x in (20, 178):
        d.rect(s, (53,65,76), (x,47,42,104), border_radius=8)
        d.rect(s, (167,178,183), (x+4,52,34,62), border_radius=5)
        for y in (62,78,94):
            d.line(s, (81,94,103), (x+7,y), (x+35,y), 3)
        d.rect(s, (25,39,49), (x+10,118,22,25), border_radius=4)
        d.rect(s, (235,155,65), (x+14,130,14,6), border_radius=2)
    for x in (78,146):
        d.rect(s, (44,56,65), (x,8,16,47), border_radius=3)
        d.rect(s, (184,198,205), (x+3,10,10,31), border_radius=2)
        d.rect(s, (246,174,83), (x+4,9,8,8))
    d.ellipse(s, (32,48,61), (80,55,80,81))
    d.ellipse(s, (186,197,201), (83,58,74,75), 4)
    d.ellipse(s, (62,92,107), (94,69,52,53))
    d.ellipse(s, (116,166,180), (102,76,20,12))
    for x in (78,120,162):
        d.rect(s, (28,43,54), (x-10,150,20,19), border_radius=4)
        d.rect(s, (75,185,216), (x-6,157,12,6), border_radius=2)
    return pygame.transform.smoothscale(s, (width, round(width * 200 / 240)))


def ship_surface(ship_id, width):
    """Return cached artwork for a known ship; unknown IDs fail explicitly."""
    return {0: classic_saucer, 1: interceptor, 2: heavy_saucer}[ship_id](width)
