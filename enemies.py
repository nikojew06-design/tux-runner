import pygame
import math
from settings import *


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type, frames):
        super().__init__()
        self.enemy_type = enemy_type
        self.frames = frames
        self.frame_index = 0
        self.frame_timer = 0
        self.image = frames[0] if frames else pygame.Surface((32, 32), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))

        self.start_x = x
        self.start_y = y
        self.vel_x = ENEMY_SPEED if enemy_type == "walk" else 0
        self.vel_y = 0
        self.direction = 1
        self.alive = True
        self.death_timer = 0
        self.squish_timer = 0

        if enemy_type == "fly":
            self.fly_amplitude = ENEMY_AMPLITUDE
            self.fly_speed = 0.03
            self.fly_timer = 0
            self.vel_x = ENEMY_FLY_SPEED

    def update(self, camera_x):
        if not self.alive:
            self.death_timer += 1
            if self.enemy_type == "walk":
                self.squish_timer += 1
            if self.death_timer > 30:
                self.kill()
            return

        self.frame_timer += 1
        if self.frame_timer >= 12:
            self.frame_timer = 0
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.image = self.frames[self.frame_index]

        if self.enemy_type == "walk":
            self.rect.x += self.vel_x * self.direction
            if self.rect.x > self.start_x + 120 or self.rect.x < self.start_x - 120:
                self.direction *= -1
        elif self.enemy_type == "fly":
            self.fly_timer += self.fly_speed
            self.rect.x += self.vel_x * self.direction
            self.rect.y = self.start_y + int(self.fly_amplitude * math.sin(self.fly_timer))
            if self.rect.x > self.start_x + 150 or self.rect.x < self.start_x - 150:
                self.direction *= -1
        elif self.enemy_type == "spike_ball":
            self.rect.x += self.vel_x * self.direction * 0.5
            if self.rect.x > self.start_x + 80 or self.rect.x < self.start_x - 80:
                self.direction *= -1

    def stomp(self):
        if self.enemy_type in ("walk", "spike_ball"):
            self.alive = False
            self.death_timer = 0
            return True
        return False

    def draw(self, surface, camera_x, camera_y):
        dx = self.rect.x - camera_x
        dy = self.rect.y - camera_y
        if dx < -64 or dx > SCREEN_WIDTH + 64:
            return
        if not self.alive:
            if self.enemy_type == "walk" and self.squish_timer < 20:
                squished = pygame.transform.scale(self.frames[0], (32, 16))
                surface.blit(squished, (dx, self.rect.bottom - 16 - camera_y))
            return
        surface.blit(self.image, (dx, dy))
