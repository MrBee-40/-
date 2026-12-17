"""Каталог экипировки. damage — итоговый урон оружия."""
WEAPONS = {
    "fists": {"name": "Кастет", "damage": 25, "rarity": "Стандартное", "icon": "fists"},
    "copper_sword": {"name": "Медный меч", "damage": 35, "rarity": "Обычное", "icon": "sword"},
    "dagger": {"name": "Кинжал", "damage": 40, "rarity": "Обычное", "icon": "dagger"},
    "iron_sword": {"name": "Железный меч", "damage": 55, "rarity": "Необычное", "icon": "sword"},
    "whip": {"name": "Хлыст", "damage": 60, "rarity": "Необычное", "icon": "whip"},
    "steel_sword": {"name": "Стальной меч", "damage": 75, "rarity": "Редкое", "icon": "sword"},
    "spear": {"name": "Копьё", "damage": 85, "rarity": "Редкое", "icon": "spear"},
    "gold_sword": {"name": "Золотой меч", "damage": 110, "rarity": "Эпическое", "icon": "sword"},
    "galaxy_sword": {"name": "Меч галактики", "damage": 150, "rarity": "Легендарное", "icon": "sword"},
}

ARMORS = {
    "old_clothes": {"name": "Старая одежда", "bonus_hp": 0, "defense": 0.00, "rarity": "Стандартное", "icon": "shirt"},
    "leather_armor": {"name": "Кожаная броня", "bonus_hp": 20, "defense": 0.10, "rarity": "Обычное", "icon": "armor"},
    "iron_armor": {"name": "Железная броня", "bonus_hp": 40, "defense": 0.20, "rarity": "Необычное", "icon": "armor"},
    "steel_armor": {"name": "Стальная броня", "bonus_hp": 70, "defense": 0.30, "rarity": "Редкое", "icon": "armor"},
    "gold_armor": {"name": "Золотая броня", "bonus_hp": 100, "defense": 0.40, "rarity": "Эпическое", "icon": "armor"},
    "galaxy_armor": {"name": "Броня галактики", "bonus_hp": 150, "defense": 0.50, "rarity": "Легендарное", "icon": "armor"},
}

# Типы лута для комнат и секретных комнат.
