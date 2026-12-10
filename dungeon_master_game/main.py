"""Точка входа. Запуск: python main.py"""
import sys
from collections import deque
import pygame
from settings import *
from core.entities import Player
from core.rooms import generate_rooms
from core.ui import draw_menu, draw_game, draw_end_screen
from core.audio import SoundBank

rooms = generate_rooms()
player = Player()
sounds = SoundBank()
current_room = 0
total_coins = 0
game_state = "menu"  # menu / settings / customize / playing / defeat / victory
language = "ru"
message = ""
message_time = 0
last_move = 0
move_delay = 115
body_colors = [(60, 160, 255), (60, 220, 100), (255, 220, 40), (180, 80, 230), (255, 170, 40), (240, 240, 240)]
eye_colors = [(255, 255, 255), (220, 60, 60), (0, 0, 0), (255, 100, 150)]
body_index = eye_index = 0


def say(text):
    global message, message_time
    message = text
    message_time = pygame.time.get_ticks()


def reset_game():
    global current_room, total_coins, game_state, message
    player.reset()
    current_room = 0
    total_coins = 0
    for room in rooms:
        room["coins"] = set(room["original_coins"])
        room["traps"] = set(room["original_traps"])
        room["medkits"] = set(room["original_medkits"])
        room["equipment"] = dict(room["original_equipment"])
        room["enemies"] = [type(e)(e.x, e.y, e.kind, e.max_hp, e.max_hp, e.damage) for e in room["original_enemies"]]
    game_state = "playing"
    message = ""


def damage_player(amount):
    global game_state
    player.take_damage(amount)
    sounds.play("hit")
    if player.hp <= 0:
        game_state = "defeat"


def enemy_turn():
    """Каждый враг делает один ход: атакует рядом или ищет путь к герою."""
    global game_state
    room = rooms[current_room]
    occupied = {(e.x, e.y) for e in room["enemies"] if e.alive}
    for enemy in room["enemies"]:
        if not enemy.alive or game_state != "playing":
            continue
        distance = abs(enemy.x - player.x) + abs(enemy.y - player.y)
        if distance == 1:
            damage_player(enemy.damage)
            say(f"Враг наносит {enemy.damage} урона!")
            continue

        start = (enemy.x, enemy.y)
        target = (player.x, player.y)
        queue = deque([start])
        previous = {start: None}
        found = False
        while queue:
            x, y = queue.popleft()
            if (x, y) == target:
                found = True
                break
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nxt = (x + dx, y + dy)
                if nxt in previous or not (0 <= nxt[0] < COLS and 0 <= nxt[1] < ROWS):
                    continue
                if room["grid"][nxt[1]][nxt[0]] == 1 or (nxt in occupied and nxt != start) or nxt in room["traps"]:
                    continue
                previous[nxt] = (x, y)
                queue.append(nxt)
        if found:
            step = target
            while previous[step] != start and previous[step] is not None:
                step = previous[step]
            if previous.get(step) == start and step != target:
                occupied.discard(start)
                enemy.x, enemy.y = step
                occupied.add(step)
            elif abs(enemy.x - player.x) + abs(enemy.y - player.y) == 1:
                damage_player(enemy.damage)
                say(f"Враг наносит {enemy.damage} урона!")


def move_player(dx, dy):
    global current_room, total_coins, game_state
    nx, ny = player.x + dx, player.y + dy
    room = rooms[current_room]
    if not (0 <= nx < COLS and 0 <= ny < ROWS) or room["grid"][ny][nx] == 1:
        return False
    if any(e.alive and (e.x, e.y) == (nx, ny) for e in room["enemies"]):
        say("Враг преграждает путь. Нажми SPACE рядом с ним!")
        return False
    player.x, player.y = nx, ny
    sounds.play("step")
    pos = (nx, ny)
    if pos in room["coins"]:
        room["coins"].remove(pos)
        total_coins += 1
        sounds.play("coin")
        say("+1 МОНЕТА!")
    if pos in room["medkits"]:
        room["medkits"].remove(pos)
        old_hp = player.hp
        player.heal(40)
        sounds.play("heal")
        say(f"Аптечка: +{player.hp - old_hp} HP")
    if pos in room["equipment"]:
        gear = room["equipment"].pop(pos)
        player.max_hp += gear["hp"]
        player.hp = min(player.max_hp, player.hp + gear["hp"])
        player.damage += gear["damage"]
        sounds.play("pickup")
        say(f"Подобрано: {gear['name']}!")
    if pos in room["traps"]:
        room["traps"].remove(pos)
        sounds.play("trap")
        damage_player(20 + current_room // 10 * 5)
        say("Ловушка! Получен урон.")
    if game_state != "playing":
        return True
    if (nx, ny) == (COLS - 2, ROWS - 2):
        sounds.play("door")
        if current_room < ROOM_COUNT - 1:
            current_room += 1
            player.x, player.y = 1, 1
            say(f"Комната {current_room + 1}")
        elif total_coins >= EXIT_COST:
            game_state = "victory"
            return True
        else:
            say(f"Для выхода нужно ещё {EXIT_COST - total_coins} монет")
    enemy_turn()
    return True


def attack_enemy():
    room = rooms[current_room]
    targets = [e for e in room["enemies"] if e.alive and abs(e.x - player.x) + abs(e.y - player.y) == 1]
    if not targets:
        say("Рядом нет врага")
        return
    target = min(targets, key=lambda e: e.hp)
    target.take_damage(player.damage)
    sounds.play("enemy_hit")
    if target.alive:
        say(f"Ты нанёс {player.damage} урона. У врага {target.hp} HP")
    else:
        sounds.play("enemy_down")
        say("Враг побеждён!")
    enemy_turn()


def to_surface_pos(pos, scale_x, scale_y, offset_x, offset_y):
    return (int((pos[0] - offset_x) / scale_x), int((pos[1] - offset_y) / scale_y))


def get_menu_rects(state):
    x = WIDTH // 2 - 190
    if state == "menu":
        ys, keys = (HEIGHT // 2, HEIGHT // 2 + 76, HEIGHT // 2 + 152), ("play", "settings", "exit")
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
    mouse_pos = to_surface_pos(pygame.mouse.get_pos(), scale_x, scale_y, 0, 0)
    button_rects = get_menu_rects(game_state)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if game_state == "settings":
                    game_state = "menu"
                elif game_state == "customize":
                    game_state = "settings"
                elif game_state == "playing":
                    game_state = "menu"
                else:
                    running = False
            elif game_state in ("defeat", "victory"):
                if event.key == pygame.K_RETURN:
                    reset_game()
            elif game_state == "playing":
                if event.key == pygame.K_SPACE:
                    attack_enemy()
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
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = to_surface_pos(event.pos, scale_x, scale_y, 0, 0)
            if game_state == "menu":
                if button_rects.get("play") and button_rects["play"].collidepoint(pos):
                    reset_game()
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
        draw_menu(GAME_SURFACE, mouse_pos, "menu", language, player)
    elif game_state == "settings":
        draw_menu(GAME_SURFACE, mouse_pos, "settings", language, player)
    elif game_state == "customize":
        draw_menu(GAME_SURFACE, mouse_pos, "customize", language, player)
    elif game_state == "playing":
        draw_game(GAME_SURFACE, rooms[current_room], player, current_room + 1, total_coins, message, message_time)
    elif game_state == "defeat":
        draw_end_screen(GAME_SURFACE, False, total_coins)
    elif game_state == "victory":
        draw_end_screen(GAME_SURFACE, True, total_coins)

    scaled = pygame.transform.smoothscale(GAME_SURFACE, (SCREEN_WIDTH, SCREEN_HEIGHT))
    SCREEN.blit(scaled, (0, 0))
    pygame.display.flip()

pygame.quit()
sys.exit()
