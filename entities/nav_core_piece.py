import math
import pygame

from rendering.effects import core_surface


class NavCorePiece(
    pygame.sprite.Sprite
):

    def __init__(
        self,
        center
    ):

        super().__init__()


        self.image = core_surface(0)


        self.base_position = (
            pygame.Vector2(
                center
            )
        )


        self.position = (
            self.base_position.copy()
        )


        self.time = 0


        self.rect = (
            self.image.get_rect(
                center=center
            )
        )


    def update(
        self,
        dt
    ):

        self.time += dt
        self.image = core_surface(int(self.time * 12) % 12)


        # Flutuação suave.
        self.position.y = (
            self.base_position.y
            + math.sin(
                self.time * 3
            ) * 10
        )


        self.rect.center = (
            round(
                self.position.x
            ),
            round(
                self.position.y
            )
        )