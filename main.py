"""Запуск: python main.py"""
import sys
import random
from collections import deque
import pygame
from settings import *
from core.entities import Player
from core.rooms import generate_rooms, choose_secret_room
from core.ui import draw_menu, draw_game, draw_end_screen, draw_inventory
from core.audio import SoundBank
from core.equipment import WEAPONS, ARMORS
from core.save_system import save_game, load_game, has_save, delete_save

run_seed = random.randrange(1, 10**9)
rooms = generate_rooms(run_seed)
player = Player()
sounds = SoundBank()
current_room = 0
total_coins = 0
game_state = "menu"  # menu/settings/customize/playing/inventory/defeat/victory
language = "ru"
message = ""
message_time = 0
last_move = 0
move_delay = 115
body_colors = [(60, 160, 255), (60, 220, 100), (255, 220, 40), (180, 80, 230), (255, 170, 40), (240, 240, 240)]
eye_colors = [(255, 255, 255), (220, 60, 60), (0, 0, 0), (255, 100, 150)]
body_index = eye_index = 0
secret_room = None
secret_return = None


def say(text):
    global message, message_time
    message = text
    message_time = pygame.time.get_ticks()


def active_room():
    return secret_room if secret_room is not None else rooms[current_room]


def save_current_game():
    """Сохраняет прохождение только во время активной игры."""
    if game_state not in ("playing", "inventory"):
        return False
    return save_game({
        "player": player, "run_seed": run_seed, "current_room": current_room,
        "total_coins": total_coins, "rooms": rooms, "secret_room": secret_room,
        "secret_return": secret_return, "body_index": body_index, "eye_index": eye_index,
        "body_colors": body_colors, "eye_colors": eye_colors, "language": language,
    })


def continue_game():
    """Восстанавливает последнее сохранённое прохождение."""
    global rooms, run_seed, current_room, total_coins, secret_room, secret_return
    global body_index, eye_index, body_colors, eye_colors, language, game_state
    data = load_game()
    if data is None:
        say("Сохранение не найдено или повреждено.")
        return False
    player.__dict__.update(data["player"])
    rooms = data["rooms"]
    run_seed = data["run_seed"]
    current_room = data["current_room"]
    total_coins = data["total_coins"]
    secret_room = data["secret_room"]
    secret_return = data["secret_return"]
    body_index, eye_index = data["body_index"], data["eye_index"]
    body_colors, eye_colors = data["body_colors"], data["eye_colors"]
    language = data["language"]
    game_state = "playing"
    say("Игра загружена. Продолжай приключение!")
    return True


def reset_game():
    global current_room, total_coins, game_state, message, secret_room, secret_return, run_seed, rooms
    delete_save()
    player.reset()
    current_room = 0
    total_coins = 0
    secret_room = None
    secret_return = None
    # Новый seed создаёт другую карту и другие координаты всех объектов.
    run_seed = random.randrange(1, 10**9)
    rooms = generate_rooms(run_seed)
    game_state = "playing"
    message = ""
    save_current_game()  # Сразу создаём начальное сохранение нового прохождения.


def damage_player(amount):
    global game_state
    player.take_damage(amount)
    sounds.play("hit")
    if player.hp <= 0:
        game_state = "defeat"
        delete_save()


def enemy_turn():
    """Один ход врагов: сначала каждый враг делает шаг, затем все соседние атакуют."""
    room = active_room()
    occupied = {(e.x, e.y) for e in room["enemies"] if e.alive}

    # Фаза 1. Враги, которые ещё не рядом, пытаются приблизиться на одну клетку.
    for enemy in room["enemies"]:
        if not enemy.alive or game_state not in ("playing", "inventory"):
            continue
        distance = abs(enemy.x - player.x) + abs(enemy.y - player.y)
        if distance <= 1:
            continue

        start, target = (enemy.x, enemy.y), (player.x, player.y)
        queue, previous = deque([start]), {start: None}
        while queue and target not in previous:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (x + dx, y + dy)
                if nxt in previous or not (0 <= nxt[0] < COLS and 0 <= nxt[1] < ROWS):
                    continue
                if room["grid"][nxt[1]][nxt[0]] == 1 or (nxt in occupied and nxt != start) or nxt in room["traps"]:
                    continue
                previous[nxt] = (x, y)
                queue.append(nxt)

        if target in previous:
            step = target
            while previous[step] != start and previous[step] is not None:
                step = previous[step]
            if previous.get(step) == start and step != target:
                occupied.discard(start)
                enemy.x, enemy.y = step
                occupied.add(step)

    # Фаза 2. После движения каждый враг рядом с игроком наносит урон.
    # Поэтому враг, который подошёл вплотную этим ходом, атакует сразу.
    for enemy in room["enemies"]:
        if not enemy.alive or game_state not in ("playing", "inventory"):
            continue
        distance = abs(enemy.x - player.x) + abs(enemy.y - player.y)
        if distance == 1:
            damage_player(enemy.damage)
            say(f"Враг наносит {enemy.damage} урона!")
            if game_state not in ("playing", "inventory"):
                break


