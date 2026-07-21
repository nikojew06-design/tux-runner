import pygame
import math
from settings import *


class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y, frames):
        super().__init__()
        self.frames = frames
        self.frame_index = 0
        self.image = frames[0]
        self.rect = self.image.get_rect(center=(x + TILE_SIZE // 2, y + TILE_SIZE // 2))
        self.bob_timer = 0
        self.base_y = self.rect.y
        self.collected = False
        self.collect_timer = 0

    def update(self):
        if self.collected:
            self.collect_timer += 1
            self.rect.y -= 3
            if self.collect_timer > 20:
                self.kill()
            return
        self.bob_timer += COIN_BOB_SPEED
        self.rect.y = self.base_y + int(COIN_BOB_AMOUNT * math.sin(self.bob_timer))
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.image = self.frames[self.frame_index]

    def collect(self):
        if not self.collected:
            self.collected = True
            self.collect_timer = 0
            return True
        return False

    def draw(self, surface, camera_x, camera_y):
        dx = self.rect.x - camera_x
        dy = self.rect.y - camera_y
        if -20 < dx < SCREEN_WIDTH + 20:
            surface.blit(self.image, (dx, dy))


class Pickup(pygame.sprite.Sprite):
    def __init__(self, x, y, pickup_type, image):
        super().__init__()
        self.pickup_type = pickup_type
        self.image = image
        self.rect = self.image.get_rect(topleft=(x, y))
        self.bob_timer = 0
        self.base_y = y
        self.collected = False

    def update(self):
        if self.collected:
            self.kill()
            return
        self.bob_timer += 0.04
        self.rect.y = self.base_y + int(4 * math.sin(self.bob_timer))

    def collect(self):
        if not self.collected:
            self.collected = True
            return True
        return False

    def draw(self, surface, camera_x, camera_y):
        dx = self.rect.x - camera_x
        dy = self.rect.y - camera_y
        if -30 < dx < SCREEN_WIDTH + 30:
            surface.blit(self.image, (dx, dy))
