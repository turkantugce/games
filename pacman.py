import pygame
import random
import math
import json
import os

pygame.init()

# Sabitler
WIDTH, HEIGHT = 560, 760
TILE_SIZE = 20
FPS = 60

# Orijinal Pac-Man Renkleri
BLACK = (0, 0, 0)
BLUE = (33, 33, 255)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
PINK = (255, 184, 255)
CYAN = (0, 255, 255)
ORANGE = (255, 184, 82)
GREEN = (0, 255, 0)
PURPLE = (180, 0, 255)
DARK_BLUE = (0, 0, 100)
LIGHT_GRAY = (180, 180, 180)
GOLD = (255, 215, 0)

# Ghost renkleri
GHOST_RED = (255, 0, 0)
GHOST_PINK = (255, 184, 255)
GHOST_CYAN = (0, 255, 255)
GHOST_ORANGE = (255, 184, 82)
GHOST_BLUE = (33, 33, 255)

# Kayıt dosyası
SAVE_FILE = "pacman_save.json"

# Arcade font stili
try:
    FONT_LARGE = pygame.font.SysFont("couriernew", 64, bold=True)
    FONT_MEDIUM = pygame.font.SysFont("couriernew", 32, bold=True)
    FONT_SMALL = pygame.font.SysFont("couriernew", 20, bold=True)
    FONT_TINY = pygame.font.SysFont("couriernew", 16, bold=True)  # Yeni küçük font
except:
    FONT_LARGE = pygame.font.Font(None, 64)
    FONT_MEDIUM = pygame.font.Font(None, 32)
    FONT_SMALL = pygame.font.Font(None, 20)
    FONT_TINY = pygame.font.Font(None, 16)

# 20 farklı labirent (ilk 10'u kolay, son 10'u orta/zor)
MAZES = [
    # KOLAY SEVİYELER (1-10)
    
    # Seviye 1 - Çok Basit
    [
        "############################",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........GGGG............#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#............P.............#",
        "############################",
    ],
    # Seviye 2 - Basit Koridor
    [
        "############################",
        "#..........................#",
        "#....#######..#######.....#",
        "#..........................#",
        "#....#.....#..#.....#.....#",
        "#....#######..#######.....#",
        "#..........................#",
        "#....#######..#######.....#",
        "#..........................#",
        "#....#.....#..#.....#.....#",
        "#....#######..#######.....#",
        "#..........GGGG............#",
        "#....#######..#######.....#",
        "#....#.....#..#.....#.....#",
        "#..........................#",
        "#....#######..#######.....#",
        "#..........................#",
        "#....#######..#######.....#",
        "#....#.....#..#.....#.....#",
        "#..........................#",
        "#............P.............#",
        "############################",
    ],
    # Seviye 3 - Açık Alan
    [
        "############################",
        "#..........................#",
        "#...........####...........#",
        "#.........##....##.........#",
        "#........#........#........#",
        "#.......#..........#.......#",
        "#......#............#......#",
        "#.....#..............#.....#",
        "#....#................#....#",
        "#...#..................#...#",
        "#..#....................#..#",
        "#..........GGGG............#",
        "#..#....................#..#",
        "#...#..................#...#",
        "#....#................#....#",
        "#.....#..............#.....#",
        "#......#............#......#",
        "#.......#..........#.......#",
        "#........#........#........#",
        "#.........##....##.........#",
        "#............P.............#",
        "############################",
    ],
    # Seviye 4 - Düz Labirent
    [
        "############################",
        "#..........................#",
        "#.#######################..#",
        "#..........................#",
        "#..#######################.#",
        "#..........................#",
        "#.#######################..#",
        "#..........................#",
        "#..#######################.#",
        "#..........................#",
        "#######......GGGG......#####",
        "#..........................#",
        "#..#######################.#",
        "#..........................#",
        "#.#######################..#",
        "#..........................#",
        "#..#######################.#",
        "#..........................#",
        "#.#######################..#",
        "#..........................#",
        "#............P.............#",
        "############################",
    ],
    # Seviye 5 - Kare Desen
    [
        "############################",
        "#..........................#",
        "#..####..####..####..####..#",
        "#..#..#..#..#..#..#..#..#..#",
        "#..#..#..#..#..#..#..#..#..#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..#..#..#..#..#..#..#..#..#",
        "#..#..#..#..#..#..#..#..#..#",
        "#..####..##GGGG##..####..#.#",
        "#..........................#",
        "#..........................#",
        "#..#..#..#..#..#..#..#..#..#",
        "#..#..#..#..#..#..#..#..#..#",
        "#..####..####..####..####..#",
        "#..........................#",
        "#..####..####..####..####..#",
        "#..#..#..#..#..#..#..#..#..#",
        "#..#..#..#..#..#..#..#..#..#",
        "#............P.............#",
        "############################",
    ],
    # Seviye 6 - Geniş Koridorlar
    [
        "############################",
        "#..........................#",
        "#....##################....#",
        "#....#................#....#",
        "#....#....#######.....#....#",
        "#....#....#.....#.....#....#",
        "#....#..........#.....#....#",
        "#....#....#######.....#....#",
        "#....#....................#",
        "#....#################.....#",
        "#..........GGGG............#",
        "#....##################....#",
        "#....#................#....#",
        "#....#....#######.....#....#",
        "#....#..........#.....#....#",
        "#....#....#.....#.....#....#",
        "#....#....#######.....#....#",
        "#....#....................#",
        "#....#################.....#",
        "#..........................#",
        "#............P.............#",
        "############################",
    ],
    # Seviye 7 - Çapraz Yollar
    [
        "############################",
        "#..........................#",
        "#...#......#......#......#.#",
        "#...#......#......#......#.#",
        "#...#......#......#......#.#",
        "#..........................#",
        "#......#......#......#.....#",
        "#......#......#......#.....#",
        "#......#......#......#.....#",
        "#..........................#",
        "#...#......#..GGGG.#.......#",
        "#..........................#",
        "#......#......#......#.....#",
        "#......#......#......#.....#",
        "#......#......#......#.....#",
        "#..........................#",
        "#...#......#......#......#.#",
        "#...#......#......#......#.#",
        "#...#......#......#......#.#",
        "#..........................#",
        "#............P.............#",
        "############################",
    ],
    # Seviye 8 - Daire
    [
        "############################",
        "#..........................#",
        "#...........######.........#",
        "#.........##......##.......#",
        "#........#..........#......#",
        "#.......#............#.....#",
        "#......#..............#....#",
        "#.....#................#...#",
        "#....#..................#..#",
        "#...#....................#.#",
        "#..#.....................#.#",
        "#..#.......GGGG..........#.#",
        "#..#.....................#.#",
        "#...#....................#.#",
        "#....#..................#..#",
        "#.....#................#...#",
        "#......#..............#....#",
        "#.......#............#.....#",
        "#........#..........#......#",
        "#.........##......##.......#",
        "#............P.............#",
        "############################",
    ],
    # Seviye 9 - Basit Bloklar
    [
        "############################",
        "#..........................#",
        "#.##.#####################.#",
        "#.#..#.....................#",
        "#.#..#.###################.#",
        "#.#..#...................#.#",
        "#.#..#.###################.#",
        "#.#..#.#.......G........##.#",
        "#.#..#.#.##############.##.#",
        "#.#..#.#.#.....G......#.##.#",
        "#.#..#.#.#.##########.#.##.#",
        "#.#..#.#.#.#...G....#.#.##.#",
        "#.#..#.#.#.#.######.#.#.##.#",
        "#.#..#.#.#.#.#.G..#.#.#.##.#",
        "#.#..#.#.#.#.####.#.#.#.##.#",
        "#.#..#.#.#.#......#.#.#.##.#",
        "#.#..#.#.#.########.#.#.##.#",
        "#.#..#.#.#..........#.#.##.#",
        "#.#..#.#.############.#.##.#",
        "#.#..#.#..............#.##.#",
        "#.#..#.################.##.#",
        "#.#..#..................##.#",
        "#.####.##################..#",
        "#.....P....................#",
        "############################",
    ],

    # Seviye 10 - Geçiş
    [
        "############################",
        "#..........................#",
        "#..######################..#",
        "#..#....................#..#",
        "#..#..##############....#..#",
        "#..#..#............#....#..#",
        "#..#..#..######....#....#..#",
        "#..#..#..#GGGG#....#....#..#",
        "#..#..#.......#....#....#..#",
        "#..#..#..   ###....#....#..#",
        "#..#..#............#....#..#",
        "#..#..############ #....#..#",
        "#..#....................#..#",
        "#..# ####################..#",
        "#..........................#",
        "#..######..## ###..######..#",
        "#..#....#..#....#..#....#..#",
        "#..#....#..#....#..#.... ..#",
        "#..#....#..#....#..#....#..#",
        "#..## ###..######..######..#",
        "#............P.............#",
        "############################",
    ],
    
    # ORTA/ZOR SEVİYELER (11-20)
    # Seviye 11 - Klasik
    [
        "############################",
        "#............##............#",
        "#.####.#####.##.#####.####.#",
        "#.####.#####.##.#####.####.#",
        "#..........................#",
        "#.####.##.########.##.####.#",
        "#......##....##....##......#",
        "######.#####....#####.######",
        "     ..##          ##.#     ",
        "######.##.##....##.##.######",
        "      ....#.GGGG.#....      ",
        "######.##.##...###.##.######",
        "     #.##          ##..     ",
        "######.##.########.##.######",
        "#............##............#",
        "#.####.#####.##.#####.####.#",
        "#...##.......P.......##....#",
        "###.##.##.########.##.##.###",
        "#......##....##....##......#",
        "#.##########.##.##########.#",
        "#..........................#",
        "############################",
    ],
    # Seviye 12 - Açık labirent
    [
        "############################",
        "#..........................#",
        "#.####.##########.####.###.#",
        "#.####..........#......#...#",
        "#......########.#.####.###.#",
        "######.#......#.#.#........#",
        "#......#.####.#.#.#.########",
        "#.######.#....#.#.#........#",
        "#.#......#.##.#.#.########.#",
        "#.#.######.##...#..........#",
        "#.#........#GGGG#.########.#",
        "#.#.######.##..##..........#",
        "#.#......#.######.########.#",
        "#.######.#........#........#",
        "#........#.######.#.########",
        "######.###.#......#........#",
        "#......#...#.######.########",
        "#.####.###.#..............##",
        "#.####.....#.#########.#####",
        "#..........#..........P....#",
        "#..........................#",
        "############################",
    ],
    # Seviye 13 - Simetrik
    [
        "############################",
        "#............##............#",
        "#.####.####..##..####.####.#",
        "#.####.####..##..####.####.#",
        "#..........................#",
        "#.##.########..########.##.#",
        "#.##....................##.#",
        "#.####.##.########.##.####.#",
        "####...##....##....##...####",
        "   #.####.########.####.#   ",
        "    .........GGGG.......#   ",
        "   #.####.########.####.#   ",
        "####...##....##....##...####",
        "#.####.##.########.##.####.#",
        "#.##....................##.#",
        "#.##.########..########.##.#",
        "#..........................#",
        "#.####.####..##..####.####.#",
        "#.####.####..##..####.####.#",
        "#............##.........P..#",
        "#..........................#",
        "############################",
    ],
    # Seviye 14 - Koridorlar
    [
        "############################",
        "#..........................#",
        "#.#.#.#.#.#.#.#.#.#.#.#.#.#",
        "#..........................#",
        "##.##.##.##.##.##.##.##.##.#",
        "#..........................#",
        "#.#.#.#.#.#.#.#.#.#.#.#.#.#",
        "#..........................#",
        "##.##.##.##.##.##.##.##.##.#",
        "#..........................#",
        "#.#.#.#.##..GG..##.#.#.#.#.#",
        "#...........GG.............#",
        "##.##.##.##.##.##.##.##.##.#",
        "#..........................#",
        "#.#.#.#.#.#.#.#.#.#.#.#.#.#",
        "#..........................#",
        "##.##.##.##.##.##.##.##.##.#",
        "#..........................#",
        "#.#.#.#.#.#.#.#.#.#.#.#.#.#",
        "#..........................#",
        "#..........P...............#",
        "############################",
    ],
    # Seviye 15 - Açık alan
    [
        "############################",
        "#..........................#",
        "#.####.####.##.####.####.#.#",
        "#.####.####.##.####.####.#.#",
        "#..........................#",
        "#.####.##.########.##.####.#",
        "#..........................#",
        "#.##.##################.##.#",
        "#.##....................####",
        "#.##.####.########.####.##.#",
        "#.##.####.##.GG.##.####.##.#",
        "#.##.####.##.GG.##.####.##.#",
        "#.##....................##.#",
        "#.##.#######....#######.##.#",
        "#..........................#",
        "#.####.##.########.##.####.#",
        "#..........................#",
        "#.####.####.##.####.####.#.#",
        "#.####.####.##.####.####.#.#",
        "#..........................#",
        "#..........P...............#",
        "############################",
    ],
    # Seviye 16 - Kutular
    [
        "############################",
        "#..........................#",
        "#.#######.########.#####.#.#",
        "#.#.....#.#......#.#.....#.#",
        "#.#.###.#.#.####.#.#.###.#.#",
        "#.#.###.#.#.####.#.#.###.#.#",
        "#.#.....#.#......#.#.....#.#",
        "#.##.####.#.######.#######.#",
        "#..........................#",
        "####.####.########.####.####",
        "   #.......GGGG........     ",
        "####.####.########.####.####",
        "#..........................#",
        "#.#.#####.########.#######.#",
        "#.#.....#.#......#.#.....#.#",
        "#.#.###.#.#.####.#.#.###.#.#",
        "#.#.###.#.#.####.#.#.###.#.#",
        "#.#.....#.#......#.#.......#",
        "#.#######.#.######.#######.#",
        "#..........................#",
        "#..........P...............#",
        "############################",
    ],
    # Seviye 17 - Çapraz yollar
    [
        "############################",
        "#..........................#",
        "#.##.##.##.####.##.##.##.#.#",
        "#....##....####....##....#.#",
        "###.####.########.####.###.#",
        "#..........................#",
        "#.########.####.########.#.#",
        "#..........####..........#.#",
        "#.##.###.########.###.##.#.#",
        "#.##.###..........###.##.#.#",
        "#.##.....##GGGG##.....##.#.#",
        "#.##.###..........###.##.#.#",
        "#.##.###.########.###.##.#.#",
        "#..........####..........#.#",
        "#.########.####.########.#.#",
        "#..........................#",
        "###.####.########.####.###.#",
        "#....##....####....##....#.#",
        "#.##.##.##.####.##.##.##.#.#",
        "#..........................#",
        "#..........P...............#",
        "############################",
    ],
    # Seviye 18 - Spiral
    [
        "############################",
        "#..........................#",
        "#.########################.#",
        "#.#......................#.#",
        "#.#.####################.#.#",
        "#.#.#..................#.#.#",
        "#.#.#.################.#.#.#",
        "#.#.#.#..............#.#.#.#",
        "#.#.#.#.############.#.#.#.#",
        "#.#.#.#.#..........#.#.#.#.#",
        "#.#.#.#.#.# .GG. #.#.#.#.#.#",
        "#.#.#.#.#.# .GG. #.#.#.#.#.#",
        "#.#.#.#.#..........#.#.#.#.#",
        "#.#.#.#.###..#######.#.#.#.#",
        "#.#.#.#..............#.#.#.#",
        "#.#.#.#####..#########.#.#.#",
        "#.#.#..................#.#.#",
        "#.#.#######..###########.#.#",
        "#.#......................#.#",
        "#.#########..#############.#",
        "#..........P...............#",
        "############################",
    ],
    # Seviye 19 - Çoklu odalar
    [
        "############################",
        "#...........##.............#",
        "#.#######.#.##.#.#######.#.#",
        "#.#.....#.#.##.#.#.....#.#.#",
        "#.#.###.#.#....#.#.###.#.#.#",
        "#.#.###.#.######.#.###.#.#.#",
        "#.#.....#........#.....#.#.#",
        "#.#.....#.######.#.....#.#.#",
        "#...........##.............#",
        "########.##.##.##.##########",
        "       ....GGGG.......      ",
        "########.##.##.##.##########",
        "#...........##.............#",
        "#.........######.........#.#",
        "#.#.....#........#.....#.#.#",
        "#.#.###.#.######.#.###.#.#.#",
        "#.#.###.#.#....#.#.###.#.#.#",
        "#.#.....#.#.##.#.#.....#.#.#",
        "#.#######.#.##.#.#######.#.#",
        "#...........##.............#",
        "#..........P...............#",
        "############################",
    ],
    # Seviye 20 - Final Boss
    [
        "############################",
        "#..........................#",
        "#.#.#.#.#.#.#.#.#.#.#.#.#.#",
        "#..........................#",
        "##.##.##.##.##.##.##.##.##.#",
        "#..........................#",
        "#.####.####.##.####.####.#.#",
        "#..........................#",
        "#.##.##.##.####.##.##.##.#.#",
        "#..........................#",
        "####.####.##.GG.##.####.####",
        "#............GG............#",
        "#.##.##.##.####.##.##.##.#.#",
        "#..........................#",
        "#.####.####.##.####.####.#.#",
        "#..........................#",
        "##.##.##.##.##.##.##.##.##.#",
        "#..........................#",
        "#.#.#.#.#.#.#.#.#.#.#.#.#.#",
        "#..........................#",
        "#..........P...............#",
        "############################",
    ]
]

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
        
    def draw(self, screen, font):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 3)
        
        text_surface = font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
        
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)
        
    def update_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)

class Pacman:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.direction = (0, 0)
        self.next_direction = (0, 0)
        self.speed = 2
        self.mouth_open = 0
        self.lives = 3
        
    def update(self, maze):
        # Yön değiştirmeyi dene
        next_x = self.x + self.next_direction[0] * self.speed
        next_y = self.y + self.next_direction[1] * self.speed
        
        if not self.check_collision(next_x, next_y, maze):
            self.direction = self.next_direction
            
        # Hareket et
        new_x = self.x + self.direction[0] * self.speed
        new_y = self.y + self.direction[1] * self.speed
        
        if not self.check_collision(new_x, new_y, maze):
            self.x = new_x
            self.y = new_y
            
        # Ağız animasyonu
        self.mouth_open = (self.mouth_open + 0.2) % (math.pi * 2)
        
        # Ekran sarma
        if self.x < 0:
            self.x = WIDTH
        elif self.x > WIDTH:
            self.x = 0
            
    def check_collision(self, x, y, maze):
        corners = [
            (x - 8, y - 8), (x + 8, y - 8),
            (x - 8, y + 8), (x + 8, y + 8)
        ]
        
        for cx, cy in corners:
            tile_x = int(cx // TILE_SIZE)
            tile_y = int(cy // TILE_SIZE)
            
            if 0 <= tile_y < len(maze) and 0 <= tile_x < len(maze[0]):
                if maze[tile_y][tile_x] == '#':
                    return True
        return False
        
    def draw(self, screen):
        angle = abs(math.sin(self.mouth_open)) * 0.5
        start_angle = angle
        end_angle = 2 * math.pi - angle
        
        if self.direction == (1, 0):
            start_angle = angle
            end_angle = 2 * math.pi - angle
        elif self.direction == (-1, 0):
            start_angle = math.pi + angle
            end_angle = math.pi - angle
        elif self.direction == (0, -1):
            start_angle = 1.5 * math.pi + angle
            end_angle = 1.5 * math.pi - angle
        elif self.direction == (0, 1):
            start_angle = 0.5 * math.pi + angle
            end_angle = 0.5 * math.pi - angle
        
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), 10)
        
        if angle > 0.1:
            points = [(int(self.x), int(self.y))]
            for a in [start_angle, end_angle]:
                points.append((
                    int(self.x + 10 * math.cos(a)),
                    int(self.y + 10 * math.sin(a))
                ))
            pygame.draw.polygon(screen, BLACK, points)
        
        if self.direction != (0, 0):
            eye_x = self.x - 3 if self.direction[0] < 0 else self.x + 3
            eye_y = self.y - 3 if self.direction[1] < 0 else self.y + 3 if self.direction[1] > 0 else self.y - 3
            pygame.draw.circle(screen, BLACK, (int(eye_x), int(eye_y)), 2)

