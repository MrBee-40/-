"""Генерация основных и секретных комнат со случайным расположением объектов."""
import random
from settings import COLS, ROWS, ROOM_COUNT
from core.entities import Enemy

BIOMES = [
    (1, 10, "cave"),
    (11, 20, "ruins"),
    (21, 30, "fungus"),
    (31, 40, "ice"),
    (41, 49, "core"),
    (50, 50, "gold"),
]


def biome_for(number):
    for first, last, biome in BIOMES:
        if first <= number <= last:
            return biome
    return "cave"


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
    ex, ey = COLS - 2, ROWS - 2
    grid[ey][ex] = 0
    x, y = ex, ey
    while x > COLS - 4:
        grid[y][x - 1] = 0
        x -= 1
    while y > ROWS - 4:
        grid[y - 1][x] = 0
        y -= 1
    return grid


def _make_open_room():
    """Создаёт просторную секретную комнату без лабиринта."""
    grid = [[1 for _ in range(COLS)] for _ in range(ROWS)]
    for y in range(1, ROWS - 1):
        for x in range(1, COLS - 1):
            grid[y][x] = 0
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


def _secret_entrance(grid, rng):
    # Секретный проход маскируется под стену, но клетка проходима.
    candidates = []
    for y in range(2, ROWS - 2):
        for x in range(2, COLS - 2):
            if grid[y][x] == 1:
                near_floor = any(
                    0 <= x + dx < COLS and 0 <= y + dy < ROWS
                    and grid[y + dy][x + dx] == 0
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                )
                if near_floor:
                    candidates.append((x, y))
    if not candidates:
        return None
    pos = rng.choice(candidates)
    grid[pos[1]][pos[0]] = 0
    return pos


def _make_secret_room(kind, seed):
    rng = random.Random(seed)
    # В секретных комнатах нет лабиринта: это открытый зал с выходом.
    grid = _make_open_room()
    floor = _reachable_floor(grid)
    rng.shuffle(floor)
    enemies, traps, medkits, equipment = [], set(), set(), {}
    coins = set()
    if kind == 1:  # Частая: 3 монеты и свободный выход.
        coins = set(floor[:3])
    elif kind == 2:  # Редкое оружие ИЛИ железная броня.
        if rng.random() < 0.5:
            equipment[floor[0]] = {"type": "weapon", "key": rng.choice(["steel_sword", "spear"])}
        else:
            equipment[floor[0]] = {"type": "armor", "key": "iron_armor"}
    elif kind == 3:  # Все доступные клетки заполнены монетами.
        coins = set(floor)
    elif kind == 4:  # Очень редкая: аптечки и легендарное снаряжение.
        medkits = set(floor[:min(8, len(floor))])
        equipment[floor[-1]] = {"type": "weapon", "key": "galaxy_sword"}
        equipment[floor[-2]] = {"type": "armor", "key": "galaxy_armor"}
    else:  # Пятая секретная комната: сундук с эпическим комплектом.
        equipment[floor[0]] = {"type": "weapon", "key": "gold_sword"}
        equipment[floor[1]] = {"type": "armor", "key": "gold_armor"}
        coins = set(floor[2:5])
    return {
        "number": 0, "grid": grid, "coins": coins, "traps": traps,
        "enemies": enemies, "medkits": medkits, "equipment": equipment,
        "biome": "secret", "secret_kind": kind, "is_secret": True,
        "original_coins": set(coins), "original_traps": set(),
        "original_medkits": set(medkits), "original_equipment": dict(equipment),
        "original_enemies": [],
    }


def _secret_room_schedule(rng):
    """Выбирает номера секреток с интервалом 10–15 комнат для текущего запуска."""
    scheduled = set()
    room_number = rng.randint(10, 15)
    while room_number < ROOM_COUNT:
        scheduled.add(room_number)
        room_number += rng.randint(10, 15)
    return scheduled


def generate_rooms(seed=None):
    """Создаёт новый набор комнат. seed меняется при каждом новом запуске игры."""
    master_rng = random.Random(seed)
    rooms = []
    secret_room_numbers = _secret_room_schedule(master_rng)
    for number in range(1, ROOM_COUNT + 1):
        # Каждая комната получает собственный случайный генератор.
        rng = random.Random(master_rng.randrange(1, 10**12))
        grid = _make_maze(rng)
        biome = biome_for(number)
        free = _reachable_floor(grid)
        rng.shuffle(free)

        # Золотая финальная комната безопасная и без врагов/ловушек.
        if number == 50:
            coin_count, trap_count, enemy_count, medkit_count = 0, 0, 0, 0
        else:
            coin_count = max(1, 5 - (number - 1) // 10)
            trap_count = min(18, 2 + number // 3)
            enemy_count = min(6, 1 + (number - 1) // 9)
            medkit_count = 1 if number <= 20 or number % 3 == 0 else 0

        coins = set(free[:coin_count])
        free = [p for p in free if p not in coins]
        traps = set(free[:trap_count])
        free = [p for p in free if p not in traps]

        if number <= 16:
            kind, hp, damage = "weak", 50, 25
        elif number <= 33:
            kind, hp, damage = "normal", 100, 50
        else:
            kind, hp, damage = "strong", 250, 100

        enemies = []
        for pos in free[:enemy_count]:
            enemies.append(Enemy(pos[0], pos[1], kind, hp, hp, damage))
        occupied = {(e.x, e.y) for e in enemies}
        free = [p for p in free if p not in occupied]

        medkits = set(free[:medkit_count])
        free = [p for p in free if p not in medkits]

        equipment = {}
        if number % 5 == 0 and number < 50 and free:
            pos = free.pop(0)
            if number <= 20:
                equipment[pos] = {"type": "weapon", "key": "iron_sword"}
            elif number <= 35:
                equipment[pos] = {"type": "armor", "key": "steel_armor"}
            else:
                equipment[pos] = {"type": "weapon", "key": "gold_sword"}

        entrance = _secret_entrance(grid, rng) if number in secret_room_numbers else None
        room = {
            "number": number, "grid": grid, "coins": coins, "traps": traps,
            "enemies": enemies, "medkits": medkits, "equipment": equipment,
            "biome": biome, "secret_entrance": entrance, "is_secret": False,
            "original_coins": set(coins), "original_traps": set(traps),
            "original_medkits": set(medkits), "original_equipment": dict(equipment),
            "original_enemies": [Enemy(e.x, e.y, e.kind, e.max_hp, e.max_hp, e.damage) for e in enemies],
        }
        rooms.append(room)
    return rooms


def choose_secret_room(seed):
    # Вероятности: 70%, 20%, 8%, 1%, 1%.
    roll = random.Random(seed).random()
    if roll < 0.70:
        kind = 1
    elif roll < 0.90:
        kind = 2
    elif roll < 0.98:
        kind = 3
    elif roll < 0.99:
        kind = 4
    else:
        kind = 5
    return _make_secret_room(kind, seed + 50000)
