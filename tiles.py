import pygame
from settings import *


class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, tile_type, tile_images):
        super().__init__()
        self.tile_type = tile_type
        self.image = tile_images.get(tile_type, tile_images["empty"])
        self.rect = self.image.get_rect(topleft=(x, y))
        self.solid = tile_type not in ("empty", "spike", "flag_pole", "flag")
        self.is_spike = tile_type == "spike"
        self.is_question = tile_type == "question"
        self.bumped = False
        self.bump_timer = 0
        self.original_y = y

    def bump(self):
        if self.is_question and not self.bumped:
            self.bumped = True
            self.bump_timer = 10
            return True
        return False

    def update(self):
        if self.bumped:
            self.bump_timer -= 1
            if self.bump_timer > 5:
                self.rect.y -= 2
            else:
                self.rect.y += 2
            if self.bump_timer <= 0:
                self.bumped = False
                self.rect.y = self.original_y

    def draw(self, surface, camera_x, camera_y):
        surface.blit(self.image, (self.rect.x - camera_x, self.rect.y - camera_y))
