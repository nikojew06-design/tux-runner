import pygame
import math
from settings import *


class Menu:
    def __init__(self):
        self.font = None
        self.big_font = None
        self.small_font = None
        self.title_font = None
        self.initialized = False
        self.selected = 0
        self.anim_timer = 0
        self.particles = []

    def init_fonts(self):
        if self.initialized:
            return
        self.font = pygame.font.SysFont("arial", 28, bold=True)
        self.big_font = pygame.font.SysFont("arial", 48, bold=True)
        self.small_font = pygame.font.SysFont("arial", 18)
        self.title_font = pygame.font.SysFont("arial", 72, bold=True)
        self.initialized = True

    def update_particles(self):
        if len(self.particles) < 30:
            import random
            px = random.randint(0, SCREEN_WIDTH)
            py = random.randint(0, SCREEN_HEIGHT)
            ps = random.uniform(0.3, 1.0)
            self.particles.append({"x": px, "y": py, "size": ps, "speed": random.uniform(0.2, 0.8), "alpha": random.randint(100, 200)})
        for p in self.particles:
            p["y"] += p["speed"]
            if p["y"] > SCREEN_HEIGHT:
                p["y"] = -10
                p["x"] = math.randint(0, SCREEN_WIDTH) if hasattr(math, 'randint') else __import__('random').randint(0, SCREEN_WIDTH)

    def draw_particles(self, surface):
        for p in self.particles:
            s = max(1, int(p["size"] * 4))
            col = (255, 255, 255)
            pygame.draw.circle(surface, col, (int(p["x"]), int(p["y"])), s)


class MainMenu(Menu):
    def __init__(self):
        super().__init__()
        self.options = ["Начать игру", "Рекорды", "Выход"]
        self.selected = 0
        self.penguin_frames = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.selected
        return -1

    def update(self):
        self.anim_timer += 1
        self.penguin_frames += 1
        self.update_particles()

    def draw(self, surface):
        self.init_fonts()
        surface.fill((15, 15, 40))

        self.draw_particles(surface)

        t = self.anim_timer * 0.02
        title_color = (
            int(200 + 55 * math.sin(t)),
            int(180 + 40 * math.sin(t + 1)),
            int(50 + 30 * math.sin(t + 2))
        )
        title = self.title_font.render("TUX RUNNER", True, title_color)
        shadow = self.title_font.render("TUX RUNNER", True, (0, 0, 0))
        surface.blit(shadow, (SCREEN_WIDTH // 2 - title.get_width() // 2 + 3, 103))
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 100))

        from sprites import draw_tux
        tux_y = 260 + int(8 * math.sin(self.anim_timer * 0.06))
        draw_tux(surface, SCREEN_WIDTH // 2, tux_y, "idle", self.penguin_frames // 8, True)

        for i, option in enumerate(self.options):
            y = 340 + i * 60
            is_selected = i == self.selected

            if is_selected:
                btn_w = 300
                btn_h = 50
                btn_x = SCREEN_WIDTH // 2 - btn_w // 2
                btn_rect = pygame.Rect(btn_x, y - 5, btn_w, btn_h)
                pygame.draw.rect(surface, COLOR_BUTTON_HOVER, btn_rect, border_radius=10)
                pygame.draw.rect(surface, COLOR_WHITE, btn_rect, 2, border_radius=10)

                arrow = self.font.render("▶ ", True, COLOR_YELLOW)
                surface.blit(arrow, (btn_x - 30, y + 8))

            color = COLOR_YELLOW if is_selected else COLOR_WHITE
            text = self.font.render(option, True, color)
            surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y + 10))

        controls = self.small_font.render("W/S or ↑/↓: Select  |  Enter/Space: Confirm", True, (120, 120, 150))
        surface.blit(controls, (SCREEN_WIDTH // 2 - controls.get_width() // 2, SCREEN_HEIGHT - 50))

        ver = self.small_font.render("v1.0 | Made with Pygame", True, (80, 80, 100))
        surface.blit(ver, (SCREEN_WIDTH // 2 - ver.get_width() // 2, SCREEN_HEIGHT - 25))


class PauseMenu(Menu):
    def __init__(self):
        super().__init__()
        self.options = ["Продолжить", "Заново", "В меню"]
        self.selected = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.selected
            elif event.key == pygame.K_ESCAPE:
                return 0
        return -1

    def draw(self, surface):
        self.init_fonts()
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        title = self.big_font.render("ПАУЗА", True, COLOR_WHITE)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 180))

        for i, option in enumerate(self.options):
            y = 300 + i * 60
            is_selected = i == self.selected
            color = COLOR_YELLOW if is_selected else COLOR_WHITE

            if is_selected:
                btn_w = 280
                btn_h = 50
                btn_x = SCREEN_WIDTH // 2 - btn_w // 2
                pygame.draw.rect(surface, COLOR_BUTTON_HOVER, (btn_x, y, btn_w, btn_h), border_radius=10)
                pygame.draw.rect(surface, COLOR_WHITE, (btn_x, y, btn_w, btn_h), 2, border_radius=10)

            text = self.font.render(option, True, color)
            surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y + 12))


