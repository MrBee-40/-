"""Создание 50 комнат. Карты создаются один раз и остаются неизменными."""
import random
from settings import COLS, ROWS, ROOM_COUNT
from core.entities import Enemy


def _make_maze(rng):
    grid = [[1 for _ in range(COLS)] for _ in range(ROWS)]
    start = (1, 1)
    grid[1][1] = 0
    stack = [start]
    visited = {start}
    directions = [(2, 0), (-2, 0), (0, 2), (0, -2)]
    while stack:
        x, y = stack[-1]
        options = []
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 1 <= nx < COLS - 1 and 1 <= ny < ROWS - 1 and (nx, ny) not in visited:
                options.append((nx, ny, dx, dy))
        if not options:
            stack.pop()
            continue
        nx, ny, dx, dy = rng.choice(options)
        grid[y + dy // 2][x + dx // 2] = 0
        grid[ny][nx] = 0
        visited.add((nx, ny))
        stack.append((nx, ny))

    exit_pos = (COLS - 2, ROWS - 2)
    grid[exit_pos[1]][exit_pos[0]] = 0
    x, y = exit_pos
    while x > COLS - 4:
        grid[y][x - 1] = 0
        x -= 1
    while y > ROWS - 4:
        grid[y - 1][x] = 0
        y -= 1
    return grid


def _reachable_floor(grid):
    seen = {(1, 1)}
    stack = [(1, 1)]
    while stack:
        x, y = stack.pop()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < COLS and 0 <= ny < ROWS and grid[ny][nx] == 0 and (nx, ny) not in seen:
                seen.add((nx, ny))
                stack.append((nx, ny))
    return [p for p in seen if p not in ((1, 1), (COLS - 2, ROWS - 2))]


def generate_rooms():
    rooms = []
    for number in range(1, ROOM_COUNT + 1):
        rng = random.Random(8700 + number * 137)
        grid = _make_maze(rng)
        free = _reachable_floor(grid)
        rng.shuffle(free)

        coin_count = max(1, 5 - (number - 1) // 10)
        coins = set(free[:coin_count])
        free = [p for p in free if p not in coins]

        trap_count = min(15, 2 + number // 4)
        traps = set(free[:trap_count])
        free = [p for p in free if p not in traps]

        enemy_count = min(5, 1 + (number - 1) // 10)
        if number <= 16:
            kind, hp, damage = "weak", 50, 25
        elif number <= 33:
            kind, hp, damage = "normal", 100, 50
        else:
            kind, hp, damage = "strong", 250, 100

        enemies = []
        for pos in free[:enemy_count]:
            enemies.append(Enemy(pos[0], pos[1], kind, hp, hp, damage))
        free = [p for p in free if p not in {(e.x, e.y) for e in enemies}]

        medkit_count = 1 if number <= 20 else (1 if number % 3 == 0 else 0)
        medkits = set(free[:medkit_count])
        free = [p for p in free if p not in medkits]

        equipment = {}
        if number % 5 == 0 and free:
            pos = free.pop(0)
            if number % 10 == 0:
                equipment[pos] = {"name": "Усиленная броня", "hp": 40, "damage": 0}
            else:
                equipment[pos] = {"name": "Улучшенное оружие", "hp": 0, "damage": 10}

        rooms.append({
            "number": number,
            "grid": grid,
            "coins": coins,
            "traps": traps,
            "enemies": enemies,
            "medkits": medkits,
            "equipment": equipment,
            "original_coins": set(coins),
            "original_traps": set(traps),
            "original_medkits": set(medkits),
            "original_equipment": dict(equipment),
            "original_enemies": [Enemy(e.x, e.y, e.kind, e.max_hp, e.max_hp, e.damage) for e in enemies],
        })
    return rooms
