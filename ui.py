import pygame
from settings import *


class HUD:
    def __init__(self):
        self.font = None
        self.small_font = None
        self.big_font = None
        self.heart_img = None
        self.initialized = False

    def init_fonts(self):
        if self.initialized:
            return
        self.font = pygame.font.SysFont("arial", 22, bold=True)
        self.small_font = pygame.font.SysFont("arial", 16)
        self.big_font = pygame.font.SysFont("arial", 36, bold=True)
        self.huge_font = pygame.font.SysFont("arial", 60, bold=True)
        from sprites import generate_heart_image
        self.heart_img = generate_heart_image()
        self.initialized = True

    def draw(self, surface, player, level_name, level_num):
        self.init_fonts()

        overlay = pygame.Surface((SCREEN_WIDTH, 50), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        surface.blit(overlay, (0, 0))

        lives_text = self.font.render(f"Lives: {player.lives}", True, COLOR_WHITE)
        surface.blit(lives_text, (20, 14))

        for i in range(player.health):
            surface.blit(self.heart_img, (160 + i * 28, 15))

        coins_text = self.font.render(f"Coins: {player.coins}", True, COLOR_COIN)
        surface.blit(coins_text, (300, 14))

        score_text = self.font.render(f"Score: {player.score}", True, COLOR_WHITE)
        surface.blit(score_text, (480, 14))

        level_text = self.small_font.render(f"Level {level_num + 1}: {level_name}", True, (180, 180, 200))
        surface.blit(level_text, (SCREEN_WIDTH - level_text.get_width() - 20, 18))

        help_text = self.small_font.render("WASD/Arrows: Move | Space/Up: Jump | Esc: Pause", True, (150, 150, 170))
        surface.blit(help_text, (SCREEN_WIDTH // 2 - help_text.get_width() // 2, SCREEN_HEIGHT - 30))

    def draw_level_transition(self, surface, level_num, level_name, timer):
        self.init_fonts()
        surface.fill((0, 0, 0))

        alpha = min(255, timer * 8)
        level_text = self.big_font.render(f"Level {level_num + 1}", True, COLOR_WHITE)
        level_text.set_alpha(alpha)
        surface.blit(level_text, (SCREEN_WIDTH // 2 - level_text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))

        name_text = self.font.render(level_name, True, (180, 180, 200))
        name_text.set_alpha(alpha)
        surface.blit(name_text, (SCREEN_WIDTH // 2 - name_text.get_width() // 2, SCREEN_HEIGHT // 2 + 10))

    def draw_level_complete(self, surface, score, timer):
        self.init_fonts()
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, min(180, timer * 6)))
        surface.blit(overlay, (0, 0))

        if timer > 20:
            complete = self.big_font.render("Level Complete!", True, COLOR_GREEN)
            surface.blit(complete, (SCREEN_WIDTH // 2 - complete.get_width() // 2, SCREEN_HEIGHT // 2 - 60))

            score_text = self.font.render(f"Score: {score}", True, COLOR_COIN)
            surface.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2 + 10))

            cont = self.small_font.render("Press any key to continue...", True, (150, 150, 170))
            surface.blit(cont, (SCREEN_WIDTH // 2 - cont.get_width() // 2, SCREEN_HEIGHT // 2 + 60))
