"""JSON-сохранения текущего прохождения."""
import json
import os
from core.entities import Enemy

PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
SAVE_PATH = os.path.join(PROJECT_ROOT, "savegame.json")


def _enemy_to_data(enemy):
    return {
        "x": enemy.x, "y": enemy.y, "kind": enemy.kind,
        "max_hp": enemy.max_hp, "hp": enemy.hp, "damage": enemy.damage,
    }


def _enemy_from_data(data):
    return Enemy(
        int(data["x"]), int(data["y"]), data["kind"],
        int(data["max_hp"]), int(data["hp"]), int(data["damage"]),
    )


def _room_to_data(room):
    if room is None:
        return None
    return {
        "number": room.get("number", 0),
        "grid": room["grid"],
        "coins": [list(p) for p in room["coins"]],
        "traps": [list(p) for p in room["traps"]],
        "enemies": [_enemy_to_data(e) for e in room["enemies"]],
        "medkits": [list(p) for p in room["medkits"]],
        "equipment": [[x, y, item] for (x, y), item in room["equipment"].items()],
        "biome": room.get("biome", "cave"),
        "secret_entrance": list(room["secret_entrance"]) if room.get("secret_entrance") else None,
        "is_secret": room.get("is_secret", False),
        "secret_kind": room.get("secret_kind"),
        "original_coins": [list(p) for p in room.get("original_coins", set())],
        "original_traps": [list(p) for p in room.get("original_traps", set())],
        "original_medkits": [list(p) for p in room.get("original_medkits", set())],
        "original_equipment": [[x, y, item] for (x, y), item in room.get("original_equipment", {}).items()],
        "original_enemies": [_enemy_to_data(e) for e in room.get("original_enemies", [])],
    }


def _room_from_data(data):
    if data is None:
        return None
    return {
        "number": data["number"],
        "grid": data["grid"],
        "coins": {tuple(p) for p in data["coins"]},
        "traps": {tuple(p) for p in data["traps"]},
        "enemies": [_enemy_from_data(e) for e in data["enemies"]],
        "medkits": {tuple(p) for p in data["medkits"]},
        "equipment": {(x, y): item for x, y, item in data["equipment"]},
        "biome": data.get("biome", "cave"),
        "secret_entrance": tuple(data["secret_entrance"]) if data.get("secret_entrance") else None,
        "is_secret": data.get("is_secret", False),
        "secret_kind": data.get("secret_kind"),
        "original_coins": {tuple(p) for p in data.get("original_coins", [])},
        "original_traps": {tuple(p) for p in data.get("original_traps", [])},
        "original_medkits": {tuple(p) for p in data.get("original_medkits", [])},
        "original_equipment": {(x, y): item for x, y, item in data.get("original_equipment", [])},
        "original_enemies": [_enemy_from_data(e) for e in data.get("original_enemies", [])],
    }


def has_save():
    return os.path.isfile(SAVE_PATH)


def delete_save():
    try:
        os.remove(SAVE_PATH)
    except FileNotFoundError:
        pass


def save_game(state):
    """Записывает состояние игры в JSON; возвращает True при успехе."""
    try:
        player = state["player"]
        player_data = {}
        for key, value in player.__dict__.items():
            if key == "inventory":
                player_data[key] = value
            elif isinstance(value, tuple):
                player_data[key] = list(value)
            else:
                player_data[key] = value

        data = {
            "version": 1,
            "run_seed": state["run_seed"],
            "current_room": state["current_room"],
            "total_coins": state["total_coins"],
            "player": player_data,
            "rooms": [_room_to_data(room) for room in state["rooms"]],
            "secret_room": _room_to_data(state.get("secret_room")),
            "secret_return": state.get("secret_return"),
            "body_index": state["body_index"],
            "eye_index": state["eye_index"],
            "body_colors": [list(c) for c in state["body_colors"]],
            "eye_colors": [list(c) for c in state["eye_colors"]],
            "language": state["language"],
        }
        temp_path = SAVE_PATH + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, separators=(",", ":"))
        os.replace(temp_path, SAVE_PATH)
        return True
    except (OSError, TypeError, ValueError, KeyError):
        return False


def load_game():
    """Читает JSON и возвращает словарь состояния или None."""
    if not has_save():
        return None
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
        if data.get("version") != 1 or len(data.get("rooms", [])) != 50:
            return None
        data["rooms"] = [_room_from_data(room) for room in data["rooms"]]
        data["secret_room"] = _room_from_data(data.get("secret_room"))
        data["secret_return"] = tuple(data["secret_return"]) if data.get("secret_return") else None
        for key in ("body_colors", "eye_colors"):
            data[key] = [tuple(c) for c in data[key]]
        for key in ("body_color", "eye_color"):
            if key in data["player"]:
                data["player"][key] = tuple(data["player"][key])
        return data
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        return None
