"""Рисование меню, игровых комнат, инвентаря и экранов завершения."""
import pygame
import os
from settings import *
from core.equipment import WEAPONS, ARMORS

THEMES = {
    "cave": {"wall": (88, 91, 98), "floor": (53, 56, 62), "accent": (105, 115, 125)},
    "ruins": {"wall": (105, 91, 72), "floor": (66, 59, 50), "accent": (165, 135, 90)},
    "fungus": {"wall": (72, 88, 76), "floor": (42, 61, 49), "accent": (100, 160, 115)},
    "ice": {"wall": (110, 155, 175), "floor": (65, 105, 125), "accent": (175, 225, 240)},
    "core": {"wall": (150, 48, 48), "floor": (75, 72, 72), "accent": (245, 80, 45)},
    "gold": {"wall": (235, 180, 35), "floor": (185, 135, 25), "accent": (255, 225, 100)},
    "secret": {"wall": (100, 70, 130), "floor": (53, 43, 72), "accent": (190, 130, 255)},
}


# Кэш текстур: загруженные картинки не читаются с диска каждый кадр.
_TEXTURE_CACHE = {}
_SCALED_TEXTURE_CACHE = {}


def _get_texture(texture_name, biome=None):
    """Ищет сначала текстуру конкретного биома, затем общую текстуру."""
    project_root = os.path.dirname(os.path.dirname(__file__))
    names = []
    if biome:
        names.append(f"{biome}_{texture_name}.png")
    names.append(f"{texture_name}.png")

    for filename in names:
        path = os.path.join(project_root, "assets", "textures", filename)
        if path not in _TEXTURE_CACHE:
            try:
                _TEXTURE_CACHE[path] = pygame.image.load(path).convert_alpha()
            except (pygame.error, FileNotFoundError):
                _TEXTURE_CACHE[path] = None
        original = _TEXTURE_CACHE[path]
        if original is not None:
            cache_key = (path, TILE, TILE)
            if cache_key not in _SCALED_TEXTURE_CACHE:
                _SCALED_TEXTURE_CACHE[cache_key] = pygame.transform.smoothscale(original, (TILE, TILE))
            return _SCALED_TEXTURE_CACHE[cache_key]
    return None


def _draw_character_eyes(surface, rect, eye_color, radius):
    """Рисует два простых одноцветных глаза без зрачков и радужки."""
    eye_y = rect.y + int(rect.height * 0.36)
    eye_centers = (rect.x + int(rect.width * 0.32), rect.x + int(rect.width * 0.68))
    for eye_x in eye_centers:
        pygame.draw.circle(surface, eye_color, (eye_x, eye_y), radius)


def draw_text(surface, text, font, color, center):
    image = font.render(str(text), True, color)
    surface.blit(image, image.get_rect(center=center))