class GameOverMenu(Menu):
    def __init__(self):
        super().__init__()
        self.options = ["Заново", "В меню"]
        self.selected = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.selected
        return -1

    def draw(self, surface, score=0):
        self.init_fonts()
        surface.fill((20, 0, 0))

        self.update_particles()
        self.draw_particles(surface)

        title = self.big_font.render("GAME OVER", True, COLOR_RED)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))

        if score > 0:
            score_text = self.font.render(f"Score: {score}", True, COLOR_COIN)
            surface.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 280))

        for i, option in enumerate(self.options):
            y = 360 + i * 60
            is_selected = i == self.selected
            color = COLOR_YELLOW if is_selected else COLOR_WHITE

            if is_selected:
                btn_w = 280
                btn_h = 50
                btn_x = SCREEN_WIDTH // 2 - btn_w // 2
                pygame.draw.rect(surface, COLOR_BUTTON_HOVER, (btn_x, y, btn_w, btn_h), border_radius=10)
                pygame.draw.rect(surface, COLOR_WHITE, (btn_x, y, btn_w, btn_h), 2, border_radius=10)

            text = self.font.render(option, True, color)
            surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y + 12))


class VictoryMenu(Menu):
    def __init__(self):
        super().__init__()
        self.options = ["Играть заново", "В меню"]
        self.selected = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.selected
        return -1

    def draw(self, surface, score=0):
        self.init_fonts()
        self.update_particles()
        surface.fill((10, 10, 40))
        self.draw_particles(surface)

        t = self.anim_timer * 0.03
        color = (
            int(200 + 55 * math.sin(t)),
            int(220 + 35 * math.sin(t + 2)),
            int(50 + 30 * math.sin(t + 4))
        )
        title = self.big_font.render("ПОБЕДА!", True, color)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))

        congrats = self.font.render("Ты прошёл все уровни!", True, COLOR_WHITE)
        surface.blit(congrats, (SCREEN_WIDTH // 2 - congrats.get_width() // 2, 230))

        score_text = self.font.render(f"Итоговый счёт: {score}", True, COLOR_COIN)
        surface.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 280))

        from sprites import draw_tux
        draw_tux(surface, SCREEN_WIDTH // 2, 380, "idle", self.anim_timer // 6, True)

        for i, option in enumerate(self.options):
            y = 430 + i * 60
            is_selected = i == self.selected
            color_btn = COLOR_YELLOW if is_selected else COLOR_WHITE

            if is_selected:
                btn_w = 280
                btn_h = 50
                btn_x = SCREEN_WIDTH // 2 - btn_w // 2
                pygame.draw.rect(surface, COLOR_BUTTON_HOVER, (btn_x, y, btn_w, btn_h), border_radius=10)
                pygame.draw.rect(surface, COLOR_WHITE, (btn_x, y, btn_w, btn_h), 2, border_radius=10)

            text = self.font.render(option, True, color_btn)
            surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y + 12))

        self.anim_timer += 1


class RecordsMenu(Menu):
    def __init__(self):
        super().__init__()
        self.records = []
        self.back_selected = False

    def load_records(self):
        import json
        import os
        try:
            with open(RECORDS_FILE, "r") as f:
                self.records = json.load(f).get("records", [])
        except (FileNotFoundError, json.JSONDecodeError):
            self.records = []

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                return True
        return False

    def draw(self, surface):
        self.init_fonts()
        surface.fill((15, 15, 40))

        title = self.big_font.render("РЕКОРДЫ", True, COLOR_YELLOW)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))

        if not self.records:
            no_records = self.font.render("Пока нет рекордов", True, (150, 150, 170))
            surface.blit(no_records, (SCREEN_WIDTH // 2 - no_records.get_width() // 2, 200))
        else:
            header = self.font.render("  #     Score     Coins     Level", True, COLOR_WHITE)
            surface.blit(header, (SCREEN_WIDTH // 2 - 200, 140))

            pygame.draw.line(surface, (60, 60, 80), (SCREEN_WIDTH // 2 - 200, 175), (SCREEN_WIDTH // 2 + 200, 175), 1)

            for i, rec in enumerate(self.records[:10]):
                y = 190 + i * 40
                rank = f"{i + 1}."
                score = str(rec.get("score", 0))
                coins = str(rec.get("coins", 0))
                level = str(rec.get("level", 1))

                rank_col = COLOR_YELLOW if i < 3 else COLOR_WHITE
                rank_text = self.font.render(f"{rank:<6}{score:<12}{coins:<12}{level}", True, rank_col)
                surface.blit(rank_text, (SCREEN_WIDTH // 2 - 200, y))

        back = self.small_font.render("Нажми Enter или Esc для возврата", True, (120, 120, 150))
        surface.blit(back, (SCREEN_WIDTH // 2 - back.get_width() // 2, SCREEN_HEIGHT - 60))
