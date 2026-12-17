СВОИ ТЕКСТУРЫ ДЛЯ ПОДЗЕМЕЛЬЯ

Положи PNG-файлы в эту папку assets/textures/. Рекомендуемый размер — 48x48 или 64x64 пикселя. Игра автоматически масштабирует изображение под размер клетки.

ОБЩИЕ ТЕКСТУРЫ (используются во всех биомах, если нет специальной):
  wall.png                 — стена
  floor.png                — пол
  secret_entrance.png      — вход в секретную комнату
  door.png                 — дверь / выход из комнаты

ТЕКСТУРЫ ДЛЯ ОТДЕЛЬНЫХ БИОМОВ (имеют приоритет над общими):
  cave_wall.png, cave_floor.png, cave_secret_entrance.png, cave_door.png
  ruins_wall.png, ruins_floor.png, ruins_secret_entrance.png, ruins_door.png
  fungus_wall.png, fungus_floor.png, fungus_secret_entrance.png, fungus_door.png
  ice_wall.png, ice_floor.png, ice_secret_entrance.png, ice_door.png
  core_wall.png, core_floor.png, core_secret_entrance.png, core_door.png
  gold_wall.png, gold_floor.png, gold_secret_entrance.png, gold_door.png
  secret_wall.png, secret_floor.png, secret_secret_entrance.png, secret_door.png

Если, например, есть cave_wall.png, он используется вместо wall.png в пещерах. Если текстуры конкретного биома нет, игра пробует общую. Если нет ни одной, используются стандартные цвета и рисунки игры.

СТЕНА И ПОЛ: квадратная картинка, полностью заполняющая клетку.
ВХОД И ДВЕРЬ: лучше рисовать объект по центру изображения; прозрачный фон PNG поддерживается.

Имена должны быть написаны точно, маленькими латинскими буквами. После замены PNG перезапусти игру, чтобы она загрузила новые картинки.
