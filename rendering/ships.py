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