def button(surface, text, y, mouse_pos=None):
    rect = pygame.Rect(WIDTH // 2 - 190, y, 380, 56)
    color = (95, 95, 125) if mouse_pos and rect.collidepoint(mouse_pos) else (55, 55, 75)
    pygame.draw.rect(surface, color, rect, border_radius=12)
    pygame.draw.rect(surface, (150, 150, 180), rect, 2, border_radius=12)
    draw_text(surface, text, FONT, WHITE, rect.center)
    return rect


def draw_menu(surface, mouse_pos, state, language, player, has_saved_game=False):
    surface.fill((20, 20, 35))
    draw_text(surface, "TREASURE DUNGEON" if language == "en" else "ПОДЗЕМЕЛЬЕ СОКРОВИЩ", BIG_FONT, COIN_COLOR, (WIDTH // 2, HEIGHT // 3))
    if state == "menu":
        labels = [(("PLAY" if language == "en" else "НОВАЯ ИГРА"), "play")]
        if has_saved_game:
            labels.append((("CONTINUE" if language == "en" else "ПРОДОЛЖИТЬ"), "continue"))
        labels.extend([(("SETTINGS" if language == "en" else "НАСТРОЙКИ"), "settings"), (("EXIT" if language == "en" else "ВЫЙТИ"), "exit")])
        first_y = HEIGHT // 2 - (len(labels) - 1) * 34
        return {key: button(surface, label, first_y + i * 68, mouse_pos) for i, (label, key) in enumerate(labels)}
    if state == "settings":
        return {
            "language": button(surface, "Language: English" if language == "en" else "Язык: русский", HEIGHT // 2 - 45, mouse_pos),
            "customize": button(surface, "CUSTOMIZE" if language == "en" else "ПЕРСОНАЖ", HEIGHT // 2 + 30, mouse_pos),
            "back": button(surface, "BACK" if language == "en" else "НАЗАД", HEIGHT // 2 + 105, mouse_pos),
        }
    draw_text(surface, "CHARACTER" if language == "en" else "ПЕРСОНАЖ", BIG_FONT, COIN_COLOR, (WIDTH // 2, HEIGHT // 4))
    preview = pygame.Rect(WIDTH // 2 - 34, HEIGHT // 2 - 100, 68, 68)
    pygame.draw.rect(surface, player.body_color, preview, border_radius=12)
    _draw_character_eyes(surface, preview, player.eye_color, 6)
    return {
        "body": button(surface, "BODY COLOR" if language == "en" else "ЦВЕТ ТЕЛА", HEIGHT // 2 - 10, mouse_pos),
        "eyes": button(surface, "EYE COLOR" if language == "en" else "ЦВЕТ ГЛАЗ", HEIGHT // 2 + 62, mouse_pos),
        "back": button(surface, "BACK" if language == "en" else "НАЗАД", HEIGHT // 2 + 134, mouse_pos),
    }


def _draw_puddle(surface, x, y):
    r = pygame.Rect(x * TILE + TILE // 5, y * TILE + TILE // 3, TILE * 3 // 5, TILE // 3)
    pygame.draw.ellipse(surface, (55, 100, 125), r)
    pygame.draw.ellipse(surface, (100, 150, 170), r, 2)


_ICON_CACHE = {}

def _draw_item_icon(surface, item_type, rect, color=(190, 160, 70), item_key=None):
    # Если есть собственный PNG, он заменяет временную векторную иконку.
    if item_key:
        project_root = os.path.dirname(os.path.dirname(__file__))
        icon_path = os.path.join(project_root, "assets", "items", f"{item_key}.png")
        if icon_path not in _ICON_CACHE:
            try:
                _ICON_CACHE[icon_path] = pygame.image.load(icon_path).convert_alpha()
            except (pygame.error, FileNotFoundError):
                _ICON_CACHE[icon_path] = None
        icon = _ICON_CACHE[icon_path]
        if icon is not None:
            surface.blit(pygame.transform.scale(icon, rect.size), rect)
            return
    cx, cy = rect.center
    if item_type == "weapon":
        pygame.draw.line(surface, color, (rect.left + 7, rect.bottom - 7), (rect.right - 7, rect.top + 7), 5)
        pygame.draw.line(surface, (220, 220, 230), (cx - 5, cy + 5), (cx + 9, cy - 9), 3)
        pygame.draw.line(surface, color, (cx - 9, cy + 9), (cx - 2, cy + 2), 4)
    elif item_type == "armor":
        points = [(cx, rect.top + 4), (rect.right - 5, rect.top + 11), (rect.right - 9, rect.bottom - 7), (cx, rect.bottom - 2), (rect.left + 9, rect.bottom - 7), (rect.left + 5, rect.top + 11)]
        pygame.draw.polygon(surface, color, points)
        pygame.draw.polygon(surface, WHITE, points, 2)
    else:
        pygame.draw.rect(surface, color, rect.inflate(-10, -10), border_radius=5)


def draw_game(surface, room, player, room_number, total_coins, message, message_time):
    theme = THEMES.get(room.get("biome", "cave"), THEMES["cave"])
    wall_color, floor_color = theme["wall"], theme["floor"]
    surface.fill(BG)
    grid = room["grid"]
    for y in range(ROWS):
        for x in range(COLS):
            rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
            tile_kind = "wall" if grid[y][x] else "floor"
            tile_texture = _get_texture(tile_kind, room.get("biome", "cave"))
            if tile_texture is not None:
                surface.blit(tile_texture, rect)
            else:
                base_color = wall_color if grid[y][x] else floor_color
                pygame.draw.rect(surface, base_color, rect)
                edge = tuple(max(0, c - 18) for c in base_color)
                pygame.draw.rect(surface, edge, rect, 1)
            if room.get("biome") == "cave" and not grid[y][x] and (x * 7 + y * 11) % 37 == 0:
                _draw_puddle(surface, x, y)
            if room.get("biome") == "gold":
                pygame.draw.circle(surface, (255, 220, 90), rect.center, max(2, TILE // 18), 1)

    entrance = room.get("secret_entrance")
    if entrance:
        x, y = entrance
        entrance_rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
        entrance_texture = _get_texture("secret_entrance", room.get("biome", "cave"))
        if entrance_texture is not None:
            surface.blit(entrance_texture, entrance_rect)
        else:
            # Если пользователь не добавил PNG, рисуем портал стандартными фигурами.
            cx, cy = entrance_rect.center
            outer = entrance_rect.inflate(-10, -10)
            pygame.draw.rect(surface, (35, 24, 48), outer, border_radius=9)
            pygame.draw.rect(surface, (115, 75, 155), outer, 3, border_radius=9)
            portal = pygame.Rect(x * TILE + TILE // 4, y * TILE + TILE // 7,
                                 TILE // 2, TILE * 5 // 7)
            pygame.draw.ellipse(surface, (90, 45, 135), portal)
            pygame.draw.ellipse(surface, (205, 145, 255), portal, max(2, TILE // 16))
            pygame.draw.ellipse(surface, (135, 85, 205), portal.inflate(-TILE // 5, -TILE // 5), 2)
            pygame.draw.circle(surface, (235, 205, 255), (cx, cy), max(2, TILE // 14))
            for ox, oy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                pygame.draw.circle(surface, (225, 185, 255),
                                   (cx + ox * TILE // 3, cy + oy * TILE // 3), max(2, TILE // 18))

    for x, y in room["coins"]:
        center = (x * TILE + TILE // 2, y * TILE + TILE // 2)
        pygame.draw.circle(surface, COIN_COLOR, center, max(6, TILE // 5))
        pygame.draw.circle(surface, (255, 235, 130), center, max(3, TILE // 12))
    for x, y in room["traps"]:
        rect = pygame.Rect(x * TILE + 5, y * TILE + 5, TILE - 10, TILE - 10)
        pygame.draw.rect(surface, TRAP_COLOR, rect, border_radius=6)
        pygame.draw.line(surface, WHITE, rect.topleft, rect.bottomright, 2)
        pygame.draw.line(surface, WHITE, rect.topright, rect.bottomleft, 2)
    for x, y in room["medkits"]:
        rect = pygame.Rect(x * TILE + 8, y * TILE + 8, TILE - 16, TILE - 16)
        pygame.draw.rect(surface, (240, 240, 240), rect, border_radius=4)
        pygame.draw.rect(surface, (210, 45, 45), (rect.centerx - 4, rect.y + 5, 8, rect.height - 10))
        pygame.draw.rect(surface, (210, 45, 45), (rect.x + 5, rect.centery - 4, rect.width - 10, 8))
    from core.equipment import WEAPONS, ARMORS
    for (x, y), gear in room["equipment"].items():
        rect = pygame.Rect(x * TILE + 7, y * TILE + 7, TILE - 14, TILE - 14)
        pygame.draw.rect(surface, (105, 75, 145), rect, border_radius=5)
        _draw_item_icon(surface, gear["type"], rect.inflate(-5, -5), (245, 205, 90), gear.get("key"))
    for enemy in room["enemies"]:
        if not enemy.alive:
            continue
        color = ENEMY_COLORS[enemy.kind]
        rect = pygame.Rect(enemy.x * TILE + 6, enemy.y * TILE + 6, TILE - 12, TILE - 12)
        pygame.draw.rect(surface, color, rect, border_radius=8)
        bar = pygame.Rect(rect.x, rect.y - 7, rect.width, 5)
        pygame.draw.rect(surface, (70, 25, 25), bar)
        pygame.draw.rect(surface, (70, 220, 90), (bar.x, bar.y, int(bar.width * enemy.hp / enemy.max_hp), bar.height))

    door = pygame.Rect((COLS - 2) * TILE, (ROWS - 2) * TILE, TILE, TILE)
    door_color = theme["accent"] if room.get("is_secret") or room_number == ROOM_COUNT else DOOR_COLOR
    door_texture = _get_texture("door", room.get("biome", "cave"))
    if door_texture is not None:
        surface.blit(door_texture, door)
    else:
        pygame.draw.rect(surface, door_color, door.inflate(-14, -10), border_radius=6)

    p_rect = pygame.Rect(player.x * TILE + 6, player.y * TILE + 6, TILE - 12, TILE - 12)
    pygame.draw.rect(surface, player.body_color, p_rect, border_radius=9)
    _draw_character_eyes(surface, p_rect, player.eye_color, 4)

    panel_y = ROWS * TILE
    pygame.draw.rect(surface, (25, 25, 38), (0, panel_y, WIDTH, PANEL_HEIGHT))
    pygame.draw.rect(surface, (180, 55, 55), (18, panel_y + 14, 210, 18), border_radius=5)
    hp_width = int(210 * player.hp / player.max_hp) if player.max_hp else 0
    pygame.draw.rect(surface, (55, 200, 90), (18, panel_y + 14, hp_width, 18), border_radius=5)
    surface.blit(SMALL_FONT.render(f"HP: {player.hp}/{player.max_hp}", True, WHITE), (18, panel_y + 38))
    surface.blit(SMALL_FONT.render(f"Урон: {player.damage}   Монеты: {total_coins}/{EXIT_COST}", True, COIN_COLOR), (260, panel_y + 14))
    surface.blit(SMALL_FONT.render(f"Комната: {room_number}/{ROOM_COUNT}   I — инвентарь", True, WHITE), (690, panel_y + 14))
    surface.blit(SMALL_FONT.render("WASD/стрелки — ходьба | SPACE — атака | ESC — меню", True, (190, 190, 200)), (18, panel_y + 72))
    if message and pygame.time.get_ticks() - message_time < 1800:
        draw_text(surface, message, SMALL_FONT, WHITE, (WIDTH // 2, panel_y + 56))


def draw_inventory(surface, player, message="", message_time=0):
    surface.fill((24, 22, 34))
    draw_text(surface, "ИНВЕНТАРЬ", BIG_FONT, COIN_COLOR, (WIDTH // 2, 55))
    draw_text(surface, f"HP {player.hp}/{player.max_hp}     Урон {player.damage}     Защита {int(player.defense * 100)}%", FONT, WHITE, (WIDTH // 2, 105))
    medkit_count = player.inventory["items"].count("medkit")
    draw_text(surface, f"АПТЕЧКИ: {medkit_count}     H — использовать одну (+40 HP)", FONT,
              (120, 230, 140), (WIDTH // 2, 150))

    draw_text(surface, "ОРУЖИЕ — цифра для экипировки", FONT, (240, 200, 100), (WIDTH // 2, 195))
    y = 225
    for i, key in enumerate(player.inventory["weapons"][:9], 1):
        item = WEAPONS[key]
        equipped = " [НАДЕТО]" if key == player.weapon else ""
        draw_text(surface, f"{i}. {item['name']} — урон {item['damage']} ({item['rarity']}){equipped}",
                  SMALL_FONT, WHITE, (WIDTH // 2, y))
        y += 27

    y += 12
    draw_text(surface, "БРОНЯ — SHIFT + цифра для экипировки", FONT, (150, 200, 255), (WIDTH // 2, y))
    y += 32
    for i, key in enumerate(player.inventory["armors"][:9], 1):
        item = ARMORS[key]
        equipped = " [НАДЕТО]" if key == player.armor else ""
        draw_text(surface, f"{i}. {item['name']} — +{item['bonus_hp']} HP, защита {int(item['defense']*100)}%{equipped}",
                  SMALL_FONT, WHITE, (WIDTH // 2, y))
        y += 25

    if message and pygame.time.get_ticks() - message_time < 1800:
        draw_text(surface, message, SMALL_FONT, (255, 220, 130), (WIDTH // 2, HEIGHT - 62))
    draw_text(surface, "I или ESC — вернуться в игру", SMALL_FONT, COIN_COLOR, (WIDTH // 2, HEIGHT - 28))


def draw_end_screen(surface, won, coins):
    surface.fill((15, 40, 25) if won else (35, 15, 20))
    draw_text(surface, "ПОБЕДА!" if won else "ИГРА ОКОНЧЕНА", BIG_FONT, EXIT_COLOR if won else (255, 75, 75), (WIDTH // 2, HEIGHT // 2 - 55))
    draw_text(surface, f"Собрано монет: {coins}", FONT, COIN_COLOR, (WIDTH // 2, HEIGHT // 2 + 5))
    draw_text(surface, "ENTER — начать заново | ESC — меню", SMALL_FONT, WHITE, (WIDTH // 2, HEIGHT // 2 + 65))
