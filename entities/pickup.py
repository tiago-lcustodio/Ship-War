import math
import random
import pygame
from rendering.effects import pickup_surface

from settings import (
    SCREEN_WIDTH,
    PLAY_AREA_BOTTOM
)


class Pickup(
    pygame.sprite.Sprite
):

    def __init__(
        self,
        pickup_type,
        center,
        value=0
    ):

        super().__init__()


        self.pickup_type = (
            pickup_type
        )


        self.value = (
            value
        )


        self.position = (
            pygame.Vector2(
                center
            )
        )


        self.base_x = (
            self.position.x
        )


        self.time = (
            random.random()
            * 10
        )


        self.velocity_y = (
            random.uniform(
                12,
                28
            )
        )


        self.drift = (
            random.uniform(
                8,
                20
            )
        )


        self.image = (
            self.create_image()
        )


        self.rect = (
            self.image.get_rect(
                center=center
            )
        )


    def create_image(self):
        return pickup_surface(self.pickup_type)


    def update(
        self,
        dt
    ):

        self.time += dt


        self.position.y += (
            self.velocity_y
            * dt
        )


        self.position.x = (

            self.base_x

            + math.sin(
                self.time * 2
            )

            * self.drift
        )


        self.position.x = max(

            20,

            min(
                SCREEN_WIDTH - 20,
                self.position.x
            )
        )


        self.rect.center = (

            round(
                self.position.x
            ),

            round(
                self.position.y
            )
        )


        if (
            self.rect.top
            > PLAY_AREA_BOTTOM
        ):

            self.kill()