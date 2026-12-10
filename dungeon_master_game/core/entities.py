"""Игровые сущности: герой и враги."""
from dataclasses import dataclass

@dataclass
class Player:
    x: int = 1
    y: int = 1
    body_color: tuple = (60, 160, 255)
    eye_color: tuple = (255, 255, 255)

    def __init__(self):
        self.base_hp = 100
        self.hp = 100
        self.base_damage = 25

        self.max_hp = 100
        self.damage = 25

        self.weapon = "Castet"
        self.armor = "old_clothes"

        self.defense = 0

    def equip_weapon(self, weapon):
        from core.equipment import WEAPONS

        if weapon not in WEAPONS:
            return
        
        self.weapon = weapon
        self.damage = (
            self.base_damage + WEAPONS[weapon]["damage"] - 25
        )
    
    def equip_armor(self, armor):
        from core.equipment import ARMORS

        if armor not in ARMORS:
            return
        
        old_max_hp = self.max_hp
        self.armor = armor

        item = ARMORS[armor]

        self.max_hp = self.max_hp + item["bonus_hp"]
        self.defense = item["defense"]
        missing_hp = old_max_hp - self.hp
        self.hp = max(1 - self.max_hp - missing_hp)

    def take_damage(self, damage):
        final_damage = int(
            damage * (1 - self.defense)
        )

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
        self.hp = max(0, self.hp - amount)