def collect_equipment(gear):
    key = gear.get("key")
    if gear["type"] == "weapon" and key in WEAPONS:
        player.add_weapon(key)
        player.equip_weapon(key)
        say(f"Оружие: {WEAPONS[key]['name']}")
    elif gear["type"] == "armor" and key in ARMORS:
        player.add_armor(key)
        player.equip_armor(key)
        say(f"Броня: {ARMORS[key]['name']}")
    sounds.play("pickup")


def move_player(dx, dy):
    global current_room, total_coins, game_state, secret_room, secret_return
    room = active_room()
    nx, ny = player.x + dx, player.y + dy
    if not (0 <= nx < COLS and 0 <= ny < ROWS) or room["grid"][ny][nx] == 1:
        return False
    if any(e.alive and (e.x, e.y) == (nx, ny) for e in room["enemies"]):
        say("Враг преграждает путь. Нажми SPACE рядом с ним!")
        # Попытка пройти в занятую врагом клетку тоже считается ходом.
        enemy_turn()
        return True
    player.x, player.y = nx, ny
    sounds.play("step")
    pos = (nx, ny)

    if not room.get("is_secret") and room.get("secret_entrance") == pos:
        secret_return = (current_room, player.x - dx, player.y - dy)
        secret_room = choose_secret_room(run_seed + current_room * 991)
        player.x, player.y = 1, 1
        say("Ты нашёл секретный проход!")
        sounds.play("door")
        return True

    if pos in room["coins"]:
        room["coins"].remove(pos)
        total_coins += 1
        sounds.play("coin")
        say("+1 МОНЕТА!")
    if pos in room["medkits"]:
        room["medkits"].remove(pos)
        player.add_item("medkit")
        sounds.play("pickup")
        say("Аптечка добавлена в инвентарь. Нажми I, затем H.")
    if pos in room["equipment"]:
        gear = room["equipment"].pop(pos)
        collect_equipment(gear)
    if pos in room["traps"]:
        room["traps"].remove(pos)
        sounds.play("trap")
        damage_player(10 + current_room // 10 * 5)
        say("Ловушка! Получен урон.")
    if game_state != "playing":
        return True

    if pos == (COLS - 2, ROWS - 2):
        sounds.play("door")
        if room.get("is_secret"):
            secret_room = None
            if secret_return:
                current_room, player.x, player.y = secret_return
            secret_return = None
            say("Ты вернулся в основное подземелье.")
            return True
        if current_room < ROOM_COUNT - 1:
            current_room += 1
            player.x, player.y = 1, 1
            say(f"Комната {current_room + 1}")
        elif total_coins >= EXIT_COST:
            game_state = "victory"
            delete_save()
            return True
        else:
            say(f"Для выхода нужно ещё {EXIT_COST - total_coins} монет")
    enemy_turn()
    return True


def attack_enemy():
    room = active_room()
    targets = [e for e in room["enemies"] if e.alive and abs(e.x - player.x) + abs(e.y - player.y) == 1]
    if not targets:
        say("Рядом нет врага")
        # Даже неудачная попытка атаки расходует ход.
        enemy_turn()
        return
    target = min(targets, key=lambda e: e.hp)
    target.take_damage(player.damage)
    sounds.play("enemy_hit")
    if target.alive:
        say(f"Урон {player.damage}. У врага осталось {target.hp} HP")
    else:
        sounds.play("enemy_down")
        say("Враг побеждён!")
    enemy_turn()


def to_surface_pos(pos, scale_x, scale_y):
    return int(pos[0] / scale_x), int(pos[1] / scale_y)


def get_menu_rects(state):
    x = WIDTH // 2 - 190
    if state == "menu":
        if has_save():
            keys = ("play", "continue", "settings", "exit")
        else:
            keys = ("play", "settings", "exit")
        first_y = HEIGHT // 2 - (len(keys) - 1) * 34
        ys = tuple(first_y + i * 68 for i in range(len(keys)))
    elif state == "settings":
        ys, keys = (HEIGHT // 2 - 45, HEIGHT // 2 + 30, HEIGHT // 2 + 105), ("language", "customize", "back")
    elif state == "customize":
        ys, keys = (HEIGHT // 2 - 10, HEIGHT // 2 + 62, HEIGHT // 2 + 134), ("body", "eyes", "back")
    else:
        return {}
    return {key: pygame.Rect(x, y, 380, 56) for key, y in zip(keys, ys)}


running = True
while running:
    CLOCK.tick(FPS)
    scale_x, scale_y = SCREEN_WIDTH / WIDTH, SCREEN_HEIGHT / HEIGHT
    mouse_pos = to_surface_pos(pygame.mouse.get_pos(), scale_x, scale_y)
    button_rects = get_menu_rects(game_state)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            save_current_game()
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if game_state == "settings":
                    game_state = "menu"
                elif game_state == "customize":
                    game_state = "settings"
                elif game_state == "inventory":
                    game_state = "playing"
                elif game_state == "playing":
                    save_current_game()
                    game_state = "menu"
                else:
                    running = False
            elif game_state in ("defeat", "victory"):
                if event.key == pygame.K_RETURN:
                    reset_game()
            elif game_state == "playing":
                if event.key == pygame.K_i:
                    game_state = "inventory"
                elif event.key == pygame.K_SPACE:
                    attack_enemy()
                    save_current_game()
                else:
                    keys = {
                        pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
                        pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
                        pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
                        pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
                    }
                    if event.key in keys:
                        now = pygame.time.get_ticks()
                        if now - last_move >= move_delay:
                            if move_player(*keys[event.key]):
                                last_move = now
                                save_current_game()
            elif game_state == "inventory":
                if event.key == pygame.K_i:
                    game_state = "playing"
                elif event.key == pygame.K_h:
                    restored = player.use_medkit(40)
                    if restored is None:
                        say("В инвентаре нет аптечек.")
                    elif restored == 0:
                        say("Здоровье уже полностью восстановлено.")
                    else:
                        sounds.play("heal")
                        # Использование аптечки расходует ход: враги тоже действуют.
                        enemy_turn()
                        if game_state != "defeat":
                            say(f"Аптечка использована: +{restored} HP. Враги сделали ход.")
                        save_current_game()
                elif pygame.K_1 <= event.key <= pygame.K_9:
                    index = event.key - pygame.K_1
                    if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                        if index < len(player.inventory["armors"]):
                            player.equip_armor(player.inventory["armors"][index])
                            save_current_game()
                    elif index < len(player.inventory["weapons"]):
                        player.equip_weapon(player.inventory["weapons"][index])
                        save_current_game()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = to_surface_pos(event.pos, scale_x, scale_y)
            if game_state == "menu":
                if button_rects.get("play") and button_rects["play"].collidepoint(pos):
                    reset_game()
                elif button_rects.get("continue") and button_rects["continue"].collidepoint(pos):
                    continue_game()
                elif button_rects.get("settings") and button_rects["settings"].collidepoint(pos):
                    game_state = "settings"
                elif button_rects.get("exit") and button_rects["exit"].collidepoint(pos):
                    running = False
            elif game_state == "settings":
                if button_rects.get("language") and button_rects["language"].collidepoint(pos):
                    language = "en" if language == "ru" else "ru"
                elif button_rects.get("customize") and button_rects["customize"].collidepoint(pos):
                    game_state = "customize"
                elif button_rects.get("back") and button_rects["back"].collidepoint(pos):
                    game_state = "menu"
            elif game_state == "customize":
                if button_rects.get("body") and button_rects["body"].collidepoint(pos):
                    body_index = (body_index + 1) % len(body_colors)
                    player.body_color = body_colors[body_index]
                elif button_rects.get("eyes") and button_rects["eyes"].collidepoint(pos):
                    eye_index = (eye_index + 1) % len(eye_colors)
                    player.eye_color = eye_colors[eye_index]
                elif button_rects.get("back") and button_rects["back"].collidepoint(pos):
                    game_state = "settings"

    if game_state == "menu":
        draw_menu(GAME_SURFACE, mouse_pos, "menu", language, player, has_save())
    elif game_state == "settings":
        draw_menu(GAME_SURFACE, mouse_pos, "settings", language, player)
    elif game_state == "customize":
        draw_menu(GAME_SURFACE, mouse_pos, "customize", language, player)
    elif game_state == "playing":
        room = active_room()
        draw_game(GAME_SURFACE, room, player, current_room + 1, total_coins, message, message_time)
    elif game_state == "inventory":
        draw_inventory(GAME_SURFACE, player, message, message_time)
    elif game_state == "defeat":
        draw_end_screen(GAME_SURFACE, False, total_coins)
    elif game_state == "victory":
        draw_end_screen(GAME_SURFACE, True, total_coins)

    scaled = pygame.transform.smoothscale(GAME_SURFACE, (SCREEN_WIDTH, SCREEN_HEIGHT))
    SCREEN.blit(scaled, (0, 0))
    pygame.display.flip()

pygame.quit()
sys.exit()
