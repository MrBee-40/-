"""Игровые сущности: герой и враги."""
from dataclasses import dataclass


@dataclass
class Player:
    x: int = 1
    y: int = 1
    body_color: tuple = (60, 160, 255)
    eye_color: tuple = (255, 255, 255)

    def __init__(self):
        # Позиция и внешний вид нужны уже при первом показе главного меню.
        self.x = 1
        self.y = 1
        self.body_color = (60, 160, 255)
        self.eye_color = (255, 255, 255)

        self.base_hp = 100
        self.hp = 100
        self.base_damage = 25
        self.max_hp = 100
        self.damage = 25
        self.weapon = "Castet"
        self.armor = "old_clothes"
        self.defense = 0.0

    def reset(self):
        """Возвращает характеристики и позицию к начальным значениям."""
        self.x = 1
        self.y = 1
        self.base_hp = 100
        self.hp = 100
        self.base_damage = 25
        self.max_hp = 100
        self.damage = 25
        self.weapon = "Castet"
        self.armor = "old_clothes"
        self.defense = 0.0
        # Цвета не сбрасываем: настройки внешнего вида сохраняются.

    def heal(self, amount):
        """Восстанавливает здоровье, не превышая максимальное."""
        amount = max(0, int(amount))
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old_hp

    def equip_weapon(self, weapon):
        from core.equipment import WEAPONS

        if weapon not in WEAPONS:
            return False
        self.weapon = weapon
        self.damage = self.base_damage + WEAPONS[weapon]["damage"] - 25
        return True

    def equip_armor(self, armor):
        from core.equipment import ARMORS

        if armor not in ARMORS:
            return False

        # Сохраняем уже потерянное количество HP при смене брони.
        missing_hp = max(0, self.max_hp - self.hp)
        item = ARMORS[armor]
        self.armor = armor
        self.max_hp = self.base_hp + item["bonus_hp"]
        self.defense = max(0.0, min(1.0, item["defense"]))
        self.hp = max(0, self.max_hp - missing_hp)
        return True

    def take_damage(self, damage):
        damage = max(0, int(damage))
        final_damage = int(damage * (1 - self.defense))
        self.hp = max(0, self.hp - final_damage)


@dataclass
class Enemy:
    x: int
    y: int
    kind: str
    max_hp: int
    hp: int
    damage: int

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, amount: int) -> None:
        self.hp = max(0, self.hp - max(0, int(amount)))
