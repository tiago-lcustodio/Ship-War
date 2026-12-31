import sys
import multiprocessing

# Required for spawned audio workers in PyInstaller/Windows.
if __name__ == "__main__":
    multiprocessing.freeze_support()
import pygame
from rendering.app_icon import app_icon
from rendering.opening import Opening, TITLE_AT, play_opening

from settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    TITLE
)

from game import Game
from systems.music import TRACKS


def normalize_event(event):
    """
    Faz o Enter do teclado numérico funcionar
    exatamente como o Enter principal.

    Isso vale para TODAS as scenes sem precisar
    alterar cada uma individualmente.
    """

    if (
        event.type
        in (
            pygame.KEYDOWN,
            pygame.KEYUP
        )
        and
        event.key
        == pygame.K_KP_ENTER
    ):

        data = (
            event.dict.copy()
        )

        data["key"] = (
            pygame.K_RETURN
        )

        return pygame.event.Event(
            event.type,
            data
        )

    return event


def prepare_soundtrack(game,screen):
    """First source launch: responsive loading screen, no audio synthesis here."""
    future=game.sound.begin_warmup()
    if future is None: return
    clock=pygame.time.Clock(); font=pygame.font.SysFont('couriernew',23,bold=True)
    small=pygame.font.SysFont('couriernew',16)
    while game.running and not future.done():
        for event in pygame.event.get():
            if event.type==pygame.QUIT: game.running=False
        screen.fill((4,10,18))
        n=game.sound.preview_ready_count(); total=len(TRACKS)
        title=font.render('PREPARING SOUNDTRACK',True,(250,225,160))
        screen.blit(title,title.get_rect(center=(SCREEN_WIDTH//2,SCREEN_HEIGHT//2-65)))
        rect=pygame.Rect(110,SCREEN_HEIGHT//2-20,SCREEN_WIDTH-220,18)
        pygame.draw.rect(screen,(44,66,78),rect,border_radius=5)
        if n: pygame.draw.rect(screen,(242,200,102),(rect.x,rect.y,round(rect.w*n/total),rect.h),border_radius=5)
        detail=small.render(f'{n}/{total}  •  First launch only',True,(190,211,219))
        screen.blit(detail,detail.get_rect(center=(SCREEN_WIDTH//2,SCREEN_HEIGHT//2+28)))
        pygame.display.flip(); clock.tick(30)
    if future.done():
        try: future.result()
        except Exception: pass  # source fallback remains non-blocking


def main(smoke_test=False):

    if sys.platform == "win32":
        # Stable taskbar identity when launched from source or the bundled EXE.
        import ctypes
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TLCSoftware.ShipWar")
        except (OSError, AttributeError):
            pass

    pygame.mixer.pre_init(22050, -16, 1, 512)
    pygame.init()
    pygame.display.set_icon(app_icon(64))

    pygame.display.set_caption(
        TITLE
    )

    screen = (
        pygame.display.set_mode(
            (
                SCREEN_WIDTH,
                SCREEN_HEIGHT
            )
        )
    )

    clock = pygame.time.Clock()

    game = Game(
        screen
    )


    if smoke_test:
        opening=Opening(screen.get_size())
        opening.draw(screen,1.0)
        opening.draw(screen,TITLE_AT+.1)
        game.draw()
        pygame.display.flip()
        if getattr(sys, "frozen", False) and not game.sound.verify_packaged_audio():
            game.sound.close()
            pygame.quit()
            raise SystemExit(1)
        game.sound.close()
        pygame.quit()
        return

    prepare_soundtrack(game,screen)
    if game.running:
        game.running=play_opening(screen)
    clock.tick()  # exclude startup warmup and opening from simulation time

    while game.running:

        dt = (
            clock.tick(FPS)
            / 1000.0
        )


        for event in (
            pygame.event.get()
        ):

            if (
                event.type
                == pygame.QUIT
            ):

                game.running = False

                continue


            event = (
                normalize_event(
                    event
                )
            )


            game.handle_event(
                event
            )


        game.update(
            dt
        )


        game.draw()


        pygame.display.flip()


    game.sound.close()
    pygame.quit()


if __name__ == "__main__":

    main(smoke_test="--smoke-test" in sys.argv)