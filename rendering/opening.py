"""TLC Software studio ident. Uses the exact logo from the official website."""
import pygame
from settings import ASSETS_DIR, FPS
from rendering.interface_art import space_backdrop

LOGO_PATH = ASSETS_DIR / 'branding' / 'tlc-software-logo-v2.png'
TITLE_AT = 2.65
DURATION = 4.35
SKIP_KEYS = (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)


class Opening:
    def __init__(self, size):
        width, height = size
        self.size = size
        # The studio's original transparent PNG is never cropped or recolored.
        original = pygame.image.load(str(LOGO_PATH)).convert_alpha()
        scale = min(width * .88 / original.get_width(), height * .32 / original.get_height())
        self.logo = pygame.transform.smoothscale(original, (round(original.get_width()*scale), round(original.get_height()*scale)))
        self.backdrop = space_backdrop(width, height, 116).copy()
        shade = pygame.Surface(size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 145))
        self.backdrop.blit(shade, (0, 0))
        self.present = pygame.font.SysFont('couriernew', max(18, round(width*.036)), bold=True).render('presents...', True, (109, 224, 222))
        self.title = pygame.font.SysFont('couriernew', max(38, round(width*.115)), bold=True).render('SHIP WAR', True, (250, 225, 160))
        self.title_shadow = pygame.font.SysFont('couriernew', max(38, round(width*.115)), bold=True).render('SHIP WAR', True, (163, 65, 63))
        self.veil=pygame.Surface(size)
        self.veil.fill((0, 0, 0))

    def draw(self, screen, elapsed):
        width, height = self.size
        screen.blit(self.backdrop, (0, 0))
        if elapsed < TITLE_AT:
            screen.blit(self.logo, self.logo.get_rect(center=(width//2, round(height*.43))))
            screen.blit(self.present, self.present.get_rect(center=(width//2, round(height*.64))))
            # Only the logo card fades in. The title and menu use deliberate cuts.
            alpha=round(255*(1-max(0, min(1,elapsed/.45))))
            if alpha:
                self.veil.set_alpha(alpha)
                screen.blit(self.veil, (0,0))
        else:
            rect=self.title.get_rect(center=(width//2,height//2))
            screen.blit(self.title_shadow, rect.move(4,4))
            screen.blit(self.title, rect)


def play_opening(screen):
    """Play once per launch; consume skip input instead of leaking it to menu."""
    opening=Opening(screen.get_size())
    clock=pygame.time.Clock()
    elapsed=0.0
    while elapsed < DURATION:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if (event.type == pygame.KEYDOWN and event.key in SKIP_KEYS) or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
                return True
        opening.draw(screen, elapsed)
        pygame.display.flip()
        elapsed += clock.tick(FPS)/1000.0
    return True
