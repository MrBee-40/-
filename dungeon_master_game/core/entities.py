"""Игровые сущности: герой и враги."""
from dataclasses import dataclass

@dataclass
class Player:
    x: int = 1
    y: int = 1
    max_hp: int = 100
    hp: int = 100
    damage: int = 25
    body_color: tuple = (60, 160, 255)
    eye_color: tuple = (255, 255, 255)

    def heal(self, amount: int) -> None:
        self.hp = min(self.max_hp, self.hp + amount)

    def take_damage(self, amount: int) -> None:
        self.hp = max(0, self.hp - amount)

    def reset(self) -> None:
        self.x, self.y = 1, 1
        self.max_hp, self.hp, self.damage = 100, 100, 25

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
