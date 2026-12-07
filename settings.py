"""Общие настройки игры и полноэкранного окна."""
import pygame

pygame.init()
pygame.display.set_caption("Подземелье сокровищ")
SCREEN = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
SCREEN_WIDTH, SCREEN_HEIGHT = SCREEN.get_size()

FPS = 60
TILE = max(36, min(64, SCREEN_HEIGHT // 18))
PANEL_HEIGHT = max(100, int(SCREEN_HEIGHT * 0.13))
COLS = max(25, SCREEN_WIDTH // TILE)
ROWS = max(17, (SCREEN_HEIGHT - PANEL_HEIGHT) // TILE)
WIDTH = COLS * TILE
HEIGHT = ROWS * TILE + PANEL_HEIGHT

BG = (20, 20, 29)
WALL = (65, 65, 85)
FLOOR = (35, 35, 48)
WHITE = (245, 245, 250)
COIN_COLOR = (255, 205, 40)
TRAP_COLOR = (210, 50, 50)
SAFE_TRAP = (90, 65, 65)
DOOR_COLOR = (140, 90, 45)
EXIT_COLOR = (40, 200, 100)
PLAYER_DEFAULT = (60, 160, 255)
EYE_DEFAULT = (255, 255, 255)
ENEMY_COLORS = {"weak": (120, 210, 100), "normal": (235, 145, 55), "strong": (190, 65, 75)}
EXIT_COST = 60
ROOM_COUNT = 50
FONT = pygame.font.SysFont("arial", max(20, TILE // 2), bold=True)
SMALL_FONT = pygame.font.SysFont("arial", max(15, TILE // 3), bold=True)
BIG_FONT = pygame.font.SysFont("arial", max(34, TILE), bold=True)
CLOCK = pygame.time.Clock()
GAME_SURFACE = pygame.Surface((WIDTH, HEIGHT))
