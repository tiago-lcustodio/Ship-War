import pygame
from rendering.interface_art import menu_backdrop

from settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT
)


class MenuScene:

    def __init__(
        self,
        game
    ):

        self.game = game


        self.title_font = (
            pygame.font.SysFont(
                "couriernew",
                68,
                bold=True
            )
        )


        self.option_font = (
            pygame.font.SysFont(
                "couriernew",
                30,
                bold=True
            )
        )


        self.background = menu_backdrop(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.title_image = self.title_font.render("SHIP WAR", True, (250,225,160))


        self.options = [

            "NEW GAME",

            "PASSWORD",

            "AUDIO",

            "QUIT"
        ]


        self.selected = 0

        self.option_rects = []


    def activate_option(
        self,
        index
    ):

        option = (
            self.options[
                index
            ]
        )


        if option == "NEW GAME":

            self.game.new_game()


        elif option == "PASSWORD":

            self.game.show_password_screen()


        elif option == "AUDIO":
            self.game.show_audio()

        elif option == "QUIT":

            self.game.running = False


    def handle_event(
        self,
        event
    ):

        if (
            event.type
            == pygame.KEYDOWN
        ):

            if (
                event.key
                == pygame.K_DOWN
            ):

                self.selected = (
                    self.selected + 1
                ) % len(
                    self.options
                )


            elif (
                event.key
                == pygame.K_UP
            ):

                self.selected = (
                    self.selected - 1
                ) % len(
                    self.options
                )


            elif event.key in (
                pygame.K_RETURN,
                pygame.K_SPACE
            ):

                self.activate_option(
                    self.selected
                )


        elif (
            event.type
            == pygame.MOUSEMOTION
        ):

            for (
                index,
                rect
            ) in enumerate(
                self.option_rects
            ):

                if rect.collidepoint(
                    event.pos
                ):

                    self.selected = (
                        index
                    )


        elif (
            event.type
            == pygame.MOUSEBUTTONDOWN
            and event.button == 1
        ):

            for (
                index,
                rect
            ) in enumerate(
                self.option_rects
            ):

                if rect.collidepoint(
                    event.pos
                ):

                    self.activate_option(
                        index
                    )


    def update(
        self,
        dt
    ):

        pass


    def draw(self, screen):
        screen.blit(self.background, (0,0))
        screen.blit(self.title_image, self.title_image.get_rect(center=(SCREEN_WIDTH//2,78)))
        self.option_rects.clear()
        for index,option in enumerate(self.options):
            selected=index==self.selected
            rect=pygame.Rect(210,390+index*60,300,46)
            self.option_rects.append(rect)
            pygame.draw.rect(screen,(31,51,63) if selected else (15,27,37),rect,border_radius=5)
            pygame.draw.rect(screen,(231,190,93) if selected else (62,85,101),rect,2,border_radius=5)
            color=(255,224,143) if selected else (211,223,225)
            text=self.option_font.render(option,True,color)
            screen.blit(text,text.get_rect(center=rect.center))
            if selected:
                pygame.draw.polygon(screen,color,[(rect.left+15,rect.centery-6),
                                    (rect.left+23,rect.centery),(rect.left+15,rect.centery+6)])
