import pygame
import random
import sys
import json
import os
import math

pygame.init()

WIDTH, HEIGHT = 800, 700
CELL_SIZE = 50
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (34, 139, 34)
GRAY = (128, 128, 128)
BLUE = (65, 105, 225)
YELLOW = (255, 215, 0)
RED = (220, 20, 60)
DARK_GREEN = (0, 100, 0)
ORANGE = (255, 140, 0)
BROWN = (139, 69, 19)
PINK = (255, 192, 203)
PURPLE = (138, 43, 226)
CYAN = (0, 255, 255)
SKY_BLUE = (135, 206, 235)
DARK_RED = (139, 0, 0)
LIGHT_RED = (255, 200, 200)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Crossy Chicken")
clock = pygame.time.Clock()

try:
    font_large = pygame.font.Font(pygame.font.match_font('courier'), 52)
    font_large.set_bold(True)
    font = pygame.font.Font(pygame.font.match_font('courier'), 28)
    font.set_bold(True)
    small_font = pygame.font.Font(pygame.font.match_font('courier'), 20)
    small_font.set_bold(True)
except:
    font_large = pygame.font.Font(None, 52)
    font = pygame.font.Font(None, 28)
    small_font = pygame.font.Font(None, 20)

USER_DATA_FILE = "crossy_chicken_data.json"

DIFFICULTY_SETTINGS = {
    "Kolay": {"car_speed": (1.5, 3), "log_speed": (1, 2.5), "lives": 5, "speed_increase": 0.01},
    "Normal": {"car_speed": (2, 4), "log_speed": (1.5, 3), "lives": 3, "speed_increase": 0.02},
    "Zor": {"car_speed": (3, 5.5), "log_speed": (2, 4), "lives": 2, "speed_increase": 0.03}
}

def load_user_data():
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_user_data(data):
    with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

class Cloud:
    def __init__(self):
        self.x = random.randint(-100, WIDTH)
        self.y = random.randint(50, 400)
        self.speed = random.uniform(0.2, 0.8)
        self.size = random.randint(40, 80)
    
    def update(self):
        self.x += self.speed
        if self.x > WIDTH + 100:
            self.x = -100
            self.y = random.randint(50, 400)
    
    def draw(self, surface):
        cloud_color = (255, 255, 255)
        pygame.draw.circle(surface, cloud_color, (int(self.x), int(self.y)), self.size // 2)
        pygame.draw.circle(surface, cloud_color, (int(self.x + self.size // 2), int(self.y)), self.size // 3)
        pygame.draw.circle(surface, cloud_color, (int(self.x - self.size // 3), int(self.y + 5)), self.size // 4)
        pygame.draw.circle(surface, cloud_color, (int(self.x + self.size // 3), int(self.y + 5)), self.size // 4)

class Butterfly:
    def __init__(self):
        self.x = random.randint(0, 600)
        self.y = random.randint(100, 500)
        self.speed_x = random.uniform(-1, 1)
        self.speed_y = random.uniform(-0.5, 0.5)
        self.color = random.choice([PINK, YELLOW, ORANGE, PURPLE])
        self.wing_angle = 0
    
    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y + math.sin(self.x * 0.05) * 0.5
        self.wing_angle += 0.3
        if self.x < -20 or self.x > 620:
            self.speed_x *= -1
        if self.y < 50 or self.y > 550:
            self.speed_y *= -1
    
    def draw(self, surface):
        wing_offset = int(math.sin(self.wing_angle) * 3)
        pixel_size = 2
        pygame.draw.rect(surface, BLACK, (int(self.x), int(self.y), pixel_size * 2, pixel_size * 4))
        for i in range(3):
            pygame.draw.rect(surface, self.color, (int(self.x - pixel_size * (i + 2)), int(self.y + pixel_size - wing_offset), pixel_size * 2, pixel_size * 2))
        for i in range(3):
            pygame.draw.rect(surface, self.color, (int(self.x + pixel_size * (i + 2)), int(self.y + pixel_size + wing_offset), pixel_size * 2, pixel_size * 2))

class Bee:
    def __init__(self):
        self.x = random.randint(-100, WIDTH)
        self.y = random.randint(100, 500)
        self.speed_x = random.uniform(0.5, 1.5)
        self.speed_y = random.uniform(-0.3, 0.3)
        self.wing_angle = 0
        self.hover_offset = random.uniform(0, 6.28)
    
    def update(self):
        self.x += self.speed_x
        self.hover_offset += 0.15
        self.y += self.speed_y + math.sin(self.hover_offset) * 0.8
        self.wing_angle += 0.5
        if self.x > WIDTH + 50:
            self.x = -50
            self.y = random.randint(100, 500)
        if self.y < 50 or self.y > 550:
            self.speed_y *= -1
    
    def draw(self, surface):
        pixel_size = 3
        wing_speed = int(math.sin(self.wing_angle) * 2)
        for i in range(4):
            color = YELLOW if i % 2 == 0 else BLACK
            pygame.draw.rect(surface, color, (int(self.x), int(self.y + i * pixel_size), pixel_size * 3, pixel_size))
        pygame.draw.rect(surface, BLACK, (int(self.x), int(self.y - pixel_size), pixel_size * 3, pixel_size))
        pygame.draw.rect(surface, WHITE, (int(self.x + pixel_size * 0.5), int(self.y - pixel_size * 0.5), pixel_size * 0.5, pixel_size * 0.5))
        pygame.draw.rect(surface, WHITE, (int(self.x + pixel_size * 2), int(self.y - pixel_size * 0.5), pixel_size * 0.5, pixel_size * 0.5))
        wing_color = (220, 220, 255)
        pygame.draw.ellipse(surface, wing_color, (int(self.x - pixel_size * 2), int(self.y + pixel_size - wing_speed), pixel_size * 2, pixel_size * 3))
        pygame.draw.ellipse(surface, wing_color, (int(self.x + pixel_size * 3), int(self.y + pixel_size + wing_speed), pixel_size * 2, pixel_size * 3))
        pygame.draw.polygon(surface, BLACK, [(int(self.x + pixel_size * 1.5), int(self.y + pixel_size * 4)), (int(self.x + pixel_size), int(self.y + pixel_size * 5)), (int(self.x + pixel_size * 2), int(self.y + pixel_size * 5))])

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.current_color = color
        self.is_hovered = False
    
    def draw(self, surface):
        pygame.draw.rect(surface, BLACK, self.rect.inflate(6, 6))
        pygame.draw.rect(surface, self.current_color, self.rect)
        if self.is_hovered:
            pygame.draw.rect(surface, WHITE, self.rect, 3)
        else:
            pygame.draw.rect(surface, BLACK, self.rect, 3)
        text_surface = font.render(self.text, True, BLACK)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            if self.rect.collidepoint(event.pos):
                self.current_color = self.hover_color
                self.is_hovered = True
            else:
                self.current_color = self.color
                self.is_hovered = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

class Character:
    def __init__(self, name, draw_func):
        self.name = name
        self.draw_func = draw_func

def draw_pixel_chicken(surface, x, y, size):
    pixel_size = size // 10
    pixels = [[0,0,0,0,5,5,5,0,0,0],[0,0,0,5,5,5,5,5,0,0],[0,0,1,1,1,1,1,1,1,0],[0,1,1,2,1,1,2,1,1,0],[0,1,1,1,1,1,1,1,1,0],[0,1,1,1,3,3,3,1,1,0],[0,1,1,1,1,1,1,1,1,0],[0,0,1,1,1,1,1,1,0,0],[0,0,1,1,0,0,1,1,0,0],[0,0,4,4,0,0,4,4,0,0]]
    colors = [None, WHITE, BLACK, YELLOW, ORANGE, RED]
    for row in range(10):
        for col in range(10):
            if pixels[row][col] > 0:
                pygame.draw.rect(surface, colors[pixels[row][col]], (x + col * pixel_size, y + row * pixel_size, pixel_size, pixel_size))
    pygame.draw.rect(surface, (200, 200, 200), (x + 2 * pixel_size, y + 1 * pixel_size, pixel_size, pixel_size))
    pygame.draw.rect(surface, (200, 200, 200), (x + 6 * pixel_size, y + 1 * pixel_size, pixel_size, pixel_size))

def draw_pixel_cat(surface, x, y, size):
    pixel_size = size // 10
    pixels = [[0,1,1,0,0,0,0,1,1,0],[0,1,1,0,0,0,0,1,1,0],[0,1,1,2,2,2,2,1,1,0],[1,1,1,1,1,1,1,1,1,1],[1,2,1,2,1,1,2,1,2,1],[1,1,1,1,1,1,1,1,1,1],[1,1,1,3,3,3,3,1,1,1],[0,1,1,1,1,1,1,1,1,0],[0,1,1,0,0,0,0,1,1,0],[0,0,0,0,0,0,0,0,0,0]]
    colors = [None, ORANGE, BLACK, PINK]
    for row in range(10):
        for col in range(10):
            if pixels[row][col] > 0:
                pygame.draw.rect(surface, colors[pixels[row][col]], (x + col * pixel_size, y + row * pixel_size, pixel_size, pixel_size))
    pygame.draw.line(surface, BLACK, (x, y + 5 * pixel_size), (x - pixel_size * 2, y + 4 * pixel_size), 2)
    pygame.draw.line(surface, BLACK, (x, y + 5 * pixel_size), (x - pixel_size * 2, y + 6 * pixel_size), 2)
    pygame.draw.line(surface, BLACK, (x + 10 * pixel_size, y + 5 * pixel_size), (x + 12 * pixel_size, y + 4 * pixel_size), 2)
    pygame.draw.line(surface, BLACK, (x + 10 * pixel_size, y + 5 * pixel_size), (x + 12 * pixel_size, y + 6 * pixel_size), 2)

def draw_pixel_rabbit(surface, x, y, size):
    pixel_size = size // 10
    pixels = [[0,0,1,1,0,0,1,1,0,0],[0,0,1,2,0,0,2,1,0,0],[0,0,1,1,0,0,1,1,0,0],[0,1,1,1,1,1,1,1,1,0],[0,1,2,1,1,1,1,2,1,0],[0,1,1,1,1,1,1,1,1,0],[0,1,1,1,3,3,1,1,1,0],[1,1,1,1,1,1,1,1,1,1],[0,1,1,0,0,0,0,1,1,0],[0,0,0,0,0,0,0,0,0,0]]
    colors = [None, WHITE, BLACK, PINK]
    for row in range(10):
        for col in range(10):
            if pixels[row][col] > 0:
                pygame.draw.rect(surface, colors[pixels[row][col]], (x + col * pixel_size, y + row * pixel_size, pixel_size, pixel_size))
    pygame.draw.rect(surface, PINK, (x + 4 * pixel_size, y + 6 * pixel_size, pixel_size * 2, pixel_size))

def draw_pixel_squirrel(surface, x, y, size):
    pixel_size = size // 10
    pixels = [[1,1,1,0,0,0,1,1,1,0],[0,1,1,1,2,2,1,1,1,1],[0,0,1,1,1,1,1,1,0,0],[0,0,1,2,1,1,2,1,0,0],[0,0,1,1,1,1,1,1,0,0],[0,1,1,1,1,1,1,1,1,0],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[0,1,1,0,0,0,0,1,1,0],[0,0,0,0,0,0,0,0,0,0]]
    colors = [None, BROWN, BLACK]
    for row in range(10):
        for col in range(10):
            if pixels[row][col] > 0:
                pygame.draw.rect(surface, colors[pixels[row][col]], (x + col * pixel_size, y + row * pixel_size, pixel_size, pixel_size))
    pygame.draw.rect(surface, (160, 82, 45), (x + 1 * pixel_size, y, pixel_size, pixel_size))
    pygame.draw.rect(surface, (160, 82, 45), (x + 8 * pixel_size, y, pixel_size, pixel_size))

def draw_pixel_kangaroo(surface, x, y, size):
    pixel_size = size // 10
    tan = (210, 180, 140)
    pixels = [[0,0,1,1,0,0,1,1,0,0],[0,0,1,2,2,2,2,1,0,0],[0,0,1,1,1,1,1,1,0,0],[0,1,1,2,1,1,2,1,1,0],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,3,3,1,1,1,1],[0,1,1,1,1,1,1,1,1,0],[0,0,1,1,0,0,1,1,0,0],[0,1,1,1,0,0,1,1,1,0],[1,1,0,0,0,0,0,0,1,1]]
    colors = [None, tan, BLACK, BROWN]
    for row in range(10):
        for col in range(10):
            if pixels[row][col] > 0:
                pygame.draw.rect(surface, colors[pixels[row][col]], (x + col * pixel_size, y + row * pixel_size, pixel_size, pixel_size))
    pygame.draw.rect(surface, tan, (x + pixel_size, y + 8 * pixel_size, pixel_size * 3, pixel_size))

def draw_pixel_dog(surface, x, y, size):
    pixel_size = size // 10
    pixels = [[1,1,0,0,0,0,0,0,1,1],[1,1,1,1,2,2,1,1,1,1],[0,1,1,1,1,1,1,1,1,0],[0,1,1,2,1,1,2,1,1,0],[0,1,1,1,1,1,1,1,1,0],[0,1,1,1,3,3,1,1,1,0],[0,0,1,1,1,1,1,1,0,0],[0,1,1,1,1,1,1,1,1,0],[1,1,1,0,0,0,0,1,1,1],[1,1,0,0,0,0,0,0,1,1]]
    colors = [None, BROWN, BLACK, PINK]
    for row in range(10):
        for col in range(10):
            if pixels[row][col] > 0:
                pygame.draw.rect(surface, colors[pixels[row][col]], (x + col * pixel_size, y + row * pixel_size, pixel_size, pixel_size))
    pygame.draw.rect(surface, RED, (x + 4 * pixel_size, y + 6 * pixel_size, pixel_size * 2, pixel_size))

def draw_pixel_chick(surface, x, y, size):
    pixel_size = size // 10
    pixels = [[0,0,0,0,0,0,0,0,0,0],[0,0,1,1,1,1,1,1,0,0],[0,1,1,2,1,1,2,1,1,0],[0,1,1,1,3,3,1,1,1,0],[0,1,1,1,1,1,1,1,1,0],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[0,1,1,1,1,1,1,1,1,0],[0,0,1,1,0,0,1,1,0,0],[0,0,4,4,0,0,4,4,0,0]]
    colors = [None, YELLOW, BLACK, ORANGE, ORANGE]
    for row in range(10):
        for col in range(10):
            if pixels[row][col] > 0:
                pygame.draw.rect(surface, colors[pixels[row][col]], (x + col * pixel_size, y + row * pixel_size, pixel_size, pixel_size))
    pygame.draw.circle(surface, PINK, (x + 2 * pixel_size, y + 4 * pixel_size), pixel_size // 2)
    pygame.draw.circle(surface, PINK, (x + 8 * pixel_size, y + 4 * pixel_size), pixel_size // 2)

CHARACTERS = {
    "Tavuk": Character("Tavuk", draw_pixel_chicken),
    "Kedi": Character("Kedi", draw_pixel_cat),
    "Tavşan": Character("Tavşan", draw_pixel_rabbit),
    "Sincap": Character("Sincap", draw_pixel_squirrel),
    "Kanguru": Character("Kanguru", draw_pixel_kangaroo),
    "Köpek": Character("Köpek", draw_pixel_dog),
    "Civciv": Character("Civciv", draw_pixel_chick)
}

class Player:
    def __init__(self, character_name="Tavuk", difficulty="Normal"):
        self.x = 275
        self.y = HEIGHT - CELL_SIZE * 2
        self.size = 40
        self.score = 0
        self.character = CHARACTERS[character_name]
        self.lives = DIFFICULTY_SETTINGS[difficulty]["lives"]
        self.max_y = self.y
        self.difficulty = difficulty
        self.invincible = False
        self.invincible_timer = 0
    
    def move(self, dx, dy):
        new_x = self.x + dx * CELL_SIZE
        new_y = self.y + dy * CELL_SIZE
        if 0 <= new_x <= 550:
            self.x = new_x
        if dy < 0:
            self.y = new_y
            if self.y < self.max_y:
                self.max_y = self.y
                self.score += 1
                return True
        elif dy > 0 and new_y < HEIGHT - CELL_SIZE:
            self.y = new_y
        return False
    
    def draw(self, camera_y):
        screen_y = self.y - camera_y
        if self.invincible and int(self.invincible_timer * 10) % 2 == 0:
            return
        self.character.draw_func(screen, self.x, screen_y, self.size)
    
    def reset_position(self):
        self.x = 275
        self.y = HEIGHT - CELL_SIZE * 2
        self.invincible = True
        self.invincible_timer = 2.0
    
    def update(self, dt):
        if self.invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.invincible = False
                self.invincible_timer = 0

class Car:
    def __init__(self, y, speed, direction, speed_multiplier=1.0):
        self.y = y
        self.base_speed = speed
        self.speed = speed * speed_multiplier
        self.direction = direction
        self.width = 70
        self.height = 35
        self.x = -self.width if direction == 1 else 600
        self.color = random.choice([RED, BLUE, YELLOW, ORANGE, PURPLE])
    
    def update_speed(self, speed_multiplier):
        self.speed = self.base_speed * speed_multiplier
    
    def update(self):
        self.x += self.speed * self.direction
        if self.direction == 1 and self.x > 600:
            self.x = -self.width
        elif self.direction == -1 and self.x < -self.width:
            self.x = 600
    
    def draw(self, camera_y):
        draw_y = self.y - camera_y
        if -self.height < draw_y < HEIGHT:
            pygame.draw.rect(screen, self.color, (self.x, draw_y, self.width, self.height))
            pygame.draw.rect(screen, BLACK, (self.x, draw_y, self.width, self.height), 2)
            pygame.draw.rect(screen, CYAN, (self.x + 10, draw_y + 5, self.width - 20, self.height - 20))
            pygame.draw.rect(screen, BLACK, (self.x + 10, draw_y + 5, self.width - 20, self.height - 20), 2)
            pygame.draw.rect(screen, BLACK, (self.x + 5, draw_y + self.height - 8, 12, 8))
            pygame.draw.rect(screen, BLACK, (self.x + self.width - 17, draw_y + self.height - 8, 12, 8))
    
    def collides_with(self, player, camera_y):
        return (self.x < player.x + player.size and self.x + self.width > player.x and self.y < player.y + player.size and self.y + self.height > player.y)

class Log:
    def __init__(self, y, speed, direction, width, speed_multiplier=1.0):
        self.y = y
        self.base_speed = speed
        self.speed = speed * speed_multiplier
        self.direction = direction
        self.width = width
        self.height = 35
        self.x = -self.width if direction == 1 else 600
    
    def update_speed(self, speed_multiplier):
        self.speed = self.base_speed * speed_multiplier
    
    def update(self):
        self.x += self.speed * self.direction
        if self.direction == 1 and self.x > 600:
            self.x = -self.width
        elif self.direction == -1 and self.x < -self.width:
            self.x = 600
    
    def draw(self, camera_y):
        draw_y = self.y - camera_y
        if -self.height < draw_y < HEIGHT:
            pygame.draw.rect(screen, (101, 67, 33), (self.x, draw_y, self.width, self.height))
            pygame.draw.rect(screen, (139, 69, 19), (self.x + 2, draw_y + 2, self.width - 4, self.height - 4))
            pygame.draw.rect(screen, BLACK, (self.x, draw_y, self.width, self.height), 2)
            for i in range(int(self.width) // 40):
                ring_x = int(self.x + 20 + i * 40)
                pygame.draw.circle(screen, (160, 82, 45), (ring_x, int(draw_y + self.height // 2)), 8)
                pygame.draw.circle(screen, BLACK, (ring_x, int(draw_y + self.height // 2)), 8, 2)
    
    def on_log(self, player, camera_y):
        return (self.x < player.x + player.size and self.x + self.width > player.x and self.y < player.y + player.size and self.y + self.height > player.y)

class Lane:
    def __init__(self, y, lane_type, difficulty="Normal", speed_multiplier=1.0):
        self.y = y
        self.type = lane_type
        self.objects = []
        settings = DIFFICULTY_SETTINGS[difficulty]
        
        if lane_type == 'road':
            num_cars = random.randint(1, 2)
            direction = random.choice([1, -1])
            speed = random.uniform(*settings["car_speed"])
            for i in range(num_cars):
                car = Car(y, speed, direction, speed_multiplier)
                car.x = (random.randint(0, 600) if i == 0 else car.x + 250) * direction
                self.objects.append(car)
        elif lane_type == 'water':
            num_logs = random.randint(2, 3)
            direction = random.choice([1, -1])
            speed = random.uniform(*settings["log_speed"])
            for i in range(num_logs):
                log_width = random.randint(100, 180)
                log = Log(y, speed, direction, log_width, speed_multiplier)
                log.x = (random.randint(-200, 600) if i == 0 else log.x + 200) * direction
                self.objects.append(log)
    
    def update(self):
        for obj in self.objects:
            obj.update()
    
    def update_speed(self, speed_multiplier):
        for obj in self.objects:
            obj.update_speed(speed_multiplier)
    
    def draw(self, camera_y):
        draw_y = self.y - camera_y
        if -CELL_SIZE < draw_y < HEIGHT:
            if self.type == 'grass':
                pygame.draw.rect(screen, GREEN, (0, draw_y, 600, CELL_SIZE))
                for i in range(0, 600, 10):
                    for j in range(0, CELL_SIZE, 10):
                        if random.random() > 0.7:
                            pygame.draw.rect(screen, DARK_GREEN, (i, draw_y + j, 2, 4))
            elif self.type == 'road':
                pygame.draw.rect(screen, GRAY, (0, draw_y, 600, CELL_SIZE))
                for i in range(0, 600, 40):
                    pygame.draw.rect(screen, WHITE, (i, draw_y + CELL_SIZE // 2 - 2, 20, 4))
            elif self.type == 'water':
                pygame.draw.rect(screen, BLUE, (0, draw_y, 600, CELL_SIZE))
                for i in range(0, 600, 15):
                    pygame.draw.rect(screen, (100, 149, 237), (i, draw_y + random.randint(0, CELL_SIZE - 5), 8, 3))
            for obj in self.objects:
                obj.draw(camera_y)

def draw_hearts(x, y, lives, max_lives):
    for i in range(max_lives):
        color = RED if i < lives else (80, 80, 80)
        heart_x = x + i * 30
        pixel_size = 3
        heart_pixels = [[0,1,1,0,1,1,0],[1,1,1,1,1,1,1],[1,1,1,1,1,1,1],[0,1,1,1,1,1,0],[0,0,1,1,1,0,0],[0,0,0,1,0,0,0]]
        for row in range(6):
            for col in range(7):
                if heart_pixels[row][col]:
                    pygame.draw.rect(screen, color, (heart_x + col * pixel_size, y + row * pixel_size, pixel_size, pixel_size))

def show_popup(message, message_type="warning"):
    """Pop-up uyarı penceresi gösterir"""
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))
    
    popup_width, popup_height = 500, 280
    popup_rect = pygame.Rect((WIDTH - popup_width) // 2, (HEIGHT - popup_height) // 2, popup_width, popup_height)
    
    # Pop-up arka planı
    pygame.draw.rect(screen, (50, 50, 80), popup_rect)
    pygame.draw.rect(screen, CYAN, popup_rect, 5)
    pygame.draw.rect(screen, BLACK, popup_rect.inflate(10, 10), 3)
    
    # Başlık
    title_text = "UYARI" if message_type == "warning" else "BİLGİ"
    title_color = YELLOW if message_type == "warning" else CYAN
    title = font_large.render(title_text, True, title_color)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, popup_rect.y + 30))
    
    # Mesaj
    message_lines = []
    words = message.split()
    current_line = ""
    for word in words:
        test_line = f"{current_line} {word}".strip()
        if small_font.size(test_line)[0] < popup_width - 40:
            current_line = test_line
        else:
            message_lines.append(current_line)
            current_line = word
    if current_line:
        message_lines.append(current_line)
    
    for i, line in enumerate(message_lines):
        line_surface = font.render(line, True, WHITE)
        screen.blit(line_surface, (WIDTH // 2 - line_surface.get_width() // 2, 
                                   popup_rect.y + 100 + i * 40))
    
    # Buton
    button_width, button_height = 200, 50
    button_rect = pygame.Rect(WIDTH // 2 - button_width // 2, popup_rect.y + 180, button_width, button_height)
    
    button_color = RED if message_type == "warning" else GREEN
    hover_color = (255, 100, 100) if message_type == "warning" else (100, 255, 100)
    
    mouse_pos = pygame.mouse.get_pos()
    is_hovered = button_rect.collidepoint(mouse_pos)
    current_color = hover_color if is_hovered else button_color
    
    pygame.draw.rect(screen, BLACK, button_rect.inflate(6, 6))
    pygame.draw.rect(screen, current_color, button_rect)
    if is_hovered:
        pygame.draw.rect(screen, WHITE, button_rect, 3)
    else:
        pygame.draw.rect(screen, BLACK, button_rect, 3)
    
    button_text = "TAMAM" if message_type == "warning" else "DEVAM"
    button_text_surface = font.render(button_text, True, BLACK)
    screen.blit(button_text_surface, (button_rect.centerx - button_text_surface.get_width() // 2, 
                                     button_rect.centery - button_text_surface.get_height() // 2))
    
    pygame.display.flip()
    
    # Butona tıklanana veya ESC tuşuna basılana kadar bekle
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect.collidepoint(event.pos):
                    waiting = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE or event.key == pygame.K_SPACE:
                    waiting = False

def main_menu(user_data):
    current_username = ""
    input_active = False
    selected_character = "Tavuk"
    selected_difficulty = "Normal"
    show_error_popup = False
    error_message = ""
    
    clouds = [Cloud() for _ in range(5)]
    butterflies = [Butterfly() for _ in range(3)]
    bees = [Bee() for _ in range(4)]
    
    start_button = Button(300, 550, 200, 50, "BASLA", GREEN, (50, 255, 50))
    exit_button = Button(300, 610, 200, 50, "CIKIS", RED, (255, 100, 100))
    
    char_buttons = []
    char_list = list(CHARACTERS.keys())
    for i, char_name in enumerate(char_list):
        x = 40 + (i % 4) * 140
        y = 230 + (i // 4) * 60
        btn = Button(x, y, 130, 45, char_name, YELLOW, ORANGE)
        btn.character_name = char_name
        char_buttons.append(btn)
    
    diff_buttons = []
    diff_list = ["Kolay", "Normal", "Zor"]
    colors = [GREEN, ORANGE, RED]
    for i, diff in enumerate(diff_list):
        btn = Button(40 + i * 180, 430, 160, 45, diff, colors[i], WHITE)
        btn.difficulty = diff
        diff_buttons.append(btn)
    
    input_box = pygame.Rect(200, 110, 400, 45)
    
    running = True
    while running:
        screen.fill(SKY_BLUE)
        
        for cloud in clouds:
            cloud.update()
            cloud.draw(screen)
        
        for butterfly in butterflies:
            butterfly.update()
            butterfly.draw(screen)
        
        for bee in bees:
            bee.update()
            bee.draw(screen)
        
        title_text = "CROSSY CHICKEN"
        title = font_large.render(title_text, True, YELLOW)
        screen.blit(font_large.render(title_text, True, BLACK), (WIDTH // 2 - title.get_width() // 2 + 4, 14))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 10))
        
        username_label = small_font.render("KULLANICI ADI:", True, BLACK)
        screen.blit(username_label, (200, 85))
        
        color = YELLOW if input_active else WHITE
        pygame.draw.rect(screen, BLACK, input_box.inflate(6, 6))
        pygame.draw.rect(screen, (30, 30, 30), input_box)
        pygame.draw.rect(screen, color, input_box, 3)
        
        text_surface = font.render(current_username, True, WHITE)
        screen.blit(text_surface, (input_box.x + 10, input_box.y + 8))
        
        if not current_username:
            placeholder_text = small_font.render("En az 1 karakter girin...", True, (100, 100, 100))
            screen.blit(placeholder_text, (input_box.x + 10, input_box.y + 8))
        
        char_label = font.render("KARAKTER SEC:", True, BLACK)
        screen.blit(char_label, (40, 190))
        
        for btn in char_buttons:
            if btn.character_name == selected_character:
                btn.current_color = ORANGE
                btn.is_hovered = True
            else:
                btn.current_color = YELLOW
                btn.is_hovered = False
            btn.draw(screen)
        
        preview_label = small_font.render("SECILI:", True, BLACK)
        screen.blit(preview_label, (640, 200))
        preview_box = pygame.Rect(640, 230, 120, 120)
        pygame.draw.rect(screen, BLACK, preview_box.inflate(6, 6))
        pygame.draw.rect(screen, WHITE, preview_box)
        pygame.draw.rect(screen, BLACK, preview_box, 3)
        CHARACTERS[selected_character].draw_func(screen, 680, 250, 60)
        char_name_surf = small_font.render(selected_character, True, BLACK)
        screen.blit(char_name_surf, (700 - char_name_surf.get_width() // 2, 360))
        
        diff_label = font.render("ZORLUK:", True, BLACK)
        screen.blit(diff_label, (40, 390))
        
        for btn in diff_buttons:
            if btn.difficulty == selected_difficulty:
                btn.is_hovered = True
            else:
                btn.is_hovered = False
            btn.draw(screen)
        
        diff_info = DIFFICULTY_SETTINGS[selected_difficulty]
        info_text = small_font.render(f"Canlar: {diff_info['lives']}", True, BLACK)
        screen.blit(info_text, (620, 440))
        
        if user_data:
            high_score_label = small_font.render("TOP 5 SKORLAR:", True, BLACK)
            screen.blit(high_score_label, (40, 490))
            sorted_users = sorted(user_data.items(), key=lambda x: x[1].get('high_score', 0), reverse=True)[:5]
            for i, (username, data) in enumerate(sorted_users):
                score_text = small_font.render(f"{i+1}. {username[:10]}: {data.get('high_score', 0)}", True, BLACK)
                screen.blit(score_text, (40, 515 + i * 22))
        
        start_button.draw(screen)
        exit_button.draw(screen)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None, None, None
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if input_box.collidepoint(event.pos):
                    input_active = True
                else:
                    input_active = False
                
                for btn in char_buttons:
                    if btn.rect.collidepoint(event.pos):
                        selected_character = btn.character_name
                
                for btn in diff_buttons:
                    if btn.rect.collidepoint(event.pos):
                        selected_difficulty = btn.difficulty
            
            if start_button.handle_event(event):
                username = current_username.strip()
                if not username:
                    show_error_popup = True
                    error_message = "Lutfen kullanici adi girin!"
                else:
                    return username, selected_character, selected_difficulty
            
            if exit_button.handle_event(event):
                return None, None, None
            
            if event.type == pygame.KEYDOWN and input_active:
                if event.key == pygame.K_BACKSPACE:
                    current_username = current_username[:-1]
                elif event.key == pygame.K_RETURN:
                    username = current_username.strip()
                    if not username:
                        show_error_popup = True
                        error_message = "Lutfen kullanici adi girin!"
                    else:
                        return username, selected_character, selected_difficulty
                elif len(current_username) < 15 and event.unicode.isprintable():
                    current_username += event.unicode
        
        # Eğer hata pop-up'ı gösterilecekse
        if show_error_popup:
            show_popup(error_message, "warning")
            show_error_popup = False
        
        pygame.display.flip()
        clock.tick(FPS)
    
    return None, None, None

def game_loop(username, character_name, difficulty, user_data):
    player = Player(character_name, difficulty)
    lanes = []
    
    clouds = [Cloud() for _ in range(5)]
    butterflies = [Butterfly() for _ in range(3)]
    bees = [Bee() for _ in range(4)]
    
    camera_y = 0
    start_y = player.y
    
    # Şeritleri oluşturma fonksiyonu
    def create_lanes(start_position):
        new_lanes = []
        # Başlangıçta 3 çim şerit
        for i in range(3):
            y_position = start_position + i * CELL_SIZE
            new_lanes.append(Lane(y_position, 'grass', difficulty, 1.0))
        
        # Yukarıya doğru 25 şerit
        for i in range(25):
            y_position = start_position - (i + 1) * CELL_SIZE
            lane_type = random.choices(['grass', 'road', 'water'], weights=[2, 3, 3])[0]
            new_lanes.append(Lane(y_position, lane_type, difficulty, 1.0))
        return new_lanes
    
    lanes = create_lanes(start_y)
    
    paused = False
    game_over = False
    max_lives = DIFFICULTY_SETTINGS[difficulty]["lives"]
    speed_increase_rate = DIFFICULTY_SETTINGS[difficulty]["speed_increase"]
    speed_multiplier = 1.0
    last_time = pygame.time.get_ticks()
    
    pause_button = Button(620, 20, 160, 40, "DURAKLAT", YELLOW, ORANGE)
    resume_button = Button(300, 280, 200, 50, "DEVAM", GREEN, (50, 255, 50))
    restart_button = Button(300, 350, 200, 50, "YENIDEN", BLUE, (100, 149, 237))
    menu_button = Button(300, 420, 200, 50, "MENU", ORANGE, (255, 200, 100))
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if not game_over:
                if pause_button.handle_event(event):
                    paused = not paused
            
            if paused:
                if resume_button.handle_event(event):
                    paused = False
                if menu_button.handle_event(event):
                    return True
            
            if game_over:
                if restart_button.handle_event(event):
                    return game_loop(username, character_name, difficulty, user_data)
                if menu_button.handle_event(event):
                    return True
            
            if event.type == pygame.KEYDOWN and not game_over and not paused:
                moved_up = False
                if event.key == pygame.K_UP:
                    moved_up = player.move(0, -1)
                elif event.key == pygame.K_DOWN:
                    player.move(0, 1)
                elif event.key == pygame.K_LEFT:
                    player.move(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    player.move(1, 0)
                
                if moved_up:
                    speed_multiplier += speed_increase_rate
                    for lane in lanes:
                        lane.update_speed(speed_multiplier)
                    
                    highest_lane = min(lanes, key=lambda l: l.y)
                    if player.y <= highest_lane.y + CELL_SIZE * 5:
                        new_y = highest_lane.y - CELL_SIZE
                        lane_type = random.choices(['grass', 'road', 'water'], weights=[2, 3, 3])[0]
                        new_lane = Lane(new_y, lane_type, difficulty, speed_multiplier)
                        lanes.append(new_lane)
                        lanes = [lane for lane in lanes if lane.y < player.y + HEIGHT]
        
        if not game_over and not paused:
            current_time = pygame.time.get_ticks()
            dt = (current_time - last_time) / 1000.0
            last_time = current_time
            
            player.update(dt)
            
            for cloud in clouds:
                cloud.update()
            for butterfly in butterflies:
                butterfly.update()
            for bee in bees:
                bee.update()
            
            for lane in lanes:
                lane.update()
            
            target_camera_y = player.y - HEIGHT // 2
            camera_y += (target_camera_y - camera_y) * 0.1
            
            if not player.invincible:
                player_lane = None
                for lane in lanes:
                    if abs(lane.y - player.y) < CELL_SIZE // 2:
                        player_lane = lane
                        break
                
                if player_lane:
                    hit = False
                    
                    if player_lane.type == 'road':
                        for car in player_lane.objects:
                            if car.collides_with(player, camera_y):
                                hit = True
                                break
                    
                    elif player_lane.type == 'water':
                        on_log = False
                        for log in player_lane.objects:
                            if log.on_log(player, camera_y):
                                on_log = True
                                player.x += log.speed * log.direction
                                if player.x < 0 or player.x > 550:
                                    hit = True
                                break
                        if not on_log:
                            hit = True
                    
                    if hit:
                        player.lives -= 1
                        if player.lives > 0:
                            # Oyuncuyu sıfırla
                            player.reset_position()
                            
                            # Şeritleri yeniden oluştur (oyuncunun yeni pozisyonuna göre)
                            lanes = create_lanes(player.y)
                            
                            # Hız çarpanını sıfırla
                            speed_multiplier = 1.0
                            
                            # Kamera pozisyonunu sıfırla
                            camera_y = player.y - HEIGHT // 2
                            
                            # Bulut, kelebek ve arıları da yeniden oluştur (opsiyonel)
                            clouds = [Cloud() for _ in range(5)]
                            butterflies = [Butterfly() for _ in range(3)]
                            bees = [Bee() for _ in range(4)]
                        else:
                            game_over = True
                            if username not in user_data:
                                user_data[username] = {'high_score': 0}
                            if player.score > user_data[username]['high_score']:
                                user_data[username]['high_score'] = player.score
                            save_user_data(user_data)
        
        screen.fill(SKY_BLUE)
        
        for cloud in clouds:
            cloud.draw(screen)
        
        for lane in lanes:
            lane.draw(camera_y)
        
        for butterfly in butterflies:
            butterfly.draw(screen)
        for bee in bees:
            bee.draw(screen)
        
        player.draw(camera_y)
        
        pygame.draw.rect(screen, (20, 20, 40), (600, 0, 200, HEIGHT))
        pygame.draw.rect(screen, CYAN, (600, 0, 200, HEIGHT), 3)
        
        panel_title = font.render("INFO", True, CYAN)
        screen.blit(panel_title, (700 - panel_title.get_width() // 2, 70))
        
        username_label = small_font.render("OYUNCU:", True, WHITE)
        screen.blit(username_label, (620, 110))
        username_value = small_font.render(username[:12], True, YELLOW)
        screen.blit(username_value, (620, 135))
        
        diff_label = small_font.render("ZORLUK:", True, WHITE)
        screen.blit(diff_label, (620, 170))
        diff_colors = {"Kolay": GREEN, "Normal": ORANGE, "Zor": RED}
        diff_value = small_font.render(difficulty, True, diff_colors[difficulty])
        screen.blit(diff_value, (620, 195))
        
        speed_label = small_font.render("HIZ:", True, WHITE)
        screen.blit(speed_label, (620, 230))
        speed_text = small_font.render(f"x{speed_multiplier:.2f}", True, CYAN)
        screen.blit(speed_text, (620, 255))
        
        char_label = small_font.render("KARAKTER:", True, WHITE)
        screen.blit(char_label, (620, 290))
        pygame.draw.rect(screen, (50, 50, 50), (640, 320, 80, 80))
        pygame.draw.rect(screen, CYAN, (640, 320, 80, 80), 2)
        player.character.draw_func(screen, 655, 335, 50)
        
        score_label = font.render("SKOR", True, WHITE)
        screen.blit(score_label, (700 - score_label.get_width() // 2, 420))
        score_value = font_large.render(str(player.score), True, YELLOW)
        screen.blit(score_value, (700 - score_value.get_width() // 2, 450))
        
        lives_label = small_font.render("CANLAR:", True, WHITE)
        screen.blit(lives_label, (620, 520))
        draw_hearts(630, 550, player.lives, max_lives)
        
        if username in user_data:
            high_label = small_font.render("EN YUKSEK:", True, WHITE)
            screen.blit(high_label, (620, 600))
            high_value = font.render(str(user_data[username]['high_score']), True, CYAN)
            screen.blit(high_value, (620, 625))
        
        if not game_over:
            pause_button.draw(screen)
        
        if paused:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((10, 10, 30))
            screen.blit(overlay, (0, 0))
            
            border_rect = pygame.Rect(200, 180, 400, 350)
            pygame.draw.rect(screen, CYAN, border_rect, 5)
            pygame.draw.rect(screen, BLACK, border_rect.inflate(10, 10), 3)
            
            pause_text = font_large.render("DURAKLAMA", True, YELLOW)
            screen.blit(pause_text, (WIDTH // 2 - pause_text.get_width() // 2, 220))
            
            resume_button.draw(screen)
            menu_button.draw(screen)
        
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((10, 10, 30))
            screen.blit(overlay, (0, 0))
            
            border_rect = pygame.Rect(200, 150, 400, 400)
            pygame.draw.rect(screen, RED, border_rect, 5)
            pygame.draw.rect(screen, BLACK, border_rect.inflate(10, 10), 3)
            
            game_over_text = font_large.render("GAME OVER", True, RED)
            screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, 200))
            
            final_score_label = font.render("SKOR:", True, WHITE)
            screen.blit(final_score_label, (WIDTH // 2 - final_score_label.get_width() // 2, 260))
            final_score_text = font_large.render(str(player.score), True, YELLOW)
            screen.blit(final_score_text, (WIDTH // 2 - final_score_text.get_width() // 2, 290))
            
            if username in user_data and player.score == user_data[username]['high_score']:
                if player.score > 0:
                    new_record_text = font.render("YENI REKOR!", True, CYAN)
                    for offset in [(2, 2), (-2, -2), (2, -2), (-2, 2)]:
                        glow = font.render("YENI REKOR!", True, (0, 100, 100))
                        screen.blit(glow, (WIDTH // 2 - new_record_text.get_width() // 2 + offset[0], 335 + offset[1]))
                    screen.blit(new_record_text, (WIDTH // 2 - new_record_text.get_width() // 2, 335))
            
            restart_button.draw(screen)
            menu_button.draw(screen)
        
        pygame.display.flip()
        clock.tick(FPS)
    
    return False

def main():
    user_data = load_user_data()
    while True:
        result = main_menu(user_data)
        username, character_name, difficulty = result
        if username is None:
            break
        continue_playing = game_loop(username, character_name, difficulty, user_data)
        if not continue_playing:
            break
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