class Ghost:
    def __init__(self, x, y, color, personality):
        self.start_x = x
        self.start_y = y
        self.x = x
        self.y = y
        self.color = color
        self.personality = personality
        self.direction = (1, 0)
        self.speed = 1.5
        self.frightened = False
        self.frightened_timer = 0
        self.move_timer = 0
        self.stuck_timer = 0
        self.last_position = (x, y)
        
    def update(self, pacman, maze):
        if self.frightened:
            self.frightened_timer -= 1
            if self.frightened_timer <= 0:
                self.frightened = False
                self.speed = 1.5
        
        # Sıkışıp kaldığını kontrol et
        if (int(self.x), int(self.y)) == (int(self.last_position[0]), int(self.last_position[1])):
            self.stuck_timer += 1
        else:
            self.stuck_timer = 0
        self.last_position = (self.x, self.y)
        
        # Sıkışıp kalırsa yön değiştir
        if self.stuck_timer > 20:
            self.choose_new_direction(maze, pacman, force_change=True)
            self.stuck_timer = 0
        
        self.move_timer += 1
        if self.move_timer < 8:
            new_x = self.x + self.direction[0] * self.speed
            new_y = self.y + self.direction[1] * self.speed
            if not self.check_collision(new_x, new_y, maze):
                self.x = new_x
                self.y = new_y
            else:
                self.stuck_timer = 20
            return
            
        self.move_timer = 0
        self.choose_new_direction(maze, pacman)
        
        new_x = self.x + self.direction[0] * self.speed
        new_y = self.y + self.direction[1] * self.speed
        
        if not self.check_collision(new_x, new_y, maze):
            self.x = new_x
            self.y = new_y
        else:
            self.stuck_timer = 20
    
    def choose_new_direction(self, maze, pacman, force_change=False):
        if self.frightened:
            target_x = self.x - (pacman.x - self.x) * 2
            target_y = self.y - (pacman.y - self.y) * 2
        elif self.personality == 'chase':
            target_x = pacman.x
            target_y = pacman.y
        elif self.personality == 'ambush':
            if pacman.direction != (0, 0):
                target_x = pacman.x + pacman.direction[0] * 80
                target_y = pacman.y + pacman.direction[1] * 80
            else:
                target_x = pacman.x
                target_y = pacman.y
        elif self.personality == 'patrol':
            dist = math.dist((self.x, self.y), (pacman.x, pacman.y))
            if dist > 150:
                target_x = pacman.x
                target_y = pacman.y
            else:
                target_x = self.x - (pacman.x - self.x)
                target_y = self.y - (pacman.y - self.y)
        else:
            if random.random() < 0.3:
                target_x = pacman.x
                target_y = pacman.y
            else:
                target_x = self.x + random.randint(-100, 100)
                target_y = self.y + random.randint(-100, 100)
        
        possible_directions = []
        for direction in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            if not force_change and direction == (-self.direction[0], -self.direction[1]):
                if random.random() > 0.05:
                    continue
            
            test_x = self.x + direction[0] * self.speed * 10
            test_y = self.y + direction[1] * self.speed * 10
            
            if not self.check_collision(test_x, test_y, maze):
                future_x = self.x + direction[0] * 20
                future_y = self.y + direction[1] * 20
                distance = math.dist((future_x, future_y), (target_x, target_y))
                possible_directions.append((direction, distance))
        
        if not possible_directions:
            for direction in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                test_x = self.x + direction[0] * self.speed * 5
                test_y = self.y + direction[1] * self.speed * 5
                if not self.check_collision(test_x, test_y, maze):
                    possible_directions.append((direction, 0))
        
        if possible_directions:
            if not self.frightened and random.random() > 0.15:
                if self.frightened:
                    best_direction = max(possible_directions, key=lambda x: x[1])[0]
                else:
                    best_direction = min(possible_directions, key=lambda x: x[1])[0]
                self.direction = best_direction
            else:
                self.direction = random.choice(possible_directions)[0]
        
    def check_collision(self, x, y, maze):
        corners = [
            (x - 8, y - 8), (x + 8, y - 8),
            (x - 8, y + 8), (x + 8, y + 8)
        ]
        
        for cx, cy in corners:
            tile_x = int(cx // TILE_SIZE)
            tile_y = int(cy // TILE_SIZE)
            
            if 0 <= tile_y < len(maze) and 0 <= tile_x < len(maze[0]):
                if maze[tile_y][tile_x] == '#':
                    return True
        return False
        
    def reset(self):
        self.x = self.start_x
        self.y = self.start_y
        self.frightened = False
        self.direction = (1, 0)
        
    def draw(self, screen):
        color = GHOST_BLUE if self.frightened else self.color
        
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), 10)
        pygame.draw.rect(screen, color, (int(self.x) - 10, int(self.y), 20, 10))
        
        for i in range(4):
            offset = i * 5 - 7
            pygame.draw.circle(screen, color, (int(self.x) + offset, int(self.y) + 10), 3)
        
        if not self.frightened:
            pygame.draw.circle(screen, WHITE, (int(self.x) - 4, int(self.y) - 2), 3)
            pygame.draw.circle(screen, WHITE, (int(self.x) + 4, int(self.y) - 2), 3)
            
            eye_dir_x, eye_dir_y = self.direction
            pygame.draw.circle(screen, BLUE, (int(self.x) - 4 + eye_dir_x * 2, int(self.y) - 2 + eye_dir_y * 2), 2)
            pygame.draw.circle(screen, BLUE, (int(self.x) + 4 + eye_dir_x * 2, int(self.y) - 2 + eye_dir_y * 2), 2)
        else:
            pygame.draw.circle(screen, WHITE, (int(self.x) - 3, int(self.y) - 2), 2)
            pygame.draw.circle(screen, WHITE, (int(self.x) + 3, int(self.y) - 2), 2)

