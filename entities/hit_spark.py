import random
import pygame
from rendering.effects import impact_surface

from settings import (
    HIT_SPARK_LIFETIME
)


class HitSpark(
    pygame.sprite.Sprite
):

    def __init__(
        self,
        center
    ):

        super().__init__()


        self.lifetime = (
            HIT_SPARK_LIFETIME
        )

        self.age = 0


        self.size = 30


        self.original_image = impact_surface(random.randrange(8))


        self.image = (
            self.original_image.copy()
        )


        self.rect = (
            self.image.get_rect(
                center=center
            )
        )


    def update(
        self,
        dt
    ):

        self.age += dt


        if (
            self.age
            >= self.lifetime
        ):

            self.kill()

            return


        remaining = (
            1
            - self.age
            / self.lifetime
        )


        alpha = int(
            255
            * remaining
        )


        self.image = (
            self.original_image.copy()
        )


        self.image.set_alpha(
            alpha
        )