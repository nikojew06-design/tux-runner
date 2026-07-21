import pygame
from settings import *


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, tile_groups):
        super().__init__()
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))

        self.vel_x = 0.0
        self.vel_y = 0.0
        self.pos_x = float(x)
        self.pos_y = float(y)
        self.on_ground = False
        self.on_wall = 0
        self.facing_right = True
        self.state = "idle"
        self.frame = 0
        self.frame_timer = 0

        self.health = PLAYER_MAX_HEALTH
        self.lives = 3
        self.coins = 0
        self.score = 0
        self.invincible_timer = 0
        self.dead = False
        self.death_timer = 0
        self.won = False
        self.tile_groups = tile_groups
        self.double_jump_available = True
        self.wall_jump_cooldown = 0

        self.jump_held = False

    def handle_input(self, keys):
        self.vel_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = PLAYER_SPEED
            self.facing_right = True

    def do_jump(self):
        if self.on_ground:
            self.vel_y = PLAYER_JUMP_FORCE
            self.on_ground = False
            self.double_jump_available = True
        elif self.on_wall != 0:
            self.vel_y = PLAYER_JUMP_FORCE * 0.85
            self.vel_x = PLAYER_SPEED * 2 * self.on_wall
            self.facing_right = self.on_wall < 0
            self.on_wall = 0
            self.wall_jump_cooldown = 12
        elif self.double_jump_available:
            self.vel_y = PLAYER_DOUBLE_JUMP_FORCE
            self.double_jump_available = False

    def release_jump(self):
        self.jump_held = False

    def update(self, keys):
        if self.dead:
            self.death_timer += 1
            if self.death_timer < 15:
                self.vel_y = -8
            else:
                self.vel_y += PLAYER_GRAVITY
            self.pos_y += self.vel_y
            self.rect.y = int(self.pos_y)
            return

        if self.wall_jump_cooldown > 0:
            self.wall_jump_cooldown -= 1

        self.handle_input(keys)

        if self.invincible_timer > 0:
            self.invincible_timer -= 1

        self.vel_y += PLAYER_GRAVITY
        if self.vel_y > PLAYER_MAX_FALL:
            self.vel_y = PLAYER_MAX_FALL

        self.move_axis("x")
        self.move_axis("y")

        self.check_on_ground()
        self.check_spikes()
        self.check_fall_death()
        self.update_state()
        self.frame_timer += 1
        if self.frame_timer >= 6:
            self.frame_timer = 0
            self.frame += 1

    def move_axis(self, axis):
        if axis == "x":
            self.pos_x += self.vel_x
            self.rect.x = int(self.pos_x)
            self.on_wall = 0
            for group in self.tile_groups:
                for tile in group:
                    if hasattr(tile, "solid") and tile.solid and self.rect.colliderect(tile.rect):
                        if self.vel_x > 0:
                            self.rect.right = tile.rect.left
                        elif self.vel_x < 0:
                            self.rect.left = tile.rect.right
                        self.pos_x = float(self.rect.x)
                        self.vel_x = 0
            if not self.on_ground:
                test_right = self.rect.copy()
                test_right.x += 2
                for group in self.tile_groups:
                    for tile in group:
                        if hasattr(tile, "solid") and tile.solid and test_right.colliderect(tile.rect):
                            self.on_wall = -1
                            break
                if self.on_wall == 0:
                    test_left = self.rect.copy()
                    test_left.x -= 2
                    for group in self.tile_groups:
                        for tile in group:
                            if hasattr(tile, "solid") and tile.solid and test_left.colliderect(tile.rect):
                                self.on_wall = 1
                                break
        elif axis == "y":
            self.pos_y += self.vel_y
            self.rect.y = int(self.pos_y)
            self.on_ground = False
            for group in self.tile_groups:
                for tile in group:
                    if hasattr(tile, "solid") and tile.solid and self.rect.colliderect(tile.rect):
                        if self.vel_y > 0:
                            self.rect.bottom = tile.rect.top
                            self.pos_y = float(self.rect.y)
                            self.vel_y = 0
                            self.on_ground = True
                            self.double_jump_available = True
                        elif self.vel_y < 0:
                            self.rect.top = tile.rect.bottom
                            self.pos_y = float(self.rect.y)
                            self.vel_y = 0

    def check_on_ground(self):
        if self.on_ground:
            return
        test = pygame.Rect(self.rect.x, self.rect.bottom + 1, self.rect.width, 2)
        for group in self.tile_groups:
            for tile in group:
                if hasattr(tile, "solid") and tile.solid and test.colliderect(tile.rect):
                    self.on_ground = True
                    self.double_jump_available = True
                    self.rect.bottom = tile.rect.top
                    self.pos_y = float(self.rect.y)
                    return

    def check_spikes(self):
        for group in self.tile_groups:
            for tile in group:
                if hasattr(tile, "is_spike") and tile.is_spike:
                    if self.rect.colliderect(tile.rect):
                        self.take_damage(PLAYER_MAX_HEALTH)

    def check_fall_death(self):
        if self.rect.top > SCREEN_HEIGHT + 100:
            self.die()

    def take_damage(self, amount=1):
        if self.invincible_timer > 0 or self.dead:
            return
        self.health -= amount
        if self.health <= 0:
            self.die()
        else:
            self.invincible_timer = PLAYER_INVINCIBLE_TIME

    def die(self):
        if self.dead:
            return
        self.dead = True
        self.death_timer = 0
        self.vel_y = -10
        self.lives -= 1

    def heal(self):
        self.health = min(self.health + 1, PLAYER_MAX_HEALTH)

    def add_coin(self):
        self.coins += 1
        self.score += COIN_VALUE
        if self.coins % 100 == 0:
            self.lives += 1

    def add_life(self):
        self.lives += 1

    def add_score(self, value):
        self.score += value

    def update_state(self):
        if self.dead:
            self.state = "dead"
        elif not self.on_ground:
            if self.vel_y < 0:
                self.state = "jump"
            else:
                self.state = "fall"
        elif self.vel_x != 0:
            self.state = "run"
        else:
            self.state = "idle"

    def draw(self, surface, camera_x, camera_y):
        if self.dead and self.death_timer > 60:
            return
        if self.invincible_timer > 0 and self.invincible_timer % 6 < 3:
            return
        from sprites import draw_tux
        draw_tux(surface, self.rect.centerx - camera_x, self.rect.bottom - camera_y,
                 self.state, self.frame, self.facing_right)