class SaveManager:
    def __init__(self):
        self.save_data = {}
        self.load_save()
        
    def load_save(self):
        try:
            if os.path.exists(SAVE_FILE):
                with open(SAVE_FILE, 'r') as f:
                    self.save_data = json.load(f)
            else:
                self.save_data = {}
        except:
            self.save_data = {}
            
    def save_game(self, username, max_level):
        # max_level burada "en yüksek unlocked seviye" olmalı (1-based)
        self.save_data[username] = max_level
        try:
            with open(SAVE_FILE, 'w') as f:
                json.dump(self.save_data, f)
        except:
            pass
            
    def get_max_level(self, username):
        return self.save_data.get(username, 20)
        
    def get_all_users(self):
        return list(self.save_data.keys())

class MainMenu:
    def __init__(self, screen, save_manager):
        self.screen = screen
        self.save_manager = save_manager
        self.font_large = FONT_LARGE
        self.font_medium = FONT_MEDIUM
        self.font_small = FONT_SMALL
        self.username = ""
        self.selected_user = None
        self.menu_state = "main"
        # Başlangıçta kayıtlı kullanıcının açtığı en yüksek seviye (varsayılan 1)
        self.available_levels = self.save_manager.get_max_level(self.username)
        
    def draw(self):
        self.screen.fill(BLACK)
        
        if self.menu_state == "main":
            self.draw_main_menu()
        elif self.menu_state == "user_select":
            self.draw_user_select()
        elif self.menu_state == "level_select":
            self.draw_level_select()
            
        pygame.display.flip()
        
    def draw_main_menu(self):
        title = self.font_large.render("PAC-MAN", True, YELLOW)
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))
        
        subtitle = self.font_small.render("20 LEVEL ADVENTURE", True, WHITE)
        self.screen.blit(subtitle, (WIDTH//2 - subtitle.get_width()//2, 160))
        
        panel_rect = pygame.Rect(WIDTH//2 - 200, 220, 400, 140)
        pygame.draw.rect(self.screen, BLUE, panel_rect)
        pygame.draw.rect(self.screen, CYAN, panel_rect, 4)
        
        username_label = self.font_small.render("USERNAME:", True, WHITE)
        self.screen.blit(username_label, (WIDTH//2 - 180, 240))
        
        input_rect = pygame.Rect(WIDTH//2 - 180, 280, 360, 50)
        pygame.draw.rect(self.screen, BLACK, input_rect)
        pygame.draw.rect(self.screen, YELLOW, input_rect, 3)
        
        username_text = self.font_medium.render(self.username + "_", True, YELLOW)
        self.screen.blit(username_text, (WIDTH//2 - 170, 290))
        
        users_btn = Button(WIDTH//2 - 180, 390, 360, 60, "SAVED USERS", PURPLE, (200, 50, 255))
        start_btn_color = GREEN if self.username.strip() else (40, 40, 40)
        start_btn_hover = (50, 255, 50) if self.username.strip() else (40, 40, 40)
        start_btn = Button(WIDTH//2 - 180, 470, 360, 60, "START GAME", start_btn_color, start_btn_hover)
        
        mouse_pos = pygame.mouse.get_pos()
        users_btn.update_hover(mouse_pos)
        start_btn.update_hover(mouse_pos)
        
        users_btn.draw(self.screen, self.font_medium)
        start_btn.draw(self.screen, self.font_medium)
        
        controls_rect = pygame.Rect(40, 570, WIDTH - 80, 150)
        pygame.draw.rect(self.screen, BLUE, controls_rect)
        pygame.draw.rect(self.screen, ORANGE, controls_rect, 3)
        
        controls_title = self.font_medium.render("CONTROLS", True, ORANGE)
        self.screen.blit(controls_title, (60, 585))
        
        controls = [
            "ARROWS - MOVE",
            "SPACE - SELECT",
            "ESC - EXIT"
        ]
        
        for i, text in enumerate(controls):
            control_text = self.font_small.render(text, True, WHITE)
            self.screen.blit(control_text, (60, 630 + i * 30))
            
        self.users_btn = users_btn
        self.start_btn = start_btn
            
    def draw_user_select(self):
        title = self.font_large.render("SELECT USER", True, CYAN)
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
        
        users = self.save_manager.get_all_users()
        
        if not users:
            no_users_panel = pygame.Rect(WIDTH//2 - 200, 180, 400, 100)
            pygame.draw.rect(self.screen, BLUE, no_users_panel)
            pygame.draw.rect(self.screen, RED, no_users_panel, 4)
            
            no_users = self.font_medium.render("NO SAVED USERS", True, WHITE)
            self.screen.blit(no_users, (WIDTH//2 - no_users.get_width()//2, 215))
        else:
            for i, user in enumerate(users):
                y_pos = 160 + i * 70
                is_selected = user == self.selected_user
                
                user_rect = pygame.Rect(WIDTH//2 - 220, y_pos, 440, 60)
                color = GOLD if is_selected else BLUE
                border_color = YELLOW if is_selected else CYAN
                
                pygame.draw.rect(self.screen, color, user_rect)
                pygame.draw.rect(self.screen, border_color, user_rect, 4)
                
                user_text = self.font_medium.render(f"{user}", True, BLACK if is_selected else WHITE)
                self.screen.blit(user_text, (WIDTH//2 - 200, y_pos + 15))
                
                level_badge = self.font_small.render(f"LV {self.save_manager.get_max_level(user)}", True, BLACK if is_selected else GREEN)
                self.screen.blit(level_badge, (WIDTH//2 + 120, y_pos + 20))
        
        back_btn = Button(WIDTH//2 - 220, 600, 200, 60, "BACK", RED, (255, 80, 80))
        select_btn_color = GREEN if self.selected_user else (40, 40, 40)
        select_btn = Button(WIDTH//2 + 20, 600, 200, 60, "SELECT", select_btn_color, (50, 255, 50) if self.selected_user else (40, 40, 40))
        
        mouse_pos = pygame.mouse.get_pos()
        back_btn.update_hover(mouse_pos)
        select_btn.update_hover(mouse_pos)
        
        back_btn.draw(self.screen, self.font_medium)
        select_btn.draw(self.screen, self.font_medium)
        
        self.back_btn = back_btn
        self.select_btn = select_btn
        
    def draw_level_select(self):
        title = self.font_large.render("SELECT LEVEL", True, GREEN)
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
        
        user_panel = pygame.Rect(WIDTH//2 - 220, 130, 440, 50)
        pygame.draw.rect(self.screen, BLUE, user_panel)
        pygame.draw.rect(self.screen, PURPLE, user_panel, 3)
        
        user_info = self.font_small.render(f"USER: {self.username}", True, WHITE)
        self.screen.blit(user_info, (WIDTH//2 - 200, 145))
        
        level_info = self.font_small.render(f"UNLOCKED: 1-{self.available_levels}", True, GREEN)
        self.screen.blit(level_info, (WIDTH//2 + 20, 145))
        
        self.level_buttons = []
        for level in range(1, 21):
            row = (level - 1) // 5
            col = (level - 1) % 5
            x_pos = 70 + col * 95
            y_pos = 220 + row * 80
            
            is_unlocked = level <= self.available_levels
            
            level_rect = pygame.Rect(x_pos, y_pos, 80, 65)
            
            if is_unlocked:
                color = GREEN
                border_color = YELLOW
                text_color = BLACK
            else:
                color = (30, 30, 30)
                border_color = (60, 60, 60)
                text_color = (80, 80, 80)
            
            if is_unlocked and level_rect.collidepoint(pygame.mouse.get_pos()):
                color = (50, 255, 50)
            
            pygame.draw.rect(self.screen, color, level_rect)
            pygame.draw.rect(self.screen, border_color, level_rect, 4)
            
            level_text = self.font_medium.render(str(level), True, text_color)
            text_rect = level_text.get_rect(center=level_rect.center)
            self.screen.blit(level_text, text_rect)
            
            if not is_unlocked:
                lock_text = self.font_small.render("X", True, RED)
                self.screen.blit(lock_text, (x_pos + 32, y_pos + 38))
            
            self.level_buttons.append((level, level_rect, is_unlocked))
        
        back_btn = Button(WIDTH//2 - 100, 650, 200, 60, "BACK", RED, (255, 80, 80))
        mouse_pos = pygame.mouse.get_pos()
        back_btn.update_hover(mouse_pos)
        back_btn.draw(self.screen, self.font_medium)
        
        self.back_btn = back_btn
        
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.menu_state == "main":
                if event.key == pygame.K_RETURN and self.username.strip():
                    self.menu_state = "level_select"
                    self.available_levels = self.save_manager.get_max_level(self.username)
                elif event.key == pygame.K_BACKSPACE:
                    self.username = self.username[:-1]
                else:
                    if len(self.username) < 15 and event.unicode.isalnum():
                        self.username += event.unicode
                        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            
            if self.menu_state == "main":
                if hasattr(self, 'users_btn') and self.users_btn.is_clicked(mouse_pos):
                    self.menu_state = "user_select"
                    self.selected_user = None
                elif hasattr(self, 'start_btn') and self.start_btn.is_clicked(mouse_pos) and self.username.strip():
                    self.menu_state = "level_select"
                    self.available_levels = self.save_manager.get_max_level(self.username)
                    
            elif self.menu_state == "user_select":
                users = self.save_manager.get_all_users()
                for i, user in enumerate(users):
                    y_pos = 160 + i * 70
                    user_rect = pygame.Rect(WIDTH//2 - 220, y_pos, 440, 60)
                    if user_rect.collidepoint(mouse_pos):
                        self.selected_user = user
                
                if hasattr(self, 'back_btn') and self.back_btn.is_clicked(mouse_pos):
                    self.menu_state = "main"
                elif hasattr(self, 'select_btn') and self.select_btn.is_clicked(mouse_pos) and self.selected_user:
                    self.username = self.selected_user
                    self.menu_state = "level_select"
                    self.available_levels = self.save_manager.get_max_level(self.username)
                    
            elif self.menu_state == "level_select":
                for level, rect, is_unlocked in self.level_buttons:
                    if rect.collidepoint(mouse_pos) and is_unlocked:
                        return level
                
                if hasattr(self, 'back_btn') and self.back_btn.is_clicked(mouse_pos):
                    self.menu_state = "main"
                    
        return None

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("PAC-MAN")
        self.clock = pygame.time.Clock()
        
        # Font tanımlarını Game sınıfına da ekleyelim
        self.font_large = FONT_LARGE
        self.font_medium = FONT_MEDIUM
        self.font_small = FONT_SMALL
        self.font_tiny = FONT_TINY
        
        self.save_manager = SaveManager()
        self.main_menu = MainMenu(self.screen, self.save_manager)
        self.in_menu = True
        self.username = ""
        self.level = 0
        self.score = 0
        self.random_pellet_timer = 0
        self.random_pellet_interval = 1000
        self.setup_level()
        
    def setup_level(self):
        if self.level >= len(MAZES):
            return
            
        self.maze = [list(row) for row in MAZES[self.level]]
        self.dots = []
        self.power_pellets = []
        self.random_power_pellets = []
        
        pacman_x, pacman_y = 280, 500
        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                if cell == 'P':
                    pacman_x = x * TILE_SIZE + 10
                    pacman_y = y * TILE_SIZE + 10
                    self.maze[y][x] = ' '
                    break
        self.pacman = Pacman(pacman_x, pacman_y)
        
        ghost_house = []
        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                if cell == 'G':
                    ghost_house.append((x, y))
        
        self.ghosts = []
        if ghost_house:
            for x, y in ghost_house:
                self.maze[y][x] = ' '
            
            ghost_x = ghost_house[0][0] * TILE_SIZE + 10
            ghost_y = ghost_house[0][1] * TILE_SIZE + 10
            
            self.ghosts = [
                Ghost(ghost_x - 20, ghost_y, GHOST_RED, 'chase'),
                Ghost(ghost_x + 20, ghost_y, GHOST_PINK, 'ambush'),
                Ghost(ghost_x - 20, ghost_y + 20, GHOST_CYAN, 'patrol'),
                Ghost(ghost_x + 20, ghost_y + 20, GHOST_ORANGE, 'random')
            ]
        
        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                if cell == '.' or cell == ' ':
                    self.dots.append((x * TILE_SIZE + 10, y * TILE_SIZE + 10))
                    
        corners = [(1, 1), (len(self.maze[0])-2, 1), (1, len(self.maze)-2), (len(self.maze[0])-2, len(self.maze)-2)]
        for x, y in corners:
            if 0 <= y < len(self.maze) and 0 <= x < len(self.maze[0]) and self.maze[y][x] != '#':
                self.power_pellets.append((x * TILE_SIZE + 10, y * TILE_SIZE + 10))
        
    def spawn_random_power_pellet(self):
        empty_positions = []
        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                if cell == ' ' or cell == '.':
                    pos = (x * TILE_SIZE + 10, y * TILE_SIZE + 10)
                    if (pos not in self.power_pellets and 
                        pos not in self.random_power_pellets and
                        math.dist((self.pacman.x, self.pacman.y), pos) > 50):
                        empty_positions.append(pos)
        
        if empty_positions and len(self.random_power_pellets) < 3:
            new_pellet = random.choice(empty_positions)
            self.random_power_pellets.append(new_pellet)
        
    def draw_maze(self):
        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                if cell == '#':
                    rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    pygame.draw.rect(self.screen, BLUE, rect)
                    
    def draw_dots(self):
        for dot in self.dots:
            pygame.draw.circle(self.screen, WHITE, dot, 2)
            
        for pellet in self.power_pellets:
            pygame.draw.circle(self.screen, WHITE, pellet, 6)
        
        for pellet in self.random_power_pellets:
            pygame.draw.circle(self.screen, GOLD, pellet, 7)
            
    def check_dot_collision(self):
        # Tek bir kez tüm dot/pellet kontrolleri
        for dot in self.dots[:]:
            if math.dist((self.pacman.x, self.pacman.y), dot) < 10:
                self.dots.remove(dot)
                self.score += 10
                
        for pellet in self.power_pellets[:]:
            if math.dist((self.pacman.x, self.pacman.y), pellet) < 15:
                self.power_pellets.remove(pellet)
                self.score += 50
                for ghost in self.ghosts:
                    ghost.frightened = True
                    ghost.frightened_timer = 300
                    ghost.speed = 1
        
        for pellet in self.random_power_pellets[:]:
            if math.dist((self.pacman.x, self.pacman.y), pellet) < 15:
                self.random_power_pellets.remove(pellet)
                self.score += 75
                for ghost in self.ghosts:
                    ghost.frightened = True
                    ghost.frightened_timer = 450
                    ghost.speed = 0.8
                    
    def check_ghost_collision(self):
        for ghost in self.ghosts:
            if math.dist((self.pacman.x, self.pacman.y), (ghost.x, ghost.y)) < 18:
                if ghost.frightened:
                    self.score += 200
                    ghost.reset()
                else:
                    self.pacman.lives -= 1
                    for y, row in enumerate(self.maze):
                        for x, cell in enumerate(row):
                            if cell == 'P':
                                self.pacman.x = x * TILE_SIZE + 10
                                self.pacman.y = y * TILE_SIZE + 10
                                break
                    self.pacman.direction = (0, 0)
                    self.pacman.next_direction = (0, 0)
                    for g in self.ghosts:
                        g.reset()
                    pygame.time.wait(1000)
                    return True
        return False
        
    def draw_ui(self):
        ui_rect = pygame.Rect(0, HEIGHT - 80, WIDTH, 80)
        pygame.draw.rect(self.screen, BLUE, ui_rect)
        
        # Daha küçük font kullanarak yazıları sığdırıyoruz
        score_text = self.font_tiny.render(f"SCORE: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, HEIGHT - 65))
        
        level_text = self.font_tiny.render(f"LEVEL: {self.level + 1}/20", True, WHITE)
        self.screen.blit(level_text, (200, HEIGHT - 65))
        
        lives_text = self.font_tiny.render(f"LIVES: {self.pacman.lives}", True, WHITE)
        self.screen.blit(lives_text, (380, HEIGHT - 65))
        
        user_text = self.font_tiny.render(f"USER: {self.username}", True, YELLOW)
        self.screen.blit(user_text, (20, HEIGHT - 35))
        
        if self.random_power_pellets:
            bonus_text = self.font_tiny.render(f"BONUS: x{len(self.random_power_pellets)}", True, GOLD)
            self.screen.blit(bonus_text, (WIDTH - 140, HEIGHT - 35))
        
        # Menü butonunu daha aşağı taşıdık (canların üstünde olmayacak)
        back_btn = Button(WIDTH - 120, HEIGHT - 40, 100, 30, "MENU", RED, (255, 80, 80))
        mouse_pos = pygame.mouse.get_pos()
        back_btn.update_hover(mouse_pos)
        back_btn.draw(self.screen, self.font_tiny)
        self.back_btn = back_btn
        
    def run_game_loop(self):
        game_over = False
        won = False
        
        while not self.in_menu and not game_over and not won:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.in_menu = True
                        return True
                    elif event.key == pygame.K_LEFT:
                        self.pacman.next_direction = (-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        self.pacman.next_direction = (1, 0)
                    elif event.key == pygame.K_UP:
                        self.pacman.next_direction = (0, -1)
                    elif event.key == pygame.K_DOWN:
                        self.pacman.next_direction = (0, 1)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if hasattr(self, 'back_btn') and self.back_btn.is_clicked(pygame.mouse.get_pos()):
                        self.in_menu = True
                        return True
                        
            self.pacman.update(self.maze)
            for ghost in self.ghosts:
                ghost.update(self.pacman, self.maze)
            
            self.random_pellet_timer += 1
            if self.random_pellet_timer >= self.random_pellet_interval:
                self.spawn_random_power_pellet()
                self.random_pellet_timer = 0
                self.random_pellet_interval = random.randint(800, 1500)
                
            self.check_dot_collision()
            self.check_ghost_collision()
            
            if self.pacman.lives <= 0:
                game_over = True
                
            # SEVİYE TAMAMLANDI KONTROLÜ - DÜZELTİLDİ
            if len(self.dots) == 0 and len(self.power_pellets) == 0 and len(self.random_power_pellets) == 0:
                completed_level = self.level + 1  # tamamlanan 1-based seviye numarası
                # unlocked = tamamlandıktan sonra kullanıcının erişebileceği en yüksek seviye
                unlocked = min(len(MAZES), completed_level + 1)
                current_max = self.save_manager.get_max_level(self.username)
                if unlocked > current_max:
                    self.save_manager.save_game(self.username, unlocked)
                
                self.level += 1
                if self.level >= len(MAZES):
                    won = True
                else:
                    pygame.time.wait(1000)
                    self.setup_level()
                    
            self.screen.fill(BLACK)
            self.draw_maze()
            self.draw_dots()
            self.pacman.draw(self.screen)
            for ghost in self.ghosts:
                ghost.draw(self.screen)
            self.draw_ui()
            
            if game_over:
                overlay = pygame.Surface((WIDTH, HEIGHT - 80))
                overlay.set_alpha(180)
                overlay.fill(BLACK)
                self.screen.blit(overlay, (0, 0))
                
                panel = pygame.Rect(WIDTH//2 - 220, HEIGHT//2 - 150, 440, 280)
                pygame.draw.rect(self.screen, BLUE, panel)
                pygame.draw.rect(self.screen, RED, panel, 5)
                
                game_over_text = self.font_large.render("GAME OVER", True, RED)
                self.screen.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 120))
                
                score_label = self.font_small.render("FINAL SCORE:", True, WHITE)
                self.screen.blit(score_label, (WIDTH//2 - score_label.get_width()//2, HEIGHT//2 - 50))
                
                score_value = self.font_large.render(str(self.score), True, YELLOW)
                self.screen.blit(score_value, (WIDTH//2 - score_value.get_width()//2, HEIGHT//2 - 10))
                
                restart_btn = Button(WIDTH//2 - 150, HEIGHT//2 + 60, 300, 55, "MENU", GREEN, (50, 255, 50))
                restart_btn.draw(self.screen, self.font_medium)
                
                pygame.display.flip()
                
                waiting = True
                while waiting:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            return False
                        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                            waiting = False
                            self.in_menu = True
                        elif event.type == pygame.MOUSEBUTTONDOWN:
                            if restart_btn.is_clicked(pygame.mouse.get_pos()):
                                waiting = False
                                self.in_menu = True
                    
                    restart_btn.update_hover(pygame.mouse.get_pos())
                    restart_btn.draw(self.screen, self.font_medium)
                    pygame.display.flip()
                
            if won:
                overlay = pygame.Surface((WIDTH, HEIGHT - 80))
                overlay.set_alpha(180)
                overlay.fill(BLACK)
                self.screen.blit(overlay, (0, 0))
                
                panel = pygame.Rect(WIDTH//2 - 220, HEIGHT//2 - 180, 440, 320)
                pygame.draw.rect(self.screen, BLUE, panel)
                pygame.draw.rect(self.screen, GOLD, panel, 5)
                
                won_text = self.font_large.render("YOU WIN!", True, GOLD)
                self.screen.blit(won_text, (WIDTH//2 - won_text.get_width()//2, HEIGHT//2 - 140))
                
                congrats = self.font_small.render("ALL LEVELS COMPLETE", True, WHITE)
                self.screen.blit(congrats, (WIDTH//2 - congrats.get_width()//2, HEIGHT//2 - 80))
                
                score_label = self.font_small.render("FINAL SCORE:", True, WHITE)
                self.screen.blit(score_label, (WIDTH//2 - score_label.get_width()//2, HEIGHT//2 - 20))
                
                score_value = self.font_medium.render(str(self.score), True, YELLOW)
                self.screen.blit(score_value, (WIDTH//2 - score_value.get_width()//2, HEIGHT//2 + 20))
                
                menu_btn = Button(WIDTH//2 - 150, HEIGHT//2 + 80, 300, 55, "MENU", GREEN, (50, 255, 50))
                menu_btn.draw(self.screen, self.font_medium)
                
                pygame.display.flip()
                
                waiting = True
                while waiting:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            return False
                        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                            waiting = False
                            self.in_menu = True
                        elif event.type == pygame.MOUSEBUTTONDOWN:
                            if menu_btn.is_clicked(pygame.mouse.get_pos()):
                                waiting = False
                                self.in_menu = True
                    
                    menu_btn.update_hover(pygame.mouse.get_pos())
                    menu_btn.draw(self.screen, self.font_medium)
                    pygame.display.flip()
            
            pygame.display.flip()
            self.clock.tick(FPS)
            
        return True
        
    def run(self):
        running = True
        
        while running:
            if self.in_menu:
                self.main_menu.draw()
                
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        running = False
                    
                    selected_level = self.main_menu.handle_event(event)
                    if selected_level is not None:
                        self.level = selected_level - 1
                        self.username = self.main_menu.username
                        self.score = 0
                        self.setup_level()
                        self.in_menu = False
            else:
                running = self.run_game_loop()
                self.in_menu = True
                
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()