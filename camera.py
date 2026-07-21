import pygame
from settings import *


class Camera:
    def __init__(self, level_width, level_height):
        self.x = 0
        self.y = 0
        self.level_width = level_width
        self.level_height = level_height
        self.target_x = 0
        self.target_y = 0

    def update(self, target_rect):
        self.target_x = target_rect.centerx - SCREEN_WIDTH // 3
        self.target_y = target_rect.centery - SCREEN_HEIGHT // 2

        self.x += (self.target_x - self.x) * 0.08
        self.y += (self.target_y - self.y) * 0.1

        self.x = max(0, min(self.x, self.level_width - SCREEN_WIDTH))
        self.y = max(0, min(self.y, self.level_height - SCREEN_HEIGHT))

    def apply(self, rect):
        return pygame.Rect(rect.x - int(self.x), rect.y - int(self.y), rect.width, rect.height)

    def draw_background(self, surface):
        surface.fill(BG_SKY)

        for i in range(5):
            mx = int(self.x * 0.2) + i * 300
            my = SCREEN_HEIGHT - 200
            points = [(mx, my), (mx + 80, my - 120), (mx + 160, my)]
            shifted_points = [(px, py + 50) for px, py in points]
            pygame.draw.polygon(surface, BG_MOUNTAIN_FAR, shifted_points)

        for i in range(6):
            mx = int(self.x * 0.4) + i * 250
            my = SCREEN_HEIGHT - 150
            points = [(mx, my), (mx + 60, my - 80), (mx + 120, my)]
            shifted_points = [(px, py + 80) for px, py in points]
            pygame.draw.polygon(surface, BG_MOUNTAIN_NEAR, shifted_points)

        for i in range(8):
            cx = int(self.x * 0.5) + i * 200
            cy = 80 + (i % 3) * 30
            pygame.draw.ellipse(surface, (220, 230, 240), (cx, cy, 100 + (i % 2) * 40, 30))
