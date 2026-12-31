import sys
import pygame
from rendering.app_icon import app_icon

from settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    TITLE
)

from game import Game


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
        game.draw()
        pygame.display.flip()
        if getattr(sys, "frozen", False) and not game.sound.verify_packaged_audio():
            game.sound.close()
            pygame.quit()
            raise SystemExit(1)
        game.sound.close()
        pygame.quit()
        return

    while game.running:

        dt = (
            clock.tick(FPS)
            / 1000.0
        )
        # Synchronous one-bar source preview must not advance gameplay timers.
        dt = max(0.0, dt - game.sound.consume_blocked_time())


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