import pygame
from settings import *


def draw_tux(surface, x, y, state="idle", frame=0, facing_right=True):
    w, h = 32, 40
    sx = x - w // 2
    sy = y - h

    if not facing_right:
        temp = pygame.Surface((w, h), pygame.SRCALPHA)
        draw_tux_body(temp, w // 2, h, state, frame, True)
        flipped = pygame.transform.flip(temp, True, False)
        surface.blit(flipped, (sx, sy))
    else:
        draw_tux_body(surface, x, y, state, frame, False)


def draw_tux_body(surface, cx, cy, state, frame, mirror):
    head_y = cy - 30
    body_y = cy - 14

    pygame.draw.ellipse(surface, TUX_BLACK, (cx - 14, head_y, 28, 22))
    pygame.draw.ellipse(surface, TUX_WHITE, (cx - 9, head_y + 4, 18, 16))

    eye_x = cx + (4 if not mirror else -4)
    pygame.draw.ellipse(surface, TUX_WHITE, (eye_x - 4, head_y + 6, 8, 8))
    pygame.draw.ellipse(surface, COLOR_BLACK, (eye_x - 2, head_y + 8, 4, 5))

    beak_x = cx + (6 if not mirror else -6)
    pts = [(beak_x, head_y + 14), (beak_x + (6 if not mirror else -6), head_y + 16), (beak_x, head_y + 19)]
    pygame.draw.polygon(surface, TUX_ORANGE, pts)

    pygame.draw.ellipse(surface, TUX_BLACK, (cx - 12, body_y, 24, 16))
    pygame.draw.ellipse(surface, TUX_WHITE, (cx - 8, body_y + 2, 16, 12))

    if state == "idle":
        leg_offset = 0
    elif state == "run":
        leg_offset = int(3 * ((frame % 4) - 1.5))
    elif state == "jump":
        leg_offset = -3
    elif state == "fall":
        leg_offset = 2
    else:
        leg_offset = 0

    pygame.draw.ellipse(surface, TUX_ORANGE, (cx - 8 + leg_offset, cy - 4, 7, 5))
    pygame.draw.ellipse(surface, TUX_ORANGE, (cx + 1 - leg_offset, cy - 4, 7, 5))

    if state == "jump":
        wing_y = body_y - 2
        pygame.draw.ellipse(surface, TUX_BLACK, (cx - 18, wing_y, 8, 10))
        pygame.draw.ellipse(surface, TUX_BLACK, (cx + 10, wing_y, 8, 10))
    elif state == "run":
        wing_phase = (frame % 8)
        left_wing_y = body_y + (2 if wing_phase < 4 else -2)
        right_wing_y = body_y + (-2 if wing_phase < 4 else 2)
        pygame.draw.ellipse(surface, TUX_BLACK, (cx - 17, left_wing_y, 7, 10))
        pygame.draw.ellipse(surface, TUX_BLACK, (cx + 10, right_wing_y, 7, 10))
    else:
        pygame.draw.ellipse(surface, TUX_BLACK, (cx - 16, body_y, 7, 10))
        pygame.draw.ellipse(surface, TUX_BLACK, (cx + 9, body_y, 7, 10))


def generate_tux_frames():
    frames = {}
    for state in ["idle", "run", "jump", "fall", "dead"]:
        frames[state] = []
        frame_count = 8 if state == "run" else 4 if state == "idle" else 1
        for i in range(frame_count):
            surf = pygame.Surface((48, 48), pygame.SRCALPHA)
            draw_tux_body(surf, 24, 44, state, i, False)
            frames[state].append(surf)
            surf_flipped = pygame.transform.flip(surf, True, False)
            frames[state].append(surf_flipped)
    return frames


def generate_tile_images():
    tiles = {}
    ts = TILE_SIZE

    surf = pygame.Surface((ts, ts))
    surf.fill(TILE_GRASS_TOP)
    pygame.draw.rect(surf, TILE_DIRT, (0, 8, ts, ts - 8))
    for i in range(0, ts, 8):
        pygame.draw.line(surf, TILE_GRASS_TOP, (i, 7), (i + 4, 11), 2)
    tiles["grass"] = surf

    surf = pygame.Surface((ts, ts))
    surf.fill(TILE_DIRT)
    for y in range(0, ts, 10):
        for x in (0, 16) if y % 20 == 0 else (8, 24):
            pygame.draw.rect(surf, (120, 85, 50), (x, y, 14, 8), 1)
    tiles["dirt"] = surf

    surf = pygame.Surface((ts, ts))
    surf.fill(TILE_BRICK)
    pygame.draw.rect(surf, COLOR_BLACK, (0, 0, ts, ts), 2)
    pygame.draw.line(surf, TILE_BRICK_LINES, (0, ts // 2), (ts, ts // 2), 1)
    pygame.draw.line(surf, TILE_BRICK_LINES, (ts // 2, 0), (ts // 2, ts // 2), 1)
    pygame.draw.line(surf, TILE_BRICK_LINES, (ts // 4, ts // 2), (ts // 4, ts), 1)
    pygame.draw.line(surf, TILE_BRICK_LINES, (3 * ts // 4, ts // 2), (3 * ts // 4, ts), 1)
    tiles["brick"] = surf

    surf = pygame.Surface((ts, ts))
    surf.fill(TILE_QUESTION)
    pygame.draw.rect(surf, COLOR_GOLD, (0, 0, ts, ts), 3)
    font = pygame.font.SysFont("arial", 24, bold=True)
    txt = font.render("?", True, COLOR_BLACK)
    surf.blit(txt, (ts // 2 - txt.get_width() // 2, ts // 2 - txt.get_height() // 2))
    tiles["question"] = surf

    surf = pygame.Surface((ts, ts))
    surf.fill(TILE_SPIKE)
    pts = [(ts // 2, 2), (ts - 4, ts - 2), (4, ts - 2)]
    pygame.draw.polygon(surf, (220, 220, 220), pts)
    pygame.draw.polygon(surf, COLOR_BLACK, pts, 2)
    tiles["spike"] = surf

    surf = pygame.Surface((ts, ts))
    surf.fill(TILE_PLATFORM)
    pygame.draw.rect(surf, (140, 140, 140), (0, 0, ts, 6))
    pygame.draw.rect(surf, COLOR_BLACK, (0, 0, ts, ts), 2)
    tiles["platform"] = surf

    surf = pygame.Surface((8, ts))
    surf.fill(TILE_FLAG_POLE)
    pygame.draw.circle(surf, COLOR_GREEN, (4, 6), 6)
    tiles["flag_pole"] = surf

    surf = pygame.Surface((24, 18))
    pygame.draw.polygon(surf, COLOR_RED, [(0, 0), (24, 9), (0, 18)])
    tiles["flag"] = surf

    surf = pygame.Surface((ts, ts * 2))
    surf.fill(TILE_PIPE_GREEN)
    pygame.draw.rect(surf, TILE_PIPE_DARK, (0, 0, ts, 12))
    pygame.draw.rect(surf, COLOR_BLACK, (0, 0, ts, ts * 2), 2)
    tiles["pipe"] = surf

    surf = pygame.Surface((ts * 3, ts * 3))
    surf.fill(TILE_CASTLE)
    for bx in range(3):
        for by in range(3):
            rx = bx * ts
            ry = by * ts
            pygame.draw.rect(surf, (140, 140, 150), (rx, ry, ts, ts), 1)
    pygame.draw.rect(surf, COLOR_BLACK, (0, 0, ts * 3, ts * 3), 2)
    pygame.draw.rect(surf, COLOR_BLACK, (ts, ts * 2, ts, ts))
    pygame.draw.rect(surf, (100, 80, 60), (ts + 4, ts * 2 + 4, ts - 8, ts - 4))
    for bx in range(3):
        pygame.draw.rect(surf, (140, 140, 150), (bx * ts + ts // 2 - 2, 0, 4, 8))
    tiles["castle"] = surf

    surf = pygame.Surface((ts, ts), pygame.SRCALPHA)
    pygame.draw.rect(surf, (0, 0, 0, 0), (0, 0, ts, ts))
    tiles["empty"] = surf

    return tiles


def generate_coin_frames():
    frames = []
    for i in range(4):
        w = max(4, int(16 * abs(1 - i * 0.33)))
        surf = pygame.Surface((w, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, COLOR_COIN, (0, 0, w, 16))
        pygame.draw.ellipse(surf, COLOR_GOLD, (0, 0, w, 16), 2)
        if w > 8:
            font = pygame.font.SysFont("arial", 10, bold=True)
            txt = font.render("$", True, COLOR_GOLD)
            surf.blit(txt, (w // 2 - txt.get_width() // 2, 8 - txt.get_height() // 2))
        frames.append(surf)
    return frames


def generate_enemy_frames(enemy_type="walk"):
    frames = []
    if enemy_type == "walk":
        for i in range(2):
            surf = pygame.Surface((32, 32), pygame.SRCALPHA)
            color = (180, 50, 50) if i == 0 else (160, 40, 40)
            pygame.draw.ellipse(surf, color, (4, 8, 24, 20))
            pygame.draw.circle(surf, color, (16, 10), 10)
            pygame.draw.circle(surf, COLOR_WHITE, (12, 8), 4)
            pygame.draw.circle(surf, COLOR_WHITE, (20, 8), 4)
            pygame.draw.circle(surf, COLOR_BLACK, (13, 9), 2)
            pygame.draw.circle(surf, COLOR_BLACK, (21, 9), 2)
            pygame.draw.line(surf, COLOR_BLACK, (10, 15), (14, 13), 2)
            pygame.draw.line(surf, COLOR_BLACK, (22, 15), (18, 13), 2)
            if i == 0:
                pygame.draw.line(surf, COLOR_BLACK, (8, 28), (12, 26), 2)
                pygame.draw.line(surf, COLOR_BLACK, (24, 28), (20, 26), 2)
            else:
                pygame.draw.line(surf, COLOR_BLACK, (10, 28), (14, 26), 2)
                pygame.draw.line(surf, COLOR_BLACK, (22, 28), (18, 26), 2)
            frames.append(surf)
    elif enemy_type == "fly":
        for i in range(2):
            surf = pygame.Surface((32, 24), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, (100, 60, 180), (8, 6, 16, 14))
            pygame.draw.circle(surf, (100, 60, 180), (16, 8), 8)
            pygame.draw.circle(surf, COLOR_WHITE, (13, 6), 3)
            pygame.draw.circle(surf, COLOR_WHITE, (19, 6), 3)
            pygame.draw.circle(surf, COLOR_BLACK, (14, 7), 2)
            pygame.draw.circle(surf, COLOR_BLACK, (20, 7), 2)
            wing_y = 4 if i == 0 else 8
            pygame.draw.ellipse(surf, (80, 40, 150), (0, wing_y, 10, 6))
            pygame.draw.ellipse(surf, (80, 40, 150), (22, wing_y, 10, 6))
            frames.append(surf)
    elif enemy_type == "spike_ball":
        for i in range(2):
            surf = pygame.Surface((28, 28), pygame.SRCALPHA)
            center = (14, 14)
            radius = 10
            color = (150, 40, 40) if i == 0 else (180, 50, 50)
            pygame.draw.circle(surf, color, center, radius)
            for angle in range(0, 360, 45):
                import math
                rad = math.radians(angle + (i * 15))
                ex = center[0] + int(14 * math.cos(rad))
                ey = center[1] + int(14 * math.sin(rad))
                pygame.draw.line(surf, (200, 60, 60), center, (ex, ey), 3)
            pygame.draw.circle(surf, COLOR_BLACK, (11, 11), 3)
            pygame.draw.circle(surf, COLOR_BLACK, (17, 11), 3)
            frames.append(surf)
    return frames


def generate_heart_image():
    surf = pygame.Surface((20, 20), pygame.SRCALPHA)
    pygame.draw.polygon(surf, COLOR_RED, [
        (10, 4), (14, 0), (18, 4), (18, 10), (10, 18), (2, 10), (2, 4), (6, 0)
    ])
    return surf


def generate_mushroom_image():
    surf = pygame.Surface((24, 24), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, COLOR_RED, (2, 2, 20, 14))
    pygame.draw.circle(surf, COLOR_WHITE, (8, 8), 3)
    pygame.draw.circle(surf, COLOR_WHITE, (16, 8), 3)
    pygame.draw.rect(surf, (220, 200, 170), (8, 14, 8, 8))
    return surf


def generate_star_image():
    surf = pygame.Surface((24, 24), pygame.SRCALPHA)
    import math
    points = []
    for i in range(10):
        angle = math.radians(i * 36 - 90)
        r = 12 if i % 2 == 0 else 5
        px = 12 + r * math.cos(angle)
        py = 12 + r * math.sin(angle)
        points.append((px, py))
    pygame.draw.polygon(surf, COLOR_YELLOW, points)
    return surf
