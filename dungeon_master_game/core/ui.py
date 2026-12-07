"""Отрисовка меню, комнат и игровых экранов."""
import pygame
from settings import *


def draw_text(surface, text, font, color, center):
    image = font.render(text, True, color)
    surface.blit(image, image.get_rect(center=center))


def button(surface, text, y, mouse_pos=None):
    rect = pygame.Rect(WIDTH // 2 - 190, y, 380, 56)
    color = (95, 95, 125) if mouse_pos and rect.collidepoint(mouse_pos) else (55, 55, 75)
    pygame.draw.rect(surface, color, rect, border_radius=12)
    pygame.draw.rect(surface, (150, 150, 180), rect, 2, border_radius=12)
    draw_text(surface, text, FONT, WHITE, rect.center)
    return rect


def draw_menu(surface, mouse_pos, state, language, player):
    surface.fill((20, 20, 35))
    draw_text(surface, "TREASURE DUNGEON" if language == "en" else "ПОДЗЕМЕЛЬЕ СОКРОВИЩ", BIG_FONT, COIN_COLOR, (WIDTH // 2, HEIGHT // 3))
    if state == "menu":
        labels = [(("PLAY" if language == "en" else "ИГРАТЬ"), "play"), (("SETTINGS" if language == "en" else "НАСТРОЙКИ"), "settings"), (("EXIT" if language == "en" else "ВЫЙТИ"), "exit")]
        rects = {}
        for i, (label, key) in enumerate(labels):
            rects[key] = button(surface, label, HEIGHT // 2 + i * 76, mouse_pos)
        return rects
    if state == "settings":
        language_label = "Language: English" if language == "en" else "Язык: русский"
        return {
            "language": button(surface, language_label, HEIGHT // 2 - 45, mouse_pos),
            "customize": button(surface, "CUSTOMIZE" if language == "en" else "ПЕРСОНАЖ", HEIGHT // 2 + 30, mouse_pos),
            "back": button(surface, "BACK" if language == "en" else "НАЗАД", HEIGHT // 2 + 105, mouse_pos),
        }
    draw_text(surface, "CHARACTER" if language == "en" else "ПЕРСОНАЖ", BIG_FONT, COIN_COLOR, (WIDTH // 2, HEIGHT // 4))
    preview = pygame.Rect(WIDTH // 2 - 34, HEIGHT // 2 - 100, 68, 68)
    pygame.draw.rect(surface, player.body_color, preview, border_radius=12)
    pygame.draw.circle(surface, player.eye_color, (preview.x + 20, preview.y + 24), 6)
    pygame.draw.circle(surface, player.eye_color, (preview.x + 48, preview.y + 24), 6)
    return {
        "body": button(surface, "BODY COLOR" if language == "en" else "ЦВЕТ ТЕЛА", HEIGHT // 2 - 10, mouse_pos),
        "eyes": button(surface, "EYE COLOR" if language == "en" else "ЦВЕТ ГЛАЗ", HEIGHT // 2 + 62, mouse_pos),
        "back": button(surface, "BACK" if language == "en" else "НАЗАД", HEIGHT // 2 + 134, mouse_pos),
    }


def draw_game(surface, room, player, room_number, total_coins, message, message_time):
    surface.fill(BG)
    grid = room["grid"]
    for y in range(ROWS):
        for x in range(COLS):
            rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
            color = WALL if grid[y][x] else FLOOR
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, (45, 45, 58) if not grid[y][x] else (85, 85, 105), rect, 1)

    for x, y in room["coins"]:
        center = (x * TILE + TILE // 2, y * TILE + TILE // 2)
        pygame.draw.circle(surface, COIN_COLOR, center, 10)
        pygame.draw.circle(surface, (255, 235, 130), center, 4)

    for x, y in room["traps"]:
        rect = pygame.Rect(x * TILE + 5, y * TILE + 5, TILE - 10, TILE - 10)
        pygame.draw.rect(surface, TRAP_COLOR, rect, border_radius=6)
        pygame.draw.line(surface, WHITE, rect.topleft, rect.bottomright, 2)
        pygame.draw.line(surface, WHITE, rect.topright, rect.bottomleft, 2)

    for x, y in room["medkits"]:
        rect = pygame.Rect(x * TILE + 9, y * TILE + 9, TILE - 18, TILE - 18)
        pygame.draw.rect(surface, (235, 235, 235), rect, border_radius=4)
        pygame.draw.rect(surface, (210, 45, 45), (rect.centerx - 3, rect.y + 5, 6, rect.height - 10))
        pygame.draw.rect(surface, (210, 45, 45), (rect.x + 5, rect.centery - 3, rect.width - 10, 6))

    for (x, y), gear in room["equipment"].items():
        rect = pygame.Rect(x * TILE + 8, y * TILE + 8, TILE - 16, TILE - 16)
        pygame.draw.rect(surface, (150, 100, 220), rect, border_radius=5)
        draw_text(surface, "+", FONT, WHITE, rect.center)

    for enemy in room["enemies"]:
        if not enemy.alive:
            continue
        color = ENEMY_COLORS[enemy.kind]
        rect = pygame.Rect(enemy.x * TILE + 6, enemy.y * TILE + 6, TILE - 12, TILE - 12)
        pygame.draw.rect(surface, color, rect, border_radius=8)
        # Полоска здоровья врага.
        bar = pygame.Rect(rect.x, rect.y - 7, rect.width, 5)
        pygame.draw.rect(surface, (70, 25, 25), bar)
        pygame.draw.rect(surface, (70, 220, 90), (bar.x, bar.y, int(bar.width * enemy.hp / enemy.max_hp), bar.height))

    door_x, door_y = COLS - 2, ROWS - 2
    door = pygame.Rect(door_x * TILE + 7, door_y * TILE + 5, TILE - 14, TILE - 10)
    pygame.draw.rect(surface, EXIT_COLOR if room_number == ROOM_COUNT and total_coins >= EXIT_COST else DOOR_COLOR, door, border_radius=6)

    p_rect = pygame.Rect(player.x * TILE + 6, player.y * TILE + 6, TILE - 12, TILE - 12)
    pygame.draw.rect(surface, player.body_color, p_rect, border_radius=9)
    pygame.draw.circle(surface, player.eye_color, (p_rect.x + 11, p_rect.y + 13), 4)
    pygame.draw.circle(surface, player.eye_color, (p_rect.x + 25, p_rect.y + 13), 4)

    panel_y = ROWS * TILE
    pygame.draw.rect(surface, (25, 25, 38), (0, panel_y, WIDTH, PANEL_HEIGHT))
    pygame.draw.rect(surface, (180, 55, 55), (18, panel_y + 14, 210, 18), border_radius=5)
    hp_width = int(210 * player.hp / player.max_hp) if player.max_hp else 0
    pygame.draw.rect(surface, (55, 200, 90), (18, panel_y + 14, hp_width, 18), border_radius=5)
    surface.blit(SMALL_FONT.render(f"HP: {player.hp}/{player.max_hp}", True, WHITE), (18, panel_y + 38))
    surface.blit(SMALL_FONT.render(f"Урон: {player.damage}   Монеты: {total_coins}/{EXIT_COST}", True, COIN_COLOR), (260, panel_y + 14))
    surface.blit(SMALL_FONT.render(f"Комната: {room_number}/{ROOM_COUNT}", True, WHITE), (690, panel_y + 14))
    surface.blit(SMALL_FONT.render("WASD/стрелки — ходьба | SPACE — атака | ESC — меню", True, (190, 190, 200)), (18, panel_y + 72))
    if message and pygame.time.get_ticks() - message_time < 1800:
        draw_text(surface, message, SMALL_FONT, WHITE, (WIDTH // 2, panel_y + 56))


def draw_end_screen(surface, won, coins):
    surface.fill((15, 40, 25) if won else (35, 15, 20))
    draw_text(surface, "ПОБЕДА!" if won else "ИГРА ОКОНЧЕНА", BIG_FONT, EXIT_COLOR if won else (255, 75, 75), (WIDTH // 2, HEIGHT // 2 - 55))
    draw_text(surface, f"Собрано монет: {coins}", FONT, COIN_COLOR, (WIDTH // 2, HEIGHT // 2 + 5))
    draw_text(surface, "ENTER — начать заново | ESC — меню", SMALL_FONT, WHITE, (WIDTH // 2, HEIGHT // 2 + 65))
