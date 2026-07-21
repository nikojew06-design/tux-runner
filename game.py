import pygame
import json
import os
import math
from settings import *
from player import Player
from camera import Camera
from ui import HUD
from menus import MainMenu, PauseMenu, GameOverMenu, VictoryMenu, RecordsMenu
from levels import build_level, LEVELS
from sprites import generate_tile_images, generate_coin_frames, generate_enemy_frames, draw_tux


class Game:
    STATE_MENU = "menu"
    STATE_PLAYING = "playing"
    STATE_PAUSED = "paused"
    STATE_GAME_OVER = "game_over"
    STATE_LEVEL_TRANSITION = "level_transition"
    STATE_LEVEL_COMPLETE = "level_complete"
    STATE_VICTORY = "victory"
    STATE_RECORDS = "records"

    def __init__(self, screen):
        self.screen = screen
        self.state = self.STATE_MENU
        self.clock = pygame.time.Clock()

        self.main_menu = MainMenu()
        self.pause_menu = PauseMenu()
        self.game_over_menu = GameOverMenu()
        self.victory_menu = VictoryMenu()
        self.records_menu = RecordsMenu()
        self.hud = HUD()

        self.tile_images = generate_tile_images()
        self.coin_frames = generate_coin_frames()

        self.current_level = 0
        self.player = None
        self.camera = None
        self.level_data = None
        self.transition_timer = 0
        self.complete_timer = 0
        self.death_delay = 0

        self.score_popups = []

        self.sound_jump = None
        self.sound_coin = None
        self.sound_stomp = None
        self.sound_hurt = None
        self.sound_powerup = None
        self.sound_flag = None
        self.init_sounds()

    def init_sounds(self):
        try:
            pygame.mixer.init()
            self.sound_jump = self.generate_beep(440, 0.1)
            self.sound_coin = self.generate_beep(880, 0.1)
            self.sound_stomp = self.generate_beep(220, 0.15)
            self.sound_hurt = self.generate_beep(150, 0.2)
            self.sound_powerup = self.generate_beep(660, 0.15)
            self.sound_flag = self.generate_beep(523, 0.3)
        except Exception:
            pass

    def generate_beep(self, freq, duration):
        try:
            sample_rate = 44100
            n_samples = int(sample_rate * duration)
            buf = bytearray(n_samples * 2)
            for i in range(n_samples):
                t = i / sample_rate
                val = int(32767 * math.sin(2 * math.pi * freq * t) * max(0, 1 - t / duration))
                buf[i * 2] = val & 0xFF
                buf[i * 2 + 1] = (val >> 8) & 0xFF
            sound = pygame.mixer.Sound(buffer=bytes(buf))
            sound.set_volume(0.3)
            return sound
        except Exception:
            return None

    def play_sound(self, sound):
        if sound:
            try:
                sound.play()
            except Exception:
                pass

    def start_game(self):
        self.current_level = 0
        self.load_level(0)
        self.state = self.STATE_LEVEL_TRANSITION
        self.transition_timer = 0

    def load_level(self, level_num):
        if level_num >= len(LEVELS):
            self.state = self.STATE_VICTORY
            self.victory_menu.anim_timer = 0
            self.save_record()
            return

        prev_coins = self.player.coins if self.player else 0
        prev_lives = self.player.lives if self.player else 3
        prev_score = self.player.score if self.player else 0

        self.level_data = build_level(LEVELS[level_num], self.tile_images)
        spawn = self.level_data["spawn"]

        tile_groups = [self.level_data["solid"]]
        self.player = Player(spawn[0], spawn[1], tile_groups)
        self.player.coins = prev_coins
        self.player.lives = prev_lives
        self.player.score = prev_score

        self.camera = Camera(self.level_data["width"], self.level_data["height"])
        self.current_level = level_num

    def save_record(self):
        records = []
        try:
            with open(RECORDS_FILE, "r") as f:
                records = json.load(f).get("records", [])
        except (FileNotFoundError, json.JSONDecodeError):
            pass

        record = {
            "score": self.player.score,
            "coins": self.player.coins,
            "level": self.current_level + 1,
        }
        records.append(record)
        records.sort(key=lambda r: r["score"], reverse=True)
        records = records[:10]

        os.makedirs(os.path.dirname(RECORDS_FILE), exist_ok=True)
        with open(RECORDS_FILE, "w") as f:
            json.dump({"records": records}, f, indent=2)

    def add_score_popup(self, x, y, text, color=COLOR_COIN):
        self.score_popups.append({"x": x, "y": y, "text": text, "color": color, "timer": 0})

    def update_score_popups(self):
        for popup in self.score_popups[:]:
            popup["timer"] += 1
            popup["y"] -= 1.5
            if popup["timer"] > 40:
                self.score_popups.remove(popup)

    def draw_score_popups(self, cam_x, cam_y):
        font = pygame.font.SysFont("arial", 16, bold=True)
        for popup in self.score_popups:
            alpha = max(0, 255 - popup["timer"] * 7)
            text = font.render(popup["text"], True, popup["color"])
            text.set_alpha(alpha)
            self.screen.blit(text, (popup["x"] - cam_x, popup["y"] - cam_y))

    def handle_menu_event(self, event):
        result = self.main_menu.handle_event(event)
        if result == 0:
            self.start_game()
        elif result == 1:
            self.records_menu.load_records()
            self.state = self.STATE_RECORDS
        elif result == 2:
            return "quit"
        return None

    def handle_records_event(self, event):
        if self.records_menu.handle_event(event):
            self.state = self.STATE_MENU

    def handle_pause_event(self, event):
        result = self.pause_menu.handle_event(event)
        if result == 0:
            self.state = self.STATE_PLAYING
        elif result == 1:
            self.load_level(self.current_level)
            self.state = self.STATE_PLAYING
        elif result == 2:
            self.state = self.STATE_MENU

    def handle_game_over_event(self, event):
        result = self.game_over_menu.handle_event(event)
        if result == 0:
            self.start_game()
        elif result == 1:
            self.state = self.STATE_MENU

    def handle_victory_event(self, event):
        result = self.victory_menu.handle_event(event)
        if result == 0:
            self.start_game()
        elif result == 1:
            self.state = self.STATE_MENU

    def check_player_enemy_collisions(self):
        if self.player.dead or self.player.invincible_timer > 0:
            return

        player_rect = self.player.rect
        for enemy in self.level_data["enemies"]:
            if not enemy.alive:
                continue
            if player_rect.colliderect(enemy.rect):
                if self.player.vel_y > 0 and player_rect.bottom < enemy.rect.centery + 10:
                    enemy.stomp()
                    self.player.vel_y = PLAYER_JUMP_FORCE * 0.7
                    self.player.score += 50
                    self.add_score_popup(enemy.rect.centerx, enemy.rect.top, "+50", COLOR_YELLOW)
                    self.play_sound(self.sound_stomp)
                else:
                    self.player.take_damage()
                    self.play_sound(self.sound_hurt)

    def check_player_coin_collisions(self):
        for coin in self.level_data["coins"]:
            if not coin.collected and self.player.rect.colliderect(coin.rect):
                if coin.collect():
                    self.player.add_coin()
                    self.add_score_popup(coin.rect.centerx, coin.rect.top, "+10")
                    self.play_sound(self.sound_coin)

    def check_player_pickup_collisions(self):
        for pickup in self.level_data["pickups"]:
            if not pickup.collected and self.player.rect.colliderect(pickup.rect):
                if pickup.collect():
                    if pickup.pickup_type == "heart":
                        self.player.heal()
                        self.add_score_popup(pickup.rect.centerx, pickup.rect.top, "+HP", COLOR_RED)
                    elif pickup.pickup_type == "mushroom":
                        self.player.add_life()
                        self.add_score_popup(pickup.rect.centerx, pickup.rect.top, "+1 LIFE", COLOR_GREEN)
                    elif pickup.pickup_type == "star":
                        self.player.add_score(100)
                        self.add_score_popup(pickup.rect.centerx, pickup.rect.top, "+100", COLOR_YELLOW)
                    self.play_sound(self.sound_powerup)

    def check_question_blocks(self):
        if self.player.vel_y >= 0:
            return

        check_rect = pygame.Rect(self.player.rect.x, self.player.rect.top - 4, self.player.width, 4)
        for tile in self.level_data["solid"]:
            if tile.is_question and check_rect.colliderect(tile.rect):
                if tile.bump():
                    self.player.add_coin()
                    self.player.score += 20
                    self.add_score_popup(tile.rect.centerx, tile.rect.top, "+20")
                    self.play_sound(self.sound_coin)

    def check_flag_reached(self):
        if self.level_data.get("flag") and not self.player.won:
            flag_x, flag_y = self.level_data["flag"]
            flag_rect = pygame.Rect(flag_x, flag_y, TILE_SIZE, TILE_SIZE * 2)
            if self.player.rect.colliderect(flag_rect):
                self.player.won = True
                self.player.score += 200
                self.play_sound(self.sound_flag)
                self.state = self.STATE_LEVEL_COMPLETE
                self.complete_timer = 0

    def update_game(self):
        keys = pygame.key.get_pressed()
        jump_keys = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
        if jump_keys and not self.player.jump_held:
            self.player.do_jump()
            self.player.jump_held = True
            if self.player.vel_y < 0:
                self.play_sound(self.sound_jump)
        if not jump_keys:
            self.player.jump_held = False

        self.player.update(keys)

        self.check_question_blocks()
        self.check_player_coin_collisions()
        self.check_player_pickup_collisions()
        self.check_player_enemy_collisions()
        self.check_flag_reached()

        for tile in self.level_data["all"]:
            tile.update()
        for enemy in self.level_data["enemies"]:
            enemy.update(self.camera.x if self.camera else 0)
        for coin in self.level_data["coins"]:
            coin.update()
        for pickup in self.level_data["pickups"]:
            pickup.update()

        self.camera.update(self.player.rect)
        self.update_score_popups()

        if self.player.dead:
            self.death_delay += 1
            if self.death_delay > 90:
                self.death_delay = 0
                if self.player.lives <= 0:
                    self.state = self.STATE_GAME_OVER
                    self.save_record()
                else:
                    self.load_level(self.current_level)
                    self.state = self.STATE_PLAYING

    def draw_game(self):
        self.camera.draw_background(self.screen)

        cam_x = int(self.camera.x)
        cam_y = int(self.camera.y)

        for tile in self.level_data["all"]:
            tile.draw(self.screen, cam_x, cam_y)

        for coin in self.level_data["coins"]:
            coin.draw(self.screen, cam_x, cam_y)

        for pickup in self.level_data["pickups"]:
            pickup.draw(self.screen, cam_x, cam_y)

        for enemy in self.level_data["enemies"]:
            enemy.draw(self.screen, cam_x, cam_y)

        self.player.draw(self.screen, cam_x, cam_y)

        self.draw_score_popups(cam_x, cam_y)

        self.hud.draw(self.screen, self.player, LEVEL_NAMES[self.current_level], self.current_level)

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return "quit"

        if event.type == pygame.KEYDOWN:
            if self.state == self.STATE_MENU:
                return self.handle_menu_event(event)
            elif self.state == self.STATE_RECORDS:
                self.handle_records_event(event)
            elif self.state == self.STATE_PLAYING:
                if event.key == pygame.K_ESCAPE:
                    self.state = self.STATE_PAUSED
                    self.pause_menu.selected = 0
                elif event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    pass
            elif self.state == self.STATE_PAUSED:
                self.handle_pause_event(event)
            elif self.state == self.STATE_GAME_OVER:
                self.handle_game_over_event(event)
            elif self.state == self.STATE_VICTORY:
                self.handle_victory_event(event)
            elif self.state == self.STATE_LEVEL_COMPLETE:
                if self.complete_timer > 30:
                    self.current_level += 1
                    if self.current_level >= len(LEVELS):
                        self.state = self.STATE_VICTORY
                        self.victory_menu.anim_timer = 0
                    else:
                        self.load_level(self.current_level)
                        self.state = self.STATE_LEVEL_TRANSITION
                        self.transition_timer = 0

        if event.type == pygame.KEYUP:
            if self.state == self.STATE_PLAYING:
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    self.player.release_jump()

        return None

    def update(self):
        if self.state == self.STATE_MENU:
            self.main_menu.update()
        elif self.state == self.STATE_PLAYING:
            self.update_game()
        elif self.state == self.STATE_LEVEL_TRANSITION:
            self.transition_timer += 1
            if self.transition_timer > 120:
                self.state = self.STATE_PLAYING
        elif self.state == self.STATE_LEVEL_COMPLETE:
            self.complete_timer += 1
        elif self.state == self.STATE_VICTORY:
            self.victory_menu.update()

    def draw(self):
        if self.state == self.STATE_MENU:
            self.main_menu.draw(self.screen)
        elif self.state == self.STATE_RECORDS:
            self.records_menu.draw(self.screen)
        elif self.state == self.STATE_PLAYING:
            self.draw_game()
        elif self.state == self.STATE_PAUSED:
            self.draw_game()
            self.pause_menu.draw(self.screen)
        elif self.state == self.STATE_GAME_OVER:
            self.game_over_menu.draw(self.screen, self.player.score if self.player else 0)
        elif self.state == self.STATE_LEVEL_TRANSITION:
            self.hud.draw_level_transition(self.screen, self.current_level, LEVEL_NAMES[self.current_level], self.transition_timer)
        elif self.state == self.STATE_LEVEL_COMPLETE:
            self.draw_game()
            self.hud.draw_level_complete(self.screen, self.player.score, self.complete_timer)
        elif self.state == self.STATE_VICTORY:
            self.victory_menu.draw(self.screen, self.player.score if self.player else 0)
