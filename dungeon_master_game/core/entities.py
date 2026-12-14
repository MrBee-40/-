"""Игрок и враги."""
from dataclasses import dataclass
from core.equipment import WEAPONS, ARMORS


class Player:
    def __init__(self):
        self.body_color = (60, 160, 255)
        self.eye_color = (255, 255, 255)
        self.reset()

    def reset(self):
        self.x, self.y = 1, 1
        self.base_hp = 100
        self.hp = 100
        self.base_damage = 25
        self.weapon = "fists"
        self.armor = "old_clothes"
        self.inventory = {
            "weapons": ["fists"],
            "armors": ["old_clothes"],
            "items": []
        }
        self.recalculate_equipment()

    def recalculate_equipment(self):
        weapon = WEAPONS[self.weapon]
        armor = ARMORS[self.armor]
        old_max = getattr(self, "max_hp", 100)
        missing = max(0, old_max - getattr(self, "hp", 100))
        self.damage = weapon["damage"]
        self.max_hp = self.base_hp + armor["bonus_hp"]
        self.defense = armor["defense"]
        self.hp = max(0, min(self.max_hp, self.max_hp - missing))

    def heal(self, amount):
        old = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old

    def add_item(self, key):
        """Добавляет расходуемый предмет в инвентарь."""
        if key == "medkit":
            self.inventory["items"].append(key)

    def use_medkit(self, amount=40):
        """Использует одну аптечку. None — аптечек нет, 0 — HP уже полное."""
        if "medkit" not in self.inventory["items"]:
            return None
        if self.hp >= self.max_hp:
            return 0
        self.inventory["items"].remove("medkit")
        return self.heal(amount)

    def take_damage(self, damage):
        final_damage = max(1, int(damage * (1 - self.defense)))
        self.hp = max(0, self.hp - final_damage)
        return final_damage

    def add_weapon(self, key):
        if key in WEAPONS and key not in self.inventory["weapons"]:
            self.inventory["weapons"].append(key)

    def add_armor(self, key):
        if key in ARMORS and key not in self.inventory["armors"]:
            self.inventory["armors"].append(key)

    def equip_weapon(self, key):
        if key in self.inventory["weapons"]:
            self.weapon = key
            self.recalculate_equipment()
            return True
        return False

    def equip_armor(self, key):
        if key in self.inventory["armors"]:
            self.armor = key
            self.recalculate_equipment()
            return True
        return False


@dataclass
class Enemy:
    x: int
    y: int
    kind: str
    max_hp: int
    hp: int
    damage: int

    @property
    def alive(self):
        return self.hp > 0

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)
