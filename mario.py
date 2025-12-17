import pygame
import sys
import random
import json
import os
from datetime import datetime

pygame.init()

# Ekran ayarları
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
TILE_SIZE = 40
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Super Mario - Pixel Edition")
clock = pygame.time.Clock()

# Font
try:
    COURIER_FONT = pygame.font.SysFont("courier", 24, bold=True)
    COURIER_FONT_SMALL = pygame.font.SysFont("courier", 18, bold=True)
    COURIER_FONT_LARGE = pygame.font.SysFont("courier", 36, bold=True)
    COURIER_FONT_XLARGE = pygame.font.SysFont("courier", 48, bold=True)
    COURIER_FONT_XXLARGE = pygame.font.SysFont("courier", 72, bold=True)
except:
    COURIER_FONT = pygame.font.Font(None, 24)
    COURIER_FONT_SMALL = pygame.font.Font(None, 18)
    COURIER_FONT_LARGE = pygame.font.Font(None, 36)
    COURIER_FONT_XLARGE = pygame.font.Font(None, 48)
    COURIER_FONT_XXLARGE = pygame.font.Font(None, 72)

# Renkler
SKY_BLUE = (107, 140, 255)
GROUND_BROWN = (139, 69, 19)
BRICK_RED = (180, 50, 50)
QUESTION_YELLOW = (255, 200, 0)
GREEN = (0, 200, 0)
PIPE_GREEN = (34, 139, 34)
PIPE_DARK = (25, 100, 25)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
DARK_RED = (180, 0, 0)
GOLD = (255, 215, 0)
ORANGE = (255, 140, 0)
BLUE = (0, 100, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (50, 50, 50)
LIGHT_GRAY = (200, 200, 200)
BROWN = (101, 67, 33)
LIGHT_BROWN = (139, 90, 43)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
PINK = (255, 192, 203)
LIGHT_BLUE = (173, 216, 230)

# Oyun durumları
SMALL = 0
BIG = 1
FIRE = 2

# Oyun modları
MENU = "menu"
USER_SELECT = "user_select"
MODE_SELECT = "mode_select"
LEVEL_SELECT = "level_select"
PLAYING = "playing"
PAUSED = "paused"
LEVEL_COMPLETE = "level_complete"
GAME_OVER = "game_over"
GAME_COMPLETE = "game_complete"

# Kayıt dosyası
SAVE_FILE = "mario_save.json"

class SaveManager:
    @staticmethod
    def load_users():
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    @staticmethod
    def save_users(users):
        with open(SAVE_FILE, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=2, ensure_ascii=False)
    
    @staticmethod
    def create_user(username):
        users = SaveManager.load_users()
        if username not in users:
            users[username] = {
                'high_score': 0,
                'coins_collected': 0,
                'levels_completed': 0,
                'max_level_unlocked': 1,
                'created_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'play_time': 0
            }
            SaveManager.save_users(users)
        return users[username]
    
    @staticmethod
    def update_user(username, data):
        users = SaveManager.load_users()
        if username in users:
            users[username].update(data)
            SaveManager.save_users(users)

class ParticleEffect:
    def __init__(self, x, y, color, effect_type='coin'):
        self.particles = []
        self.effect_type = effect_type
        
        if effect_type == 'coin':
            for _ in range(8):
                angle = random.uniform(0, 360)
                speed = random.uniform(2, 5)
                self.particles.append({
                    'x': x,
                    'y': y,
                    'vx': speed * pygame.math.Vector2(1, 0).rotate(angle).x,
                    'vy': speed * pygame.math.Vector2(1, 0).rotate(angle).y - 2,
                    'life': 30,
                    'color': color
                })
        elif effect_type == 'enemy_death':
            for _ in range(12):
                angle = random.uniform(0, 360)
                speed = random.uniform(3, 7)
                self.particles.append({
                    'x': x,
                    'y': y,
                    'vx': speed * pygame.math.Vector2(1, 0).rotate(angle).x,
                    'vy': speed * pygame.math.Vector2(1, 0).rotate(angle).y - 3,
                    'life': 40,
                    'color': color
                })
    
    def update(self):
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.3
            p['life'] -= 1
        self.particles = [p for p in self.particles if p['life'] > 0]
    
    def draw(self, screen, camera):
        for p in self.particles:
            alpha = int((p['life'] / 40) * 255)
            size = max(2, int(p['life'] / 10))
            pos = (int(p['x'] + camera.camera.x), int(p['y'] + camera.camera.y))
            pygame.draw.circle(screen, p['color'], pos, size)
    
    def is_finished(self):
        return len(self.particles) == 0

class Camera:
    def __init__(self, width, height):
        self.camera = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height

    def apply(self, entity):
        return entity.rect.move(self.camera.topleft)

    def update(self, target):
        if hasattr(target, 'rect'):
            x = -target.rect.centerx + SCREEN_WIDTH // 2
            y = -target.rect.centery + SCREEN_HEIGHT // 2
        else:
            x = -target.centerx + SCREEN_WIDTH // 2
            y = -target.centery + SCREEN_HEIGHT // 2
        
        x = min(0, x)
        x = max(-(self.width - SCREEN_WIDTH), x)
        y = max(-(self.height - SCREEN_HEIGHT), y)
        y = min(0, y)
        
        self.camera = pygame.Rect(x, y, self.width, self.height)

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, player_num=1):
        super().__init__()
        self.player_num = player_num
        self.state = SMALL
        self.width = 32
        self.height = 40
        self.create_image()
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.vel_x = 0
        self.vel_y = 0
        self.speed = 5
        self.max_speed = 8
        self.acceleration = 0.5
        self.jump_power = 13
        self.gravity = 0.6
        self.on_ground = False
        self.direction = 1
        
        self.score = 0
        self.coins = 0
        self.lives = 3
        self.invincible = False
        self.invincible_timer = 0
        self.animation_frame = 0
        self.animation_counter = 0
        
    def create_image(self):
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        if self.state == SMALL:
            color = RED if self.player_num == 1 else BLUE
            dark_color = DARK_RED if self.player_num == 1 else (0, 50, 180)
            
            pygame.draw.rect(self.image, color, (8, 4, 16, 8))
            pygame.draw.rect(self.image, dark_color, (4, 8, 24, 4))
            pygame.draw.rect(self.image, (255, 220, 177), (8, 12, 16, 12))
            pygame.draw.rect(self.image, BLACK, (10, 14, 4, 4))
            pygame.draw.rect(self.image, BLACK, (18, 14, 4, 4))
            pygame.draw.rect(self.image, (80, 40, 0), (12, 20, 8, 3))
            pygame.draw.rect(self.image, color, (8, 24, 16, 10))
            pygame.draw.rect(self.image, BLUE if self.player_num == 1 else GREEN, (6, 26, 4, 6))
            pygame.draw.rect(self.image, BLUE if self.player_num == 1 else GREEN, (22, 26, 4, 6))
            pygame.draw.rect(self.image, (255, 220, 177), (4, 26, 4, 8))
            pygame.draw.rect(self.image, (255, 220, 177), (24, 26, 4, 8))
            pygame.draw.rect(self.image, BLUE if self.player_num == 1 else GREEN, (10, 34, 5, 6))
            pygame.draw.rect(self.image, BLUE if self.player_num == 1 else GREEN, (17, 34, 5, 6))
            
        elif self.state == BIG:
            color = RED if self.player_num == 1 else BLUE
            dark_color = DARK_RED if self.player_num == 1 else (0, 50, 180)
            pants_color = BLUE if self.player_num == 1 else GREEN
            
            pygame.draw.rect(self.image, color, (8, 4, 16, 10))
            pygame.draw.rect(self.image, dark_color, (4, 10, 24, 4))
            pygame.draw.rect(self.image, (255, 220, 177), (8, 14, 16, 16))
            pygame.draw.rect(self.image, BLACK, (10, 18, 4, 4))
            pygame.draw.rect(self.image, BLACK, (18, 18, 4, 4))
            pygame.draw.rect(self.image, (80, 40, 0), (12, 24, 8, 3))
            pygame.draw.rect(self.image, color, (6, 30, 20, 16))
            pygame.draw.rect(self.image, pants_color, (4, 34, 6, 10))
            pygame.draw.rect(self.image, pants_color, (22, 34, 6, 10))
            pygame.draw.rect(self.image, (255, 220, 177), (2, 34, 4, 10))
            pygame.draw.rect(self.image, (255, 220, 177), (26, 34, 4, 10))
            pygame.draw.rect(self.image, pants_color, (8, 46, 6, 8))
            pygame.draw.rect(self.image, pants_color, (18, 46, 6, 8))
            
        elif self.state == FIRE:
            pygame.draw.rect(self.image, ORANGE, (8, 4, 16, 10))
            pygame.draw.rect(self.image, (200, 100, 0), (4, 10, 24, 4))
            pygame.draw.rect(self.image, (255, 220, 177), (8, 14, 16, 16))
            pygame.draw.rect(self.image, BLACK, (10, 18, 4, 4))
            pygame.draw.rect(self.image, BLACK, (18, 18, 4, 4))
            pygame.draw.rect(self.image, (80, 40, 0), (12, 24, 8, 3))
            pygame.draw.rect(self.image, ORANGE, (6, 30, 20, 16))
            pygame.draw.rect(self.image, WHITE, (4, 34, 6, 10))
            pygame.draw.rect(self.image, WHITE, (22, 34, 6, 10))
            pygame.draw.rect(self.image, (255, 220, 177), (2, 34, 4, 10))
            pygame.draw.rect(self.image, (255, 220, 177), (26, 34, 4, 10))
            pygame.draw.rect(self.image, WHITE, (8, 46, 6, 8))
            pygame.draw.rect(self.image, WHITE, (18, 46, 6, 8))
    
    def update(self, tiles, enemies, items, pipes, keys_dict):
        keys = pygame.key.get_pressed()
        
        left_key = keys[keys_dict['left']]
        right_key = keys[keys_dict['right']]
        jump_key = keys[keys_dict['jump']]
        
        self.animation_counter += 1
        if self.animation_counter > 10:
            self.animation_counter = 0
            self.animation_frame = (self.animation_frame + 1) % 2
        
        if left_key:
            self.vel_x -= self.acceleration
            if self.vel_x < -self.max_speed:
                self.vel_x = -self.max_speed
            self.direction = -1
        elif right_key:
            self.vel_x += self.acceleration
            if self.vel_x > self.max_speed:
                self.vel_x = self.max_speed
            self.direction = 1
        else:
            if self.vel_x > 0:
                self.vel_x -= 0.3
                if self.vel_x < 0:
                    self.vel_x = 0
            elif self.vel_x < 0:
                self.vel_x += 0.3
                if self.vel_x > 0:
                    self.vel_x = 0
        
        if jump_key and self.on_ground:
            self.vel_y = -self.jump_power
            self.on_ground = False
        
        self.vel_y += self.gravity
        if self.vel_y > 15:
            self.vel_y = 15
        
        self.rect.x += self.vel_x
        self.check_collision_x(tiles, pipes)
        
        self.rect.y += self.vel_y
        self.on_ground = False
        self.check_collision_y(tiles, pipes)
        
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            if self.invincible_timer == 0:
                self.invincible = False
        
        if self.rect.top > SCREEN_HEIGHT + 200:
            self.die()

    def check_coin_to_life(self):
        if self.coins >= 3 and self.lives < 3:
            self.coins -= 3
            self.lives += 1
            return True
        return False        
    
    def check_collision_x(self, tiles, pipes):
        for tile in tiles:
            if self.rect.colliderect(tile.rect):
                if self.vel_x > 0:
                    self.rect.right = tile.rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right
        
        for pipe in pipes:
            if self.rect.colliderect(pipe.rect):
                if self.vel_x > 0:
                    self.rect.right = pipe.rect.left
                elif self.vel_x < 0:
                    self.rect.left = pipe.rect.right
    
    def check_collision_y(self, tiles, pipes):
        for tile in tiles:
            if self.rect.colliderect(tile.rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = tile.rect.bottom
                    self.vel_y = 0
                    if tile.type == 'question' and not tile.hit:
                        tile.hit_by_player(self)
        
        for pipe in pipes:
            if self.rect.colliderect(pipe.rect):
                if self.vel_y > 0:
                    self.rect.bottom = pipe.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = pipe.rect.bottom
                    self.vel_y = 0
    
    def grow(self):
        if self.state == SMALL:
            self.state = BIG
            old_bottom = self.rect.bottom
            self.height = 60
            self.create_image()
            self.rect = self.image.get_rect()
            self.rect.bottom = old_bottom
    
    def get_fire_power(self):
        self.state = FIRE
        old_bottom = self.rect.bottom
        self.height = 60
        self.create_image()
        self.rect = self.image.get_rect()
        self.rect.bottom = old_bottom
    
    def get_star(self):
        self.invincible = True
        self.invincible_timer = 300
    
    def hit(self, game=None):
        if self.invincible:
            return
        
        if self.state == FIRE:
            self.state = BIG
            self.create_image()
        elif self.state == BIG:
            self.state = SMALL
            old_bottom = self.rect.bottom
            self.height = 40
            self.create_image()
            self.rect = self.image.get_rect()
            self.rect.bottom = old_bottom
        else:
            self.die(game)  # ← game parametresi eklendi
    
    def die(self, game=None):  # ← game parametresi eklendi
        self.lives -= 1
        
        # CHECKPOINT KONTROLÜ - DÜZELTİLMİŞ VERSİYON
        if game and game.last_activated_checkpoint and game.last_activated_checkpoint.activated:  # ← BU SATIRI EKLE
            # Son aktif checkpoint'e dön
            checkpoint = game.last_activated_checkpoint
            self.rect.x = checkpoint.rect.x + 50
            self.rect.y = checkpoint.rect.y - self.height
            print(f"Checkpoint'ten yeniden doğdunuz: ({self.rect.x}, {self.rect.y})")
        else:
            # Başlangıç noktasına dön
            self.rect.x = game.initial_spawn_x if game else 100
            self.rect.y = game.initial_spawn_y if game else 300
            print("Başlangıç noktasına döndünüz")
        
        self.vel_x = 0
        self.vel_y = 0
        self.state = SMALL
        self.create_image()
        
        # 5 coin = 1 can (mevcut mantık)
        if self.coins >= 5:
            self.coins -= 5
            self.lives += 1

class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, tile_type):
        super().__init__()
        self.type = tile_type
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.hit = False
        self.bounce_offset = 0
        self.bouncing = False
        self.coin_created = False
        self.draw_tile()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
    
    def draw_tile(self):
        if self.type == 'ground':
            self.image.fill(GROUND_BROWN)
            pygame.draw.rect(self.image, BROWN, (0, 0, TILE_SIZE, TILE_SIZE), 2)
            pygame.draw.rect(self.image, LIGHT_BROWN, (4, 4, TILE_SIZE-8, TILE_SIZE-8), 1)
            for i in range(5):
                for j in range(5):
                    if random.random() > 0.7:
                        pygame.draw.rect(self.image, (120, 80, 50), (i*8, j*8, 2, 2))
        
        elif self.type == 'brick':
            self.image.fill(BRICK_RED)
            for i in range(2):
                for j in range(2):
                    pygame.draw.rect(self.image, (160, 40, 40), (j*20, i*20, 18, 18))
                    pygame.draw.rect(self.image, (200, 60, 60), (j*20+2, i*20+2, 14, 14))
            pygame.draw.rect(self.image, (100, 30, 30), (0, 0, TILE_SIZE, TILE_SIZE), 2)
        
        elif self.type == 'question':
            if not self.hit:
                self.image.fill(QUESTION_YELLOW)
                pygame.draw.rect(self.image, GOLD, (2, 2, TILE_SIZE-4, TILE_SIZE-4))
                pygame.draw.rect(self.image, ORANGE, (0, 0, TILE_SIZE, TILE_SIZE), 2)
                
                pygame.draw.circle(self.image, GOLD, (TILE_SIZE//2, TILE_SIZE//2), 10)
                pygame.draw.circle(self.image, YELLOW, (TILE_SIZE//2, TILE_SIZE//2), 8)
                pygame.draw.circle(self.image, GOLD, (TILE_SIZE//2, TILE_SIZE//2), 4)
            else:
                self.image.fill(GROUND_BROWN)
                pygame.draw.rect(self.image, BROWN, (0, 0, TILE_SIZE, TILE_SIZE), 2)
    
    def hit_by_player(self, player):
        if self.type == 'question' and not self.hit:
            self.hit = True
            self.bouncing = True
            self.draw_tile()
            
            # ← BURAYA EKLE: Coin ver
            #player.coins += 1
            #player.score += 200
            
            return 'coin'
        return None

    
    def update(self):
        if self.bouncing:
            if self.bounce_offset < 10:
                self.bounce_offset += 2
                self.rect.y -= 2
            else:
                self.bouncing = False
                self.rect.y += self.bounce_offset
                self.bounce_offset = 0

class StairPlatform:
    """Merdiven şeklinde yükselen/alçalan platform grubu"""
    def __init__(self, start_x, start_y, steps, direction='up'):
        """
        start_x, start_y: Başlangıç konumu
        steps: Basamak sayısı
        direction: 'up' (yükseliyor) veya 'down' (alçalıyor)
        """
        self.tiles = []
        
        for i in range(steps):
            x = start_x + (i * TILE_SIZE)
            
            if direction == 'up':
                y = start_y - (i * TILE_SIZE)
            else:  # down
                y = start_y + (i * TILE_SIZE)
            
            # Her basamağı zemine kadar doldur
            current_y = y
            while current_y < SCREEN_HEIGHT - TILE_SIZE:
                tile = Tile(x, current_y, 'brick')
                self.tiles.append(tile)
                current_y += TILE_SIZE
    
    def add_to_group(self, tile_group):
        """Tile'ları oyun grubuna ekle"""
        for tile in self.tiles:
            tile_group.add(tile)

class Pipe(pygame.sprite.Sprite):
    def __init__(self, x, y, height):
        super().__init__()
        self.width = TILE_SIZE * 2
        self.height = height * TILE_SIZE
        self.image = pygame.Surface((self.width, self.height))
        
        self.image.fill(PIPE_GREEN)
        pygame.draw.rect(self.image, PIPE_DARK, (0, 0, self.width, self.height), 3)
        pygame.draw.line(self.image, PIPE_DARK, (self.width//2, 0), (self.width//2, self.height), 2)
        pygame.draw.rect(self.image, PIPE_GREEN, (0, 0, self.width, 10))
        pygame.draw.rect(self.image, PIPE_DARK, (0, 0, self.width, 10), 2)
        
        for i in range(0, self.height, 10):
            if i % 20 == 0:
                pygame.draw.line(self.image, (0, 160, 0), (5, i), (self.width-5, i), 1)
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Castle(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.width = TILE_SIZE * 4
        self.height = TILE_SIZE * 5
        self.image = pygame.Surface((self.width, self.height))
        
        self.image.fill(GRAY)
        pygame.draw.rect(self.image, DARK_GRAY, (0, 0, self.width, self.height), 3)
        pygame.draw.rect(self.image, RED, (self.width//4, self.height//2, self.width//2, self.height//2))
        pygame.draw.rect(self.image, (100, 100, 100), (self.width//3, self.height//3, self.width//3, self.height//3))
        pygame.draw.rect(self.image, RED, (self.width//2 - 5, 0, 10, 30))
        pygame.draw.rect(self.image, (255, 0, 0), (self.width//2, 5, 20, 15))
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type):
        super().__init__()
        self.type = enemy_type
        self.animation_frame = 0
        self.animation_counter = 0
        
        if enemy_type == 'goomba':
            self.width = 32
            self.height = 32
            self.speed = 1.5
            self.create_goomba()
        elif enemy_type == 'koopa':
            self.width = 32
            self.height = 44
            self.speed = 1
            self.create_koopa()
        elif enemy_type == 'flying':
            self.width = 32
            self.height = 32
            self.speed = 2
            self.create_flying()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.vel_x = -self.speed
        self.vel_y = 0
        self.gravity = 0.6
        self.alive = True
        self.fly_counter = 0
        self.fly_direction = 1
    
    def create_goomba(self):
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        pygame.draw.ellipse(self.image, BROWN, (4, 8, 24, 16))
        pygame.draw.ellipse(self.image, (80, 50, 20), (4, 4, 24, 16))
        
        pygame.draw.circle(self.image, WHITE, (12, 14), 5)
        pygame.draw.circle(self.image, WHITE, (20, 14), 5)
        pygame.draw.circle(self.image, BLACK, (12, 14), 3)
        pygame.draw.circle(self.image, BLACK, (20, 14), 3)
        
        pygame.draw.line(self.image, BLACK, (8, 10), (14, 12), 2)
        pygame.draw.line(self.image, BLACK, (24, 10), (18, 12), 2)
        
        pygame.draw.ellipse(self.image, BROWN, (4, 22, 10, 10))
        pygame.draw.ellipse(self.image, BROWN, (18, 22, 10, 10))
    
    def create_koopa(self):
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        pygame.draw.ellipse(self.image, GREEN, (2, 18, 28, 24))
        pygame.draw.ellipse(self.image, (0, 150, 0), (6, 22, 20, 16))
        pygame.draw.circle(self.image, YELLOW, (16, 30), 6)
        
        pygame.draw.ellipse(self.image, (150, 200, 100), (8, 6, 16, 18))
        
        pygame.draw.circle(self.image, WHITE, (12, 14), 4)
        pygame.draw.circle(self.image, WHITE, (20, 14), 4)
        pygame.draw.circle(self.image, BLACK, (12, 14), 2)
        pygame.draw.circle(self.image, BLACK, (20, 14), 2)
        
        pygame.draw.rect(self.image, (150, 200, 100), (6, 40, 6, 4))
        pygame.draw.rect(self.image, (150, 200, 100), (20, 40, 6, 4))
    
    def create_flying(self):
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        pygame.draw.ellipse(self.image, PURPLE, (4, 4, 24, 24))
        pygame.draw.ellipse(self.image, (100, 0, 100), (8, 8, 16, 16))
        
        pygame.draw.circle(self.image, WHITE, (12, 12), 4)
        pygame.draw.circle(self.image, WHITE, (20, 12), 4)
        pygame.draw.circle(self.image, RED, (12, 12), 2)
        pygame.draw.circle(self.image, RED, (20, 12), 2)
        
        if self.animation_frame == 0:
            pygame.draw.ellipse(self.image, PINK, (0, 10, 12, 8))
            pygame.draw.ellipse(self.image, PINK, (20, 10, 12, 8))
        else:
            pygame.draw.ellipse(self.image, PINK, (2, 8, 10, 12))
            pygame.draw.ellipse(self.image, PINK, (20, 8, 10, 12))
    
    def update(self, tiles, pipes):
        if not self.alive:
            return
        
        self.animation_counter += 1
        if self.animation_counter > 15:
            self.animation_counter = 0
            self.animation_frame = (self.animation_frame + 1) % 2
            if self.type == 'flying':
                self.create_flying()
        
        if self.type == 'flying':
            self.fly_counter += 1
            if self.fly_counter > 30:
                self.fly_counter = 0
                self.fly_direction *= -1
            
            self.rect.y += self.fly_direction * 1
        
        self.rect.x += self.vel_x
        
        if self.type != 'flying':
            self.vel_y += self.gravity
            if self.vel_y > 15:
                self.vel_y = 15
            
            self.rect.y += self.vel_y
        
        for tile in tiles:
            if self.rect.colliderect(tile.rect):
                if self.vel_y > 0 and self.type != 'flying':
                    self.rect.bottom = tile.rect.top
                    self.vel_y = 0
                elif self.vel_x > 0:
                    self.rect.right = tile.rect.left
                    self.vel_x = -self.speed
                elif self.vel_x < 0:
                    self.rect.left = tile.rect.right
                    self.vel_x = self.speed
        
        for pipe in pipes:
            if self.rect.colliderect(pipe.rect):
                if self.vel_x > 0:
                    self.rect.right = pipe.rect.left
                    self.vel_x = -self.speed
                elif self.vel_x < 0:
                    self.rect.left = pipe.rect.right
                    self.vel_x = self.speed

class Item(pygame.sprite.Sprite):
    def __init__(self, x, y, item_type):
        super().__init__()
        self.type = item_type
        self.size = 30
        self.animation_frame = 0
        self.animation_counter = 0
        self.vel_x = 2 if item_type in ['mushroom', 'flower'] else 0
        self.vel_y = -5 if item_type == 'coin' else 0
        self.gravity = 0.5 if item_type in ['mushroom', 'flower'] else 0.5
        self.on_ground = False
        self.lifetime = 0
        self.created_from_block = item_type == 'coin'
        self.create_item()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y - 50
        
    def create_item(self):
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        if self.type == 'coin':
            pygame.draw.circle(self.image, GOLD, (15, 15), 12)
            pygame.draw.circle(self.image, YELLOW, (15, 15), 10)
            pygame.draw.circle(self.image, GOLD, (15, 15), 6)
            font = COURIER_FONT_SMALL
            text = font.render('C', True, ORANGE)
            self.image.blit(text, (10, 8))
            
        elif self.type == 'mushroom':
            pygame.draw.ellipse(self.image, RED, (3, 10, 24, 16))
            pygame.draw.circle(self.image, RED, (15, 12), 12)
            pygame.draw.circle(self.image, WHITE, (10, 8), 5)
            pygame.draw.circle(self.image, WHITE, (20, 8), 5)
            pygame.draw.rect(self.image, WHITE, (11, 18, 8, 10))
            
        elif self.type == 'star':
            points = []
            for i in range(10):
                angle = i * 36 - 90
                if i % 2 == 0:
                    r = 14
                else:
                    r = 7
                x = 15 + r * pygame.math.Vector2(1, 0).rotate(angle).x
                y = 15 + r * pygame.math.Vector2(1, 0).rotate(angle).y
                points.append((x, y))
            pygame.draw.polygon(self.image, GOLD, points)
            pygame.draw.polygon(self.image, YELLOW, points, 2)
            
        elif self.type == 'flower':
            pygame.draw.circle(self.image, ORANGE, (15, 12), 10)
            pygame.draw.circle(self.image, RED, (10, 8), 4)
            pygame.draw.circle(self.image, RED, (20, 8), 4)
            pygame.draw.circle(self.image, RED, (10, 16), 4)
            pygame.draw.circle(self.image, RED, (20, 16), 4)
            pygame.draw.circle(self.image, YELLOW, (15, 12), 5)
            pygame.draw.rect(self.image, GREEN, (13, 22, 4, 8))

    def update(self, tiles, pipes):
        self.animation_counter += 1
        if self.animation_counter > 10:
            self.animation_counter = 0
            self.animation_frame = (self.animation_frame + 1) % 4
        
        if self.type == 'coin':
            self.rect.y += self.vel_y
            self.vel_y += self.gravity
            self.lifetime += 1
            if self.lifetime > 60:
                self.kill()
        elif self.type in ['mushroom', 'flower']:
            self.rect.x += self.vel_x
            self.vel_y += self.gravity
            if self.vel_y > 10:
                self.vel_y = 10
            self.rect.y += self.vel_y
            
            self.on_ground = False
            for tile in tiles:
                if self.rect.colliderect(tile.rect):
                    if self.vel_y > 0:
                        self.rect.bottom = tile.rect.top
                        self.vel_y = 0
                        self.on_ground = True
                    elif self.vel_x > 0:
                        self.rect.right = tile.rect.left
                        self.vel_x = -2
                    elif self.vel_x < 0:
                        self.rect.left = tile.rect.right
                        self.vel_x = 2
            
            for pipe in pipes:
                if self.rect.colliderect(pipe.rect):
                    if self.vel_x > 0:
                        self.rect.right = pipe.rect.left
                        self.vel_x = -2
                    elif self.vel_x < 0:
                        self.rect.left = pipe.rect.right
                        self.vel_x = 2

class Flag(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((60, 240), pygame.SRCALPHA)
        
        pygame.draw.rect(self.image, (200, 200, 200), (8, 0, 8, 240))
        pygame.draw.rect(self.image, WHITE, (10, 0, 4, 240))
        pygame.draw.circle(self.image, GOLD, (12, 8), 8)
        
        for i in range(5):
            color = GREEN if i % 2 == 0 else WHITE
            pygame.draw.rect(self.image, color, (16, 20 + i*20, 40, 20))
        
        pygame.draw.polygon(self.image, GREEN, [(16, 20), (56, 70), (16, 120)])
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Cloud(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((80, 40), pygame.SRCALPHA)
        
        pygame.draw.circle(self.image, WHITE, (20, 25), 15)
        pygame.draw.circle(self.image, WHITE, (40, 20), 18)
        pygame.draw.circle(self.image, WHITE, (60, 25), 15)
        pygame.draw.ellipse(self.image, WHITE, (15, 20, 50, 20))
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = random.uniform(0.2, 0.5)
    
    def update(self):
        self.rect.x -= self.speed
        if self.rect.right < 0:
            self.rect.left = SCREEN_WIDTH

class Butterfly(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        self.colors = [PINK, PURPLE, YELLOW, LIGHT_BLUE]
        self.color = random.choice(self.colors)
        self.wing_position = 0
        self.animation_counter = 0
        self.create_butterfly()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed_x = random.uniform(1, 2)
        self.speed_y = random.uniform(-0.5, 0.5)
        self.direction = 1
    
    def create_butterfly(self):
        self.image.fill((0, 0, 0, 0))
        
        wing_height = 5 + self.wing_position
        pygame.draw.ellipse(self.image, self.color, (0, 5, 10, wing_height))
        pygame.draw.ellipse(self.image, self.color, (10, 5, 10, wing_height))
        
        pygame.draw.rect(self.image, BLACK, (8, 8, 4, 8))
        
        pygame.draw.line(self.image, BLACK, (9, 8), (5, 3), 1)
        pygame.draw.line(self.image, BLACK, (11, 8), (15, 3), 1)
    
    def update(self):
        self.animation_counter += 1
        if self.animation_counter > 5:
            self.animation_counter = 0
            self.wing_position = (self.wing_position + 1) % 4
            self.create_butterfly()
        
        self.rect.x += self.speed_x * self.direction
        self.rect.y += self.speed_y
        
        if random.random() < 0.02:
            self.direction *= -1
        if random.random() < 0.03:
            self.speed_y = random.uniform(-0.5, 0.5)
        
        if self.rect.right > SCREEN_WIDTH or self.rect.left < 0:
            self.direction *= -1
        if self.rect.top < 0 or self.rect.bottom > SCREEN_HEIGHT // 2:
            self.speed_y *= -1

class Bee(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        self.wing_position = 0
        self.animation_counter = 0
        self.create_bee()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed_x = random.uniform(1.5, 2.5)
        self.speed_y = random.uniform(-0.3, 0.3)
        self.direction = 1
    
    def create_bee(self):
        self.image.fill((0, 0, 0, 0))
        
        pygame.draw.ellipse(self.image, YELLOW, (2, 5, 16, 10))
        pygame.draw.ellipse(self.image, BLACK, (2, 5, 16, 10), 2)
        
        pygame.draw.line(self.image, BLACK, (6, 7), (6, 13), 2)
        pygame.draw.line(self.image, BLACK, (10, 7), (10, 13), 2)
        pygame.draw.line(self.image, BLACK, (14, 7), (14, 13), 2)
        
        wing_y = 3 + self.wing_position
        pygame.draw.ellipse(self.image, LIGHT_BLUE, (0, wing_y, 8, 6))
        pygame.draw.ellipse(self.image, LIGHT_BLUE, (12, wing_y, 8, 6))
        
        pygame.draw.circle(self.image, BLACK, (14, 8), 2)
        pygame.draw.line(self.image, BLACK, (18, 10), (20, 8), 2)
    
    def update(self):
        self.animation_counter += 1
        if self.animation_counter > 3:
            self.animation_counter = 0
            self.wing_position = (self.wing_position + 1) % 3
            self.create_bee()
        
        self.rect.x += self.speed_x * self.direction
        self.rect.y += self.speed_y
        
        if random.random() < 0.03:
            self.direction *= -1
        if random.random() < 0.04:
            self.speed_y = random.uniform(-0.3, 0.3)
        
        if self.rect.right > SCREEN_WIDTH or self.rect.left < 0:
            self.direction *= -1
        if self.rect.top < 0 or self.rect.bottom > SCREEN_HEIGHT // 2:
            self.speed_y *= -1

class Flower(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((20, 30), pygame.SRCALPHA)
        self.colors = [RED, PINK, YELLOW, PURPLE]
        self.color = random.choice(self.colors)
        self.create_flower()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.wobble = 0
        self.wobble_direction = 1
    
    def create_flower(self):
        self.image.fill((0, 0, 0, 0))
        
        pygame.draw.rect(self.image, GREEN, (9, 10, 2, 20))
        pygame.draw.ellipse(self.image, GREEN, (2, 15, 8, 5))
        pygame.draw.ellipse(self.image, GREEN, (10, 15, 8, 5))
        
        for i in range(8):
            angle = i * 45
            x = 10 + 8 * pygame.math.Vector2(1, 0).rotate(angle).x
            y = 10 + 8 * pygame.math.Vector2(1, 0).rotate(angle).y
            pygame.draw.circle(self.image, self.color, (int(x), int(y)), 4)
        
        pygame.draw.circle(self.image, YELLOW, (10, 10), 5)
    
    def update(self):
        pass

class BackgroundDecoration(pygame.sprite.Sprite):
    """Sabit konumda duran arka plan süslemeleri"""
    def __init__(self, x, y, deco_type):
        super().__init__()
        self.type = deco_type
        self.x = x  # Dünya koordinatı
        self.y = y
        self.create_decoration()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.bottom = y  # ✅ BOTTOM KULLAN (daha doğru hizalama)
    
    def create_decoration(self):
        if self.type == 'grass':
            self.image = pygame.Surface((30, 20), pygame.SRCALPHA)
            # Çimen çiz - DAHA DOĞAL
            colors = [GREEN, (0, 180, 0), (0, 160, 0)]
            for i in range(6):
                x = i * 5 + random.randint(-2, 2)
                height = random.randint(12, 18)
                color = random.choice(colors)
                pygame.draw.line(self.image, color, (x, 20), (x, 20 - height), 2)
        
        elif self.type == 'small_flower':
            self.image = pygame.Surface((20, 30), pygame.SRCALPHA)  # ✅ Yükseklik artırıldı
            colors = [RED, PINK, YELLOW, PURPLE, ORANGE]
            color = random.choice(colors)
            
            # Sap - daha uzun
            pygame.draw.rect(self.image, GREEN, (9, 10, 2, 20))
            
            # Çiçek
            pygame.draw.circle(self.image, color, (10, 8), 6)
            pygame.draw.circle(self.image, YELLOW, (10, 8), 3)
        
        elif self.type == 'bush':
            self.image = pygame.Surface((50, 35), pygame.SRCALPHA)  # ✅ Yükseklik artırıldı
            # Çalı çiz - zemine oturuyor
            pygame.draw.ellipse(self.image, GREEN, (5, 15, 15, 20))
            pygame.draw.ellipse(self.image, GREEN, (15, 10, 20, 25))
            pygame.draw.ellipse(self.image, GREEN, (30, 15, 15, 20))
            pygame.draw.ellipse(self.image, (0, 150, 0), (8, 18, 12, 16))
            pygame.draw.ellipse(self.image, (0, 150, 0), (18, 13, 16, 20))
            pygame.draw.ellipse(self.image, (0, 150, 0), (33, 18, 12, 16))

class Princess(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.width = 50
        self.height = 70
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.animation_frame = 0
        self.animation_counter = 0
        self.create_princess()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
    
    def create_princess(self):
        self.image.fill((0, 0, 0, 0))
        pygame.draw.polygon(self.image, GOLD, [(15, 8), (20, 15), (25, 8), (30, 15), (35, 8), (35, 18), (15, 18)])
        pygame.draw.circle(self.image, RED, (20, 12), 2)
        pygame.draw.circle(self.image, RED, (25, 10), 2)
        pygame.draw.circle(self.image, RED, (30, 12), 2)
        pygame.draw.ellipse(self.image, YELLOW, (12, 15, 26, 20))
        pygame.draw.ellipse(self.image, (255, 220, 177), (15, 18, 20, 22))
        pygame.draw.circle(self.image, (0, 150, 255), (20, 26), 3)
        pygame.draw.circle(self.image, (0, 150, 255), (30, 26), 3)
        pygame.draw.circle(self.image, BLACK, (20, 26), 2)
        pygame.draw.circle(self.image, BLACK, (30, 26), 2)
        pygame.draw.circle(self.image, WHITE, (19, 25), 1)
        pygame.draw.circle(self.image, WHITE, (29, 25), 1)
        pygame.draw.arc(self.image, (255, 100, 100), (18, 30, 14, 8), 3.14, 6.28, 2)
        pygame.draw.ellipse(self.image, PINK, (10, 38, 30, 18))
        pygame.draw.rect(self.image, PINK, (12, 42, 26, 10))
        points = [(15, 52), (10, 68), (40, 68), (35, 52)]
        pygame.draw.polygon(self.image, (255, 150, 200), points)
        pygame.draw.circle(self.image, WHITE, (25, 45), 2)
        for i in range(3):
            x = 18 + i * 7
            pygame.draw.circle(self.image, WHITE, (x, 60), 2)
        pygame.draw.ellipse(self.image, (255, 220, 177), (8, 42, 8, 14))
        pygame.draw.ellipse(self.image, (255, 220, 177), (34, 42, 8, 14))
    
    def update(self):
        self.animation_counter += 1
        if self.animation_counter > 30:
            self.animation_counter = 0
            self.animation_frame = (self.animation_frame + 1) % 2

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=WHITE, border_radius=10, font_size=28):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_radius = border_radius
        self.is_hovered = False
        self.font_size = font_size
        
    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        
        shadow_rect = pygame.Rect(self.rect.x + 3, self.rect.y + 3, self.rect.width, self.rect.height)
        pygame.draw.rect(screen, (30, 30, 30), shadow_rect, border_radius=self.border_radius)
        
        pygame.draw.rect(screen, color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(screen, (50, 50, 50), self.rect, 3, border_radius=self.border_radius)
        
        font = pygame.font.SysFont("courier", self.font_size, bold=True)
        text_surf = font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
        
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        
    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

class InputBox:
    def __init__(self, x, y, width, height, text=''):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = WHITE
        self.text = text
        self.active = False
        self.font = pygame.font.SysFont("courier", 32, bold=True)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    return self.text
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                else:
                    if len(self.text) < 15:
                        self.text += event.unicode
        return None
    
    def draw(self, screen):
        color = (200, 200, 200) if self.active else self.color
        pygame.draw.rect(screen, color, self.rect, 2)
        text_surface = self.font.render(self.text + ('|' if self.active else ''), True, WHITE)
        screen.blit(text_surface, (self.rect.x + 5, self.rect.y + 5))

class Checkpoint(pygame.sprite.Sprite):
    def __init__(self, x, y, required_coins=5):
        super().__init__()
        self.required_coins = required_coins
        self.activated = False
        self.width = TILE_SIZE
        self.height = TILE_SIZE * 3
        self.animation_frame = 0
        self.animation_counter = 0
        self.create_checkpoint()
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
    
    def create_checkpoint(self):
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        if not self.activated:
            # Kilit simgesi (pasif)
            pygame.draw.rect(self.image, GRAY, (10, 0, 20, TILE_SIZE * 3))
            pygame.draw.circle(self.image, DARK_GRAY, (20, 30), 15)
            pygame.draw.circle(self.image, WHITE, (20, 30), 12)
            pygame.draw.rect(self.image, DARK_GRAY, (12, 30, 16, 20))
            pygame.draw.circle(self.image, YELLOW, (20, 40), 4)
            
            # Coin sayısı göstergesi
            font = COURIER_FONT_SMALL
            text = font.render(f"{self.required_coins}", True, GOLD)
            self.image.blit(text, (self.width//2 - text.get_width()//2, TILE_SIZE * 2))
        else:
            # Aktif bayrak (yeşil)
            pygame.draw.rect(self.image, GREEN, (10, 0, 6, TILE_SIZE * 3))
            for i in range(5):
                color = GREEN if i % 2 == 0 else WHITE
                pygame.draw.rect(self.image, color, (16, 10 + i*12, 20, 12))
            
            # Parıltı efekti
            if self.animation_frame % 2 == 0:
                pygame.draw.circle(self.image, YELLOW, (20, 20), 8, 2)
    
    def activate(self, player):
        if not self.activated and player.coins >= self.required_coins:
            self.activated = True
            player.coins -= self.required_coins
            player.score += 500
            self.create_checkpoint()
            return True
        return False
    
    def update(self):
        if self.activated:
            self.animation_counter += 1
            if self.animation_counter > 10:
                self.animation_counter = 0
                self.animation_frame = (self.animation_frame + 1) % 4
                self.create_checkpoint()

class ProgressBar:
    def __init__(self, level_width):
        self.level_width = level_width
        self.bar_width = 300
        self.bar_height = 20
        self.x = SCREEN_WIDTH - self.bar_width - 20
        self.y = SCREEN_HEIGHT - 50
    
    def draw(self, screen, player_x, checkpoints):
        # Arkaplan
        pygame.draw.rect(screen, DARK_GRAY, (self.x, self.y, self.bar_width, self.bar_height))
        pygame.draw.rect(screen, WHITE, (self.x, self.y, self.bar_width, self.bar_height), 2)
        
        # İlerleme
        progress = min(1.0, player_x / self.level_width)
        progress_width = int(self.bar_width * progress)
        pygame.draw.rect(screen, GREEN, (self.x, self.y, progress_width, self.bar_height))
        
        # Checkpoint işaretleri
        for checkpoint in checkpoints:
            checkpoint_progress = checkpoint.rect.x / self.level_width
            checkpoint_x = self.x + int(self.bar_width * checkpoint_progress)
            
            if checkpoint.activated:
                color = GOLD
            else:
                color = RED
            
            pygame.draw.circle(screen, color, (checkpoint_x, self.y + self.bar_height//2), 6)
            pygame.draw.circle(screen, WHITE, (checkpoint_x, self.y + self.bar_height//2), 6, 2)
        
        # Yüzde
        percent = int(progress * 100)
        text = COURIER_FONT_SMALL.render(f"{percent}%", True, WHITE)
        screen.blit(text, (self.x + self.bar_width + 10, self.y))

class Game:
    def __init__(self):
        self.state = MENU
        self.current_level = 1
        self.max_levels = 8
        self.current_user = None
        self.users = SaveManager.load_users()
        self.game_mode = "single"
        self.player1 = None
        self.player2 = None
        self.camera = None
        self.tiles = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        self.pipes = pygame.sprite.Group()
        self.castles = pygame.sprite.Group()
        self.princess = None
        self.particles = []
        self.flag = None
        self.level_complete = False
        self.level_complete_timer = 0
        self.clouds = pygame.sprite.Group()
        self.butterflies = pygame.sprite.Group()
        self.bees = pygame.sprite.Group()
        self.flowers = pygame.sprite.Group()
        self.user_list_offset = 0
        self.input_box = None
        self.checkpoints = []  # ← BU SATIRI EKLE
        self.last_activated_checkpoint = None  # ← BU SATIRI EKLE
        self.initial_spawn_x = 100  # ← BAŞLANGIÇ NOKTASI
        self.initial_spawn_y = 300  # ← BAŞLANGIÇ NOKTASI
        self.progress_bar = None
        self.background_decorations = pygame.sprite.Group()
        
        self.create_background()
        self.create_buttons()
        
    def create_background(self):
        for _ in range(5):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(20, 150)
            self.clouds.add(Cloud(x, y))
        
        for _ in range(3):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(100, 300)
            self.butterflies.add(Butterfly(x, y))
        
        for _ in range(2):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(100, 250)
            self.bees.add(Bee(x, y))
        
        self.background_flowers = []
        for _ in range(8):
            x = random.randint(0, SCREEN_WIDTH)
            y = SCREEN_HEIGHT - random.randint(60, 90)
            color = random.choice([RED, PINK, YELLOW, PURPLE])
            self.background_flowers.append({'x': x, 'y': y, 'color': color})

        self.static_decorations = []
    
        for i in range(50):  # 50 tane rastgele dekorasyon
            x = random.randint(0, 8000)  # Level genişliği boyunca
            y = SCREEN_HEIGHT - TILE_SIZE * 2  # ✅ HEPSİ AYNI BASELINE
            deco_type = random.choice(['grass', 'small_flower', 'bush'])
            deco = BackgroundDecoration(x, y, deco_type)
            self.static_decorations.append(deco)  
    
    def create_buttons(self):
        button_width = 250
        button_height = 50
        center_x = SCREEN_WIDTH // 2 - button_width // 2
        
        self.menu_buttons = [
            Button(center_x, 300, button_width, button_height, "KULLANICI SEC", GREEN, (0, 180, 0)),
            Button(center_x, 370, button_width, button_height, "OYUN MODU SEC", BLUE, (0, 120, 255)),
            Button(center_x, 440, button_width, button_height, "CIKIS", RED, (180, 0, 0))
        ]
        
        self.user_buttons = []
        y_pos = 200
        
        self.user_buttons.append(Button(SCREEN_WIDTH - 100, 150, 80, 40, "YUKARI", BLUE, (0, 120, 255), font_size=20))
        
        user_count = len(self.users)
        visible_users = min(5, user_count - self.user_list_offset)
        
        for i in range(visible_users):
            if self.user_list_offset + i < user_count:
                username = list(self.users.keys())[self.user_list_offset + i]
                self.user_buttons.append(Button(center_x, y_pos, button_width, button_height, username, PURPLE, (150, 0, 150)))
                y_pos += 70
        
        self.user_buttons.append(Button(center_x, y_pos, button_width, button_height, "YENI KULLANICI", ORANGE, (200, 100, 0)))
        self.user_buttons.append(Button(SCREEN_WIDTH - 100, 550, 80, 40, "ASAGI", BLUE, (0, 120, 255), font_size=20))
        self.user_buttons.append(Button(center_x, y_pos + 70, button_width, button_height, "GERI", GRAY, DARK_GRAY))
        
        self.mode_buttons = [
            Button(center_x, 300, button_width, button_height, "TEK OYUNCU", GREEN, (0, 180, 0)),
            Button(center_x, 370, button_width, button_height, "IKI OYUNCULU", BLUE, (0, 120, 255)),
            Button(center_x, 440, button_width, button_height, "GERI", GRAY, DARK_GRAY)
        ]
        
        self.level_buttons = []
        max_unlocked = 1
        if self.current_user and self.current_user in self.users:
            max_unlocked = self.users[self.current_user]['max_level_unlocked']
            
        for i in range(self.max_levels):
            col = i % 4  # 4 sütun
            row = i // 4  # 2 satır
            start_x = center_x - 50  # Grid'in başlangıç noktası
            x = start_x + col * 100  # Her buton arası 100 pixel
            y = 280 + row * 90  # Her satır arası 90 pixel
            color = GREEN if i < max_unlocked else GRAY
            hover_color = (0, 180, 0) if i < max_unlocked else DARK_GRAY
            self.level_buttons.append(Button(x, y, 70, 60, f"{i+1}", color, hover_color))
        
        self.level_buttons.append(Button(center_x, 500, button_width, button_height, "GERI", GRAY, DARK_GRAY))
        
        self.game_buttons = [
            Button(SCREEN_WIDTH - 120, 20, 100, 40, "DURAKLAT", ORANGE, (200, 100, 0), font_size=18),
            Button(SCREEN_WIDTH - 120, 70, 100, 40, "YENIDEN", RED, (180, 0, 0), font_size=18),
            Button(SCREEN_WIDTH - 120, 120, 100, 40, "MENU", GRAY, DARK_GRAY, font_size=18)
        ]
        
        self.pause_buttons = [
            Button(center_x, 300, button_width, button_height, "DEVAM ET", GREEN, (0, 180, 0)),
            Button(center_x, 370, button_width, button_height, "YENIDEN BASLAT", ORANGE, (200, 100, 0)),
            Button(center_x, 440, button_width, button_height, "MENU", GRAY, DARK_GRAY)
        ]
        
        self.level_complete_buttons = [
            Button(center_x, 400, button_width, button_height, "SONRAKI LEVEL", GREEN, (0, 180, 0)),
            Button(center_x, 470, button_width, button_height, "MENU", GRAY, DARK_GRAY)
        ]
        
        self.game_over_buttons = [
            Button(center_x, 400, button_width, button_height, "YENIDEN BASLA", GREEN, (0, 180, 0)),
            Button(center_x, 470, button_width, button_height, "MENU", GRAY, DARK_GRAY)
        ]
        
        self.game_complete_buttons = [
            Button(center_x, 500, button_width, button_height, "MENU", GRAY, DARK_GRAY)
        ]
    
    def create_level(self, level_num):
        self.tiles.empty()
        self.enemies.empty()
        self.items.empty()
        self.pipes.empty()
        self.castles.empty()
        self.checkpoints = []
        self.particles = []
        self.level_complete = False
        
        # Level uzunluklarını ayarla
        if level_num <= 3:
            level_width = 10000  # ~2.5 dakika
        elif level_num <= 7:
            level_width = 15000  # ~4 dakika
        else:
            level_width = 20000  # ~5+ dakika
            
        self.camera = Camera(level_width, SCREEN_HEIGHT)
        self.progress_bar = ProgressBar(level_width)  # Progress bar ekle
        
        # Zemin
        for x in range(0, level_width, TILE_SIZE):
            self.tiles.add(Tile(x, SCREEN_HEIGHT - TILE_SIZE, 'ground'))
            self.tiles.add(Tile(x, SCREEN_HEIGHT - TILE_SIZE + TILE_SIZE, 'ground'))
        
        if level_num == 1:
            self.create_level_1(level_width)
        elif level_num == 2:
            self.create_level_2(level_width)
        elif level_num == 3:
            self.create_level_3(level_width)
        elif level_num == 4:
            self.create_level_4(level_width)
        elif level_num == 5:
            self.create_level_5(level_width)
        elif level_num == 6:
            self.create_level_6(level_width)
        elif level_num == 7:
            self.create_level_7(level_width)
        elif level_num == 8:
            self.create_level_8(level_width)
        elif level_num == 9:
            self.create_level_9(level_width)
        elif level_num == 10:
            self.create_level_10(level_width)
        
        # Prenses
        self.princess = Princess(level_width - 200, SCREEN_HEIGHT - TILE_SIZE - 70)
        
        if self.game_mode == "single":
            self.player1 = Player(100, 300, 1)
            self.player2 = None
        else:
            self.player1 = Player(100, 300, 1)
            self.player2 = Player(150, 300, 2)

    def create_level_1(self, level_width):
        
        platform_y = SCREEN_HEIGHT - TILE_SIZE - 130
        
        # ============ BÖLÜM 1: GİRİŞ - İLK ADIMLAR (0-1000) ============
        # Geniş başlangıç platformu
        for i in range(6):
            self.tiles.add(Tile(200 + i * TILE_SIZE, platform_y, 'brick'))
        
        # İlk coin'ler - platform merkezlerinde
        self.tiles.add(Tile(330, platform_y - 130, 'question'))  # 1. platform merkezi
        self.tiles.add(Tile(490, platform_y - 80, 'question'))  # 2. platform merkezi
        self.tiles.add(Tile(650, platform_y - 40, 'question'))  # 3. platform merkezi
        
        # İlk düşman - tek ve yavaş, görüş alanında
        self.enemies.add(Enemy(800, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # Güvenli platform + ödül
        for i in range(4):
            self.tiles.add(Tile(950 + i * TILE_SIZE, platform_y, 'brick'))
        self.tiles.add(Tile(1080, platform_y - 130, 'question'))  # Platform merkezi
        
        # İkinci düşman - sıçrama timing öğretimi
        self.enemies.add(Enemy(1200, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # ============ BÖLÜM 2: SIÇRAMA MEKANİĞİ (1000-2000) ============
        # Basit gap jump öncesi hazırlık
        for i in range(3):
            self.tiles.add(Tile(1400 + i * TILE_SIZE, platform_y, 'brick'))
        
        # İlk gap - net görünür
        gap_platform1 = [1600, 1600 + TILE_SIZE]  # 2 tile
        for x in gap_platform1:
            self.tiles.add(Tile(x, platform_y, 'brick'))
        
        # Gap üstü coin - tam merkezde
        gap_center = 1600 + TILE_SIZE//2
        self.tiles.add(Tile(gap_center, platform_y - 130, 'question'))
        
        gap_platform2 = [1850, 1850 + TILE_SIZE]  # 2 tile
        for x in gap_platform2:
            self.tiles.add(Tile(x, platform_y, 'brick'))
        
        # Düşman kombinasyonu - öngörülebilir pattern
        self.enemies.add(Enemy(1650, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(1950, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # Yüksek platform - opsiyonel zorluk, güvenli alternatif
        for i in range(3):
            self.tiles.add(Tile(2100 + i * TILE_SIZE, platform_y - 60, 'brick'))
        self.tiles.add(Tile(2180, platform_y - 190, 'question'))  # Platform merkezi
        
        # Güvenli iniş alternatifi
        for i in range(3):
            self.tiles.add(Tile(2300 + i * TILE_SIZE, platform_y, 'brick'))
        
        # ============ BÖLÜM 3: BORU TANIŞMASI (2000-3000) ============
        # İlk boru - küçük, görüş alanında
        self.pipes.add(Pipe(2500, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
        
        # Boru sonrası güvenli platform
        for i in range(4):
            self.tiles.add(Tile(2700 + i * TILE_SIZE, platform_y, 'brick'))
        self.tiles.add(Tile(2830, platform_y - 130, 'question'))  # Platform merkezi
        
        # Orta boy boru + düşman - net timing
        self.pipes.add(Pipe(3000, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        self.enemies.add(Enemy(3150, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # Platform köprüsü - coin'ler merkezde
        for i in range(5):
            self.tiles.add(Tile(3300 + i * TILE_SIZE, platform_y, 'brick'))
            if i % 2 == 1:  # Her iki platformda bir coin
                self.tiles.add(Tile(3300 + i * TILE_SIZE + 30, platform_y - 130, 'question'))
        
        # ============ BÖLÜM 4: DÜŞMAN ÇEŞİTLİLİĞİ (3000-4000) ============
        # İlk Koopa tanışması - güvenli mesafede
        self.enemies.add(Enemy(3600, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # Koopa için hazırlık platformu
        for i in range(3):
            self.tiles.add(Tile(3750 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Düşman grubu - pattern öğretimi
        self.enemies.add(Enemy(3900, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(4050, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(4200, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # Ödül platformu - coin'ler merkezde
        for i in range(6):
            self.tiles.add(Tile(4350 + i * TILE_SIZE, platform_y, 'brick'))
            if i % 2 == 0:  # Staggered coin pattern
                self.tiles.add(Tile(4350 + i * TILE_SIZE + 30, platform_y - 130, 'question'))
        
        # ============ CHECKPOINT 1 (4500) - 8 Coin ============
        self.checkpoints.append(Checkpoint(4500, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
        # ============ BÖLÜM 5: YÜKSEK PLATFORMLAR (4500-5500) ============
        # Kademeli yükseliş - her seviye net görünür
        platform_levels = [
            (4700, 0),      # Ground level
            (4900, -40),    # 1. seviye
            (5100, -80),    # 2. seviye  
            (5300, -120),   # 3. seviye
            (5500, -80),    # İniş başlangıcı
            (5700, -40),    # İniş devamı
            (5900, 0)       # Ground level
        ]
        
        for i, (x, y_offset) in enumerate(platform_levels):
            for j in range(2):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            # Her platform merkezinde coin
            self.tiles.add(Tile(x + 30, platform_y + y_offset - 130, 'question'))
        
        # Yüksek platform düşmanları
        self.enemies.add(Enemy(5000, platform_y - 40 - 32, 'goomba'))  # 1. seviyede
        self.enemies.add(Enemy(5400, platform_y - 120 - 32, 'goomba')) # 3. seviyede
        
        # İniş - boru engeli
        self.pipes.add(Pipe(5800, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        
        # ============ BÖLÜM 6: HIZLI TEMPO (6000-7000) ============
        # Sprint bölümü öncesi hazırlık
        for i in range(4):
            self.tiles.add(Tile(6100 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Hızlı bölüm - uzun platform
        for i in range(8):
            self.tiles.add(Tile(6400 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Sprint coin'leri - merkezde ve görünür
        sprint_coin_positions = [6530, 6730, 6930, 7130]
        for pos in sprint_coin_positions:
            self.tiles.add(Tile(pos, platform_y - 130, 'question'))
        
        # Düşman paterni - ritmik
        self.enemies.add(Enemy(6550, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(6750, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(6950, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(7150, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # Gap challenge - net görünür
        for i in range(2):
            self.tiles.add(Tile(7300 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Gap üstü coin - tam merkez
        self.tiles.add(Tile(7330, platform_y - 130, 'question'))
        
        for i in range(3):
            self.tiles.add(Tile(7500 + i * TILE_SIZE, platform_y, 'brick'))
        
        # ============ BÖLÜM 7: ZİGZAG MEYDAN OKUMASI (7000-8000) ============
        # Zigzag paterni - görsel olarak çekici ama oynanabilir
        zigzag_pattern = [
            (7100, 0),      # Başlangıç
            (7300, -40),    # Yukarı
            (7500, -80),    # En yüksek
            (7700, -40),    # Aşağı
            (7900, 0)       # Son
        ]
        
        for i, (x, y_offset) in enumerate(zigzag_pattern):
            for j in range(2):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            # Her zigzag platform merkezinde coin
            self.tiles.add(Tile(x + 30, platform_y + y_offset - 205, 'question'))
        
        # Zigzag düşmanları - pattern'e uygun
        self.enemies.add(Enemy(7350, platform_y - 40 - 32, 'goomba'))
        self.enemies.add(Enemy(7550, platform_y - 80 - 32, 'koopa'))
        self.enemies.add(Enemy(7750, platform_y - 40 - 32, 'goomba'))
        
        # İniş platformu
        for i in range(4):
            self.tiles.add(Tile(8100 + i * TILE_SIZE, platform_y, 'brick'))
        
        # ============ CHECKPOINT 2 (8300) - 15 Coin ============
        self.checkpoints.append(Checkpoint(8300, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=10))
        
        # ============ BÖLÜM 8: BORU PARKURU (8300-9000) ============
        # Nefes alma alanı
        for i in range(3):
            self.tiles.add(Tile(8400 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Boru kombinasyonu - progressive zorluk
        pipe_configs = [
            (8600, 2),  # Küçük
            (8800, 3),  # Orta
            (9000, 2),  # Küçük
            (9200, 3)   # Orta
        ]
        
        for x, height in pipe_configs:
            self.pipes.add(Pipe(x, SCREEN_HEIGHT - TILE_SIZE * height, height))
        
        # Boru arası düşmanlar
        self.enemies.add(Enemy(8700, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(8900, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(9100, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # Boru parkuru sonu
        for i in range(4):
            self.tiles.add(Tile(9400 + i * TILE_SIZE, platform_y, 'brick'))
        
        # ============ BÖLÜM 9: FİNAL YAKLAŞIMI (9000-10000) ============
        # Son zorlu bölüm öncesi hazırlık
        for i in range(5):
            self.tiles.add(Tile(9600 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Hazırlık coin'leri
        self.tiles.add(Tile(9730, platform_y - 130, 'question'))
        self.tiles.add(Tile(9930, platform_y - 130, 'question'))
        
        # Düşman gauntlet - pattern öğretimi
        enemy_pattern = [
            (9800, 'goomba'),
            (9950, 'koopa'), 
            (10100, 'goomba'),
            (10250, 'koopa'),
            (10400, 'goomba')
        ]
        
        for x, enemy_type in enemy_pattern:
            self.enemies.add(Enemy(x, SCREEN_HEIGHT - TILE_SIZE - 32, enemy_type))
        
        # Yüksek platform challenge - opsiyonel
        for i in range(3):
            self.tiles.add(Tile(10600 + i * TILE_SIZE, platform_y - 80, 'brick'))
        
        self.tiles.add(Tile(10680, platform_y - 210, 'question'))  # Platform merkezi
        
        # ============ BÖLÜM 10: VİCTORY LAP (10000-11000) ============
        # Son sprint - zafer turu
        for i in range(10):
            self.tiles.add(Tile(10800 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Zafer coin'leri
        victory_coins = [10930, 11030, 11130, 11230, 11330, 11430]
        for pos in victory_coins:
            self.tiles.add(Tile(pos, platform_y - 130, 'question'))
        
        # Son düşmanlar - ritmik pattern
        self.enemies.add(Enemy(11000, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(11150, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(11300, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # Final platformu - level sonu
        for i in range(4):
            self.tiles.add(Tile(11500 + i * TILE_SIZE, platform_y - 40, 'brick'))
        
        self.tiles.add(Tile(11580, platform_y - 170, 'question'))  # Son bonus
        
        # Bitiş bayrağı
        self.flag_position = (11650, platform_y - 200)

    def create_level_2(self, level_width):
  
        platform_y = SCREEN_HEIGHT - TILE_SIZE - 120
        
        # ============ BÖLÜM 1: AGRESİF BAŞLANGIÇ (0-1000) ============
        # Geniş başlangıç platformu
        for i in range(4):
            self.tiles.add(Tile(200 + i * TILE_SIZE, platform_y, 'brick'))
        
        # İlk coin'ler - platform merkezinde
        self.tiles.add(Tile(330, platform_y - 130, 'question'))  # 130 piksel yükseklik
        self.tiles.add(Tile(490, platform_y - 60, 'question'))  # 150 piksel yükseklik
        
        # Hızlı düşman saldırısı
        self.enemies.add(Enemy(600, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(750, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(900, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # ============ BÖLÜM 2: DAR PLATFORM SIÇRAMALARI (1000-2000) ============
        # Dar platform serisi - hassas sıçrama gerektirir
        narrow_platforms = [
            (1100, 0),      # Seviye 1
            (1300, -60),    # Seviye 2 (yukarı)
            (1500, -120),   # Seviye 3 (daha yukarı)
            (1700, -60),    # Seviye 4 (aşağı)
            (1900, 0)       # Seviye 5 (iniş)
        ]
        
        for i, (x, y_offset) in enumerate(narrow_platforms):
            # 2 tile'lık dar platform
            for j in range(2):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            
            # Platform merkezinde coin (100-170 piksel arası)
            coin_height = 130 + (i * 10)  # Kademeli yükseklik artışı
            if coin_height > 170:
                coin_height = 150  # Max 170'te sabitle
            self.tiles.add(Tile(x + 30, platform_y + y_offset - coin_height, 'question'))
        
        # Dar platform düşmanları
        self.enemies.add(Enemy(1200, platform_y - 32, 'goomba'))
        self.enemies.add(Enemy(1600, platform_y - 120 - 32, 'koopa'))
        
        # ============ BÖLÜM 3: BORU LABİRENTİ (2000-3500) ============
        # Karmaşık boru kombinasyonları
        pipe_configs = [
            (2100, 2, 'goomba'),   # Küçük boru + düşman
            (2400, 4, None),       # Yüksek boru
            (2700, 3, 'koopa'),    # Orta boru + düşman
            (3000, 2, 'goomba'),   # Küçük boru + düşman
            (3300, 5, None)        # Çok yüksek boru
        ]
        
        for x, height, enemy_type in pipe_configs:
            self.pipes.add(Pipe(x, SCREEN_HEIGHT - TILE_SIZE * height, height))
            if enemy_type:
                self.enemies.add(Enemy(x + 80, SCREEN_HEIGHT - TILE_SIZE - 32, enemy_type))
        
        # Boru labirenti platformları
        for i in range(6):
            self.tiles.add(Tile(3500 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Boru sonrası coin'ler
        self.tiles.add(Tile(3630, platform_y - 140, 'question'))
        self.tiles.add(Tile(3830, platform_y - 80, 'question'))
        
        # ============ BÖLÜM 4: KARMAŞIK DÜŞMAN GAUNTLET (3500-5000) ============
        # Yoğun düşman patterni
        enemy_wave_1 = [
            (3600, 'goomba'), (3750, 'goomba'), (3900, 'koopa'),
            (4050, 'goomba'), (4200, 'koopa'), (4350, 'goomba')
        ]
        
        for x, enemy_type in enemy_wave_1:
            self.enemies.add(Enemy(x, SCREEN_HEIGHT - TILE_SIZE - 32, enemy_type))
        
        # Karmaşık platform deseni - zigzag + yüksek platform
        complex_platforms = [
            (4500, -28, 3),    # Platform 1: -40 yükseklik, 3 tile
            (4800, -80, 2),    # Platform 2: -80 yükseklik, 2 tile
            (5050, -120, 2),   # Platform 3: -120 yükseklik, 2 tile
            (5300, -80, 3),    # Platform 4: -80 yükseklik, 3 tile
            (5600, -28, 2)     # Platform 5: -40 yükseklik, 2 tile
        ]
        
        for i, (x, y_offset, length) in enumerate(complex_platforms):
            for j in range(length):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            
            # Her platform merkezinde coin (farklı yüksekliklerde)
            coin_heights = [130, 150, 170, 150, 130]  # Çeşitli yükseklikler
            center_x = x + (length * TILE_SIZE) // 2 - 10
            self.tiles.add(Tile(center_x, platform_y + y_offset - coin_heights[i], 'question'))
        
        # ============ CHECKPOINT 1 (5000) - 8 Coin ============
        self.checkpoints.append(Checkpoint(5000, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
        # ============ BÖLÜM 5: YÜKSEK HASSAS PLATFORMLAR (5000-6500) ============
        # Çok yüksek hassas platformlar
        high_precision_platforms = [
            (5200, -100, 2),   # Platform 1
            (5450, -150, 1),   # Platform 2 (daha dar)
            (5700, -200, 2),   # Platform 3 (en yüksek)
            (5950, -150, 1),   # Platform 4
            (6200, -100, 2)    # Platform 5
        ]
        
        for i, (x, y_offset, length) in enumerate(high_precision_platforms):
            for j in range(length):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            
            # Hassas coin'ler - tam platform merkezinde
            center_x = x + (length * TILE_SIZE) // 2 - 10
            coin_height = 120 + (i * 15)  # 120-180 arası
            if coin_height > 170:
                coin_height = 160
            self.tiles.add(Tile(center_x, platform_y + y_offset - coin_height, 'question'))
        
        # Yüksek platform düşmanları
        self.enemies.add(Enemy(5500, platform_y - 150 - 32, 'koopa'))
        self.enemies.add(Enemy(6000, platform_y - 200 - 32, 'goomba'))
        
        # Büyük boru engeli
        self.pipes.add(Pipe(6300, SCREEN_HEIGHT - TILE_SIZE * 4, 4))
        
        # ============ BÖLÜM 6: HIZLI ZIGZAG PATTERN (6500-8000) ============
        # Hızlı ritim zigzag
        fast_zigzag = [
            (6600, 0),      # Sağ
            (6800, -60),    # Yukarı-sağ
            (7000, 0),      # Sağ
            (7200, -60),    # Yukarı-sağ
            (7400, 0),      # Sağ
            (7600, -60),    # Yukarı-sağ
            (7800, 0)       # Son
        ]
        
        for i, (x, y_offset) in enumerate(fast_zigzag):
            for j in range(2):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            
            # Hızlı zigzag coin'leri
            coin_height = 140 if i % 2 == 0 else 160  # Alternatif yükseklikler
            self.tiles.add(Tile(x + 30, platform_y + y_offset - coin_height, 'question'))
        
        # Hızlı düşmanlar
        for i in range(4):
            self.enemies.add(Enemy(6700 + i * 400, SCREEN_HEIGHT - TILE_SIZE - 32, 
                                'goomba' if i % 2 == 0 else 'koopa'))
        
        # ============ CHECKPOINT 2 (8000) - 12 Coin ============
        self.checkpoints.append(Checkpoint(8000, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=8))
        
        # ============ BÖLÜM 7: KARMAŞIK KOMBİNASYON ALANI (8000-9500) ============
        # Boru + Platform + Düşman kombinasyonu
        combo_elements = [
            # (x, type, height, enemy)
            (8200, 'pipe', 3, 'koopa'),
            (8400, 'platform', -50, 'goomba'),
            (8600, 'pipe', 4, None),
            (8800, 'platform', -100, 'koopa'),
            (9000, 'pipe', 2, 'goomba'),
            (9200, 'platform', -50, None)
        ]
        
        for x, elem_type, height, enemy in combo_elements:
            if elem_type == 'pipe':
                self.pipes.add(Pipe(x, SCREEN_HEIGHT - TILE_SIZE * height, height))
            else:  # platform
                for j in range(3):
                    self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + height, 'brick'))
                # Platform coin'i
                self.tiles.add(Tile(x + 45, platform_y + height - 150, 'question'))
            
            if enemy:
                self.enemies.add(Enemy(x + 100, SCREEN_HEIGHT - TILE_SIZE - 32, enemy))
        
        # ============ BÖLÜM 8: FİNAL KARMAŞIK BÖLÜM (9500-11000) ============
        # Son karmaşık challenge - tüm mekaniklerin birleşimi
        # SON PIPE'U KALDIRDIK - sadece platformlar kaldı
        final_challenge = [
            (9600, 'platform', 0, 4, 130, 'goomba'),
            (9800, 'platform', -40, 3, 150, 'koopa'),  # Pipe yerine platform
            (10000, 'platform', -80, 2, 160, None),
            (10200, 'platform', -60, 3, 140, 'goomba'),  # Pipe yerine platform
            (10400, 'platform', -120, 3, 170, 'koopa'),
            (10600, 'platform', -60, 2, 140, None),
            (10800, 'platform', -40, 3, 130, 'goomba')  # Pipe yerine platform
        ]
        
        for x, elem_type, height_param, length, coin_height, enemy in final_challenge:
            # Artık sadece platform var, pipe yok
            for j in range(length):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + height_param, 'brick'))
            # Platform coin'i
            center_x = x + (length * TILE_SIZE) // 2 - 10
            self.tiles.add(Tile(center_x, platform_y + height_param - coin_height, 'question'))
            
            if enemy:
                self.enemies.add(Enemy(x + 80, SCREEN_HEIGHT - TILE_SIZE - 32, enemy))
        
        # ============ BÖLÜM 9: VİCTORY LAP (11000-12000) ============
        # Zafer turu - bol coin'li son bölüm
        # Son platformlar - prensesin önünde engel olmayacak şekilde
        for i in range(6):
            self.tiles.add(Tile(11000 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Son coin'ler
        final_coins = [11130, 11230, 11330]
        for pos in final_coins:
            self.tiles.add(Tile(pos, platform_y - 150, 'question'))
        
        # Son düşmanlar
        self.enemies.add(Enemy(11150, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(11300, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # ============ FİNAL BÖLÜM: PRENSES ALANI (11500+) ============
        # Prenses için temiz, geniş bir alan oluştur
        for i in range(8):
            self.tiles.add(Tile(11500 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Bitiş platformu - prensese yakın ama çarpışmayı engellemeyecek
        for i in range(4):
            self.tiles.add(Tile(11800 + i * TILE_SIZE, platform_y - 40, 'brick'))
        
        # Son bonus coin
        self.tiles.add(Tile(11880, platform_y - 170, 'question'))
        
        # BİTİŞ BAYRAĞI - PRENSESİN ÖNÜNDE AÇIK BİR ALANA YERLEŞTİR
        # Prensesin x konumundan en az 200-300 piksel önceye yerleştir
        self.flag_position = (11700, platform_y - 200)

    def create_level_3(self, level_width):
        # Level 3: İlk uçan düşmanlar (~2.5 dakika)
        platform_y = SCREEN_HEIGHT - TILE_SIZE - 120
        
        # Bölüm 1: Hızlı başlangıç (0-1200)
        for i in range(2):
            self.tiles.add(Tile(300 + i * TILE_SIZE, platform_y, 'brick'))
        
        for i in range(2):
            self.tiles.add(Tile(600 + i * TILE_SIZE, platform_y + 40, 'brick'))
        
        for i in range(2):
            self.tiles.add(Tile(900 + i * TILE_SIZE, platform_y, 'brick'))
        
        self.tiles.add(Tile(450, platform_y - 80, 'question'))
        self.tiles.add(Tile(700, platform_y, 'question'))
        self.tiles.add(Tile(1000, platform_y - 80, 'question'))
        
        self.enemies.add(Enemy(500, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(800, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # Bölüm 2: Uçan düşman tanıtımı (1200-2200)
        self.enemies.add(Enemy(1200, platform_y - 80, 'flying'))
        self.enemies.add(Enemy(1400, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
        
        for i in range(3):
            self.tiles.add(Tile(1600 + i * TILE_SIZE, platform_y, 'brick'))
        
        self.tiles.add(Tile(1700, platform_y - 80, 'question'))
        
        self.enemies.add(Enemy(1900, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # Ek içerik (2000-2200)
        for i in range(2):
            self.tiles.add(Tile(2000 + i * TILE_SIZE, platform_y - 40, 'brick'))
        
        self.enemies.add(Enemy(2050, platform_y - 100, 'flying'))  # Düzeltildi: -140 -> -100
        
        # Bölüm 3: Boru + uçanlar (2200-3100)
        self.pipes.add(Pipe(2200, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        self.enemies.add(Enemy(2300, platform_y - 100, 'flying'))
        
        for i in range(4):
            self.tiles.add(Tile(2600 + i * TILE_SIZE, platform_y, 'brick'))
        
        self.tiles.add(Tile(2700, platform_y - 80, 'question'))
        self.tiles.add(Tile(2850, platform_y - 80, 'question'))
        
        self.enemies.add(Enemy(2800, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # CHECKPOINT 1 (5 coin)
        self.checkpoints.append(Checkpoint(3100, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
        # Bölüm 4: Yoğun uçan bölge (3100-4500)
        self.enemies.add(Enemy(3400, platform_y - 90, 'flying'))
        self.enemies.add(Enemy(3600, platform_y - 100, 'flying'))  # Düzeltildi: -130 -> -100
        self.enemies.add(Enemy(3800, platform_y - 100, 'flying'))
        
        for i in range(2):
            self.tiles.add(Tile(4000 + i * TILE_SIZE, platform_y - 60, 'brick'))
        
        self.tiles.add(Tile(4100, platform_y - 100, 'question'))  # Düzeltildi: -140 -> -100
        
        self.enemies.add(Enemy(4200, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # Ek içerik (4300-4500)
        for i in range(3):
            self.tiles.add(Tile(4300 + i * TILE_SIZE, platform_y, 'brick'))
        
        self.enemies.add(Enemy(4350, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # Bölüm 5: Karma challenge (4500-5200)
        for i in range(2):
            self.tiles.add(Tile(4500 + i * TILE_SIZE, platform_y, 'brick'))
        
        for i in range(2):
            self.tiles.add(Tile(4800 + i * TILE_SIZE, platform_y - 40, 'brick'))
        
        self.enemies.add(Enemy(4600, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(4750, platform_y - 100, 'flying'))  # Düzeltildi: -140 -> -100
        self.enemies.add(Enemy(4900, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # Bölüm 6: Platformlar + düşmanlar (5200-6200)
        self.pipes.add(Pipe(5200, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
        
        for i in range(5):
            self.tiles.add(Tile(5600 + i * TILE_SIZE, platform_y, 'brick'))
        
        self.tiles.add(Tile(5700, platform_y - 80, 'question'))
        self.tiles.add(Tile(5900, platform_y - 80, 'question'))
        
        self.enemies.add(Enemy(5800, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(5950, platform_y - 100, 'flying'))
        
        # CHECKPOINT 2 (5 coin)
        self.checkpoints.append(Checkpoint(6200, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
        # Bölüm 7: Final uçuş (6200-7500)
        for i in range(2):
            self.tiles.add(Tile(6500 + i * TILE_SIZE, platform_y - 80, 'brick'))
        
        self.enemies.add(Enemy(6600, platform_y - 100, 'flying'))  # Düzeltildi: -180 -> -100
        self.enemies.add(Enemy(6800, platform_y - 100, 'flying'))  # Düzeltildi: -150 -> -100
        
        # Ek içerik (6900-7100)
        for i in range(3):
            self.tiles.add(Tile(6900 + i * TILE_SIZE, platform_y - 40, 'brick'))
        
        self.enemies.add(Enemy(6950, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        for i in range(6):
            self.tiles.add(Tile(7100 + i * TILE_SIZE, platform_y, 'brick'))
        
        self.tiles.add(Tile(7200, platform_y - 80, 'question'))
        self.tiles.add(Tile(7400, platform_y - 80, 'question'))
        
        self.enemies.add(Enemy(7300, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(7500, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # Final sprint (7600-9800) - EKSİKLİK DOLDURULDU
        for i in range(12):
            self.tiles.add(Tile(7800 + i * TILE_SIZE, platform_y, 'brick'))
        
        self.tiles.add(Tile(7900, platform_y - 80, 'question'))
        self.tiles.add(Tile(8100, platform_y - 80, 'question'))
        self.tiles.add(Tile(8300, platform_y - 80, 'question'))
        
        self.enemies.add(Enemy(8000, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(8200, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(8150, platform_y - 100, 'flying'))
        self.enemies.add(Enemy(8400, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))

    def create_level_4(self, level_width):
        
        platform_y = SCREEN_HEIGHT - TILE_SIZE - 120
        
        # ============ BÖLÜM 1: HIZLI VE ZORLU BAŞLANGIÇ (0-1500) ============
        # Dar platform serisi
        for i in range(3):
            self.tiles.add(Tile(300 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Platform merkezinde coin'ler
        self.tiles.add(Tile(430, platform_y - 130, 'question'))
        self.tiles.add(Tile(590, platform_y - 65, 'question'))
        
        # Hızlı düşman saldırısı
        self.enemies.add(Enemy(700, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(850, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # İlk zorluk - yüksek platformlar 
        high_platforms_1 = [
            (1200, -5, 2), (1400, -40, 2), (1600, -80, 2), (1800, -40, 2), (2000, -5, 2)
        ]
        
        for x, y_offset, length in high_platforms_1:
            for j in range(length):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            # Platform merkezinde coin
            center_x = x + (length * TILE_SIZE) // 2 - 10
            self.tiles.add(Tile(center_x, platform_y + y_offset - 130, 'question'))
        
        # Yüksek platform düşmanları
        self.enemies.add(Enemy(1300, platform_y - 5 - 32, 'goomba'))
        self.enemies.add(Enemy(1700, platform_y - 80 - 32, 'koopa'))
        
        # ============ BÖLÜM 2: YÜKSEKTEN UÇAN DÜŞMAN BÖLGESİ (1500-3000) ============
        # Uçan düşman patterni - DAHA YÜKSEKTEN (150-250 piksel)
        flying_enemies_1 = [
            (2400, 220), (3000, 200)
        ]
        
        for x, height in flying_enemies_1:
            self.enemies.add(Enemy(x, platform_y - height, 'flying'))
        
        # Dalgalı platformlar (max 80 piksel yükseklik)
        wave_platforms = [
            (2500, 0, 4), (2800, -20, 3), (3100, -40, 2), 
            (3400, -20, 3), (3700, 0, 4)
        ]
        
        for i, (x, y_offset, length) in enumerate(wave_platforms):
            for j in range(length):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            # Platform merkezinde coin
            center_x = x + (length * TILE_SIZE) // 2 - 10
            self.tiles.add(Tile(center_x, platform_y + y_offset - 130, 'question'))
        
        # Yer düşmanları
        self.enemies.add(Enemy(2700, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(3200, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # ============ BÖLÜM 3: BORU LABİRENTİ (3000-4500) ============
        # Karmaşık boru kombinasyonları
        pipe_maze = [
            (3300, 2, 'goomba'), (3600, 3, 'flying'), (3900, 2, 'koopa'),
            (4200, 3, None), (4500, 2, 'goomba'), (4800, 3, 'flying')
        ]
        
        for x, height, enemy_type in pipe_maze:
            self.pipes.add(Pipe(x, SCREEN_HEIGHT - TILE_SIZE * height, height))
            if enemy_type == 'flying':
                # Yüksekten uçan düşmanlar
                self.enemies.add(Enemy(x + 50, platform_y - 200, 'flying'))
            elif enemy_type:
                self.enemies.add(Enemy(x + 80, SCREEN_HEIGHT - TILE_SIZE - 32, enemy_type))
        
        # Boru arası platformlar
        for i in range(6):
            self.tiles.add(Tile(5100 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Boru sonrası coin'ler
        self.tiles.add(Tile(5230, platform_y - 130, 'question'))
        self.tiles.add(Tile(5430, platform_y - 65, 'question'))
        
        # ============ CHECKPOINT 1 (5500) - 10 Coin ============
        self.checkpoints.append(Checkpoint(5500, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
        # ============ BÖLÜM 4: DÜŞMAN FIRTINASI (5500-7000) ============
        # Yoğun düşman dalgası - uçanlar daha yüksek
        enemy_storm = []
        for i in range(8):  # Sayıyı azalttım
            x = 5700 + i * 200  # Aralığı artırdım
            enemy_type = 'goomba' if i % 3 == 0 else 'koopa' if i % 3 == 1 else 'flying'
            if enemy_type == 'flying':
                enemy_storm.append((x, platform_y - 180, 'flying'))
            else:
                enemy_storm.append((x, SCREEN_HEIGHT - TILE_SIZE - 32, enemy_type))
        
        for x, y, enemy_type in enemy_storm:
            self.enemies.add(Enemy(x, y, enemy_type))
        
        # DÜZELTME: Platform yüksekliklerini azalttım
        # Dar platform köprüsü (max 60 yükseklik)
        for i in range(8):
            self.tiles.add(Tile(6500 + i * TILE_SIZE, platform_y - 30, 'brick'))
        
        # Köprü coin'leri
        bridge_coins = [6630, 6830, 7030, 7230]
        for pos in bridge_coins:
            self.tiles.add(Tile(pos, platform_y - 30 - 130, 'question'))
        
        # MERDİVEN - Yerden başlayan basamaklar
            # Önce zemin platformu
            for i in range(3):
                self.tiles.add(Tile(7300 + i * TILE_SIZE, platform_y + 60, 'brick'))
            
            # Yerden başlayan merdiven basamakları
            stairs_start_x = 7460
            stairs_start_y = SCREEN_HEIGHT - TILE_SIZE
            
            # 5 basamaklı merdiven
            for i in range(5):
                for j in range(i + 1):
                    self.tiles.add(Tile(stairs_start_x + i * TILE_SIZE, 
                                    stairs_start_y - j * TILE_SIZE, 'brick'))
        
        # ============ BÖLÜM 5: YÜKSEK PLATFORM MAKYAJI (7000-8500) ============
        # DÜZELTME: Platform yüksekliklerini azalttım
        # Hassas platformlar (max 60 piksel yükseklik)
        sky_platforms = [
            (7200, -10, 2), (7500, -20, 1), (7800, -30, 2),
            (8100, -20, 1), (8400, -10, 2)
        ]
        
        for i, (x, y_offset, length) in enumerate(sky_platforms):
            for j in range(length):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            
            # Hassas coin'ler
            center_x = x + (length * TILE_SIZE) // 2 - 10
            self.tiles.add(Tile(center_x, platform_y + y_offset - 130, 'question'))
        
        # Gökyüzü düşmanları - yüksekten uçan
        self.enemies.add(Enemy(7400, platform_y - 10 - 32, 'koopa'))
        self.enemies.add(Enemy(7700, platform_y - 30 - 32, 'goomba'))
        self.enemies.add(Enemy(8000, platform_y - 200, 'flying'))
        
        # Büyük boru engeli
        self.pipes.add(Pipe(8300, SCREEN_HEIGHT - TILE_SIZE * 3, 3))  # Yüksekliği azalttım
        
        # ============ BÖLÜM 6: KARMAŞIK KOMBİNASYON (8500-10000) ============
        # DÜZELTME: Platform yüksekliklerini azalttım
        # Tüm mekaniklerin birleşimi
        combo_challenge = [
            (8600, 'platform', 0, 3, 130, 'goomba'),
            (8900, 'pipe', 2, 0, 0, 'flying'),
            (9100, 'platform', -40, 2, 130, 'koopa'),
            (9400, 'pipe', 3, 0, 0, 'goomba'),
            (9600, 'platform', -60, 3, 130, 'flying'),
            (9800, 'platform', -30, 2, 130, 'koopa')
        ]
        
        for x, elem_type, height_param, length, coin_height, enemy in combo_challenge:
            if elem_type == 'pipe':
                self.pipes.add(Pipe(x, SCREEN_HEIGHT - TILE_SIZE * height_param, height_param))
                if enemy == 'flying':
                    self.enemies.add(Enemy(x + 40, platform_y - 220, 'flying'))
                else:
                    self.enemies.add(Enemy(x + 80, SCREEN_HEIGHT - TILE_SIZE - 32, enemy))
            else:
                for j in range(length):
                    self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + height_param, 'brick'))
                center_x = x + (length * TILE_SIZE) // 2 - 10
                self.tiles.add(Tile(center_x, platform_y + height_param - coin_height, 'question'))
                if enemy != 'flying':
                    self.enemies.add(Enemy(x + 60, SCREEN_HEIGHT - TILE_SIZE - 32, enemy))
        
        # ============ CHECKPOINT 2 (10000) - 15 Coin ============
        self.checkpoints.append(Checkpoint(10000, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=10))  # Gereksinimi azalttım
        
        # ============ BÖLÜM 7: ZİG-ZAG PATTERN (10000-11500) ============
        # DÜZELTME: Zigzag yüksekliklerini azalttım
        # Hızlı zigzag (max 80 yükseklik)
        zigzag_final = [
            (10200, 0), (10400, -40), (10600, -80), (10800, -40),
            (11000, 0), (11200, -40), (11400, 0)
        ]
        
        for i, (x, y_offset) in enumerate(zigzag_final):
            for j in range(2):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            
            self.tiles.add(Tile(x + 30, platform_y + y_offset - 130, 'question'))
        
        # Zigzag düşmanları
        for i in range(4):  # Sayıyı azalttım
            enemy_x = 10300 + i * 350  # Aralığı artırdım
            enemy_type = 'goomba' if i % 2 == 0 else 'koopa'
            self.enemies.add(Enemy(enemy_x, SCREEN_HEIGHT - TILE_SIZE - 32, enemy_type))
        
        # Uçan düşmanlar - yüksekten
        self.enemies.add(Enemy(10500, platform_y - 200, 'flying'))
        self.enemies.add(Enemy(11100, platform_y - 180, 'flying'))
        
        # ============ BÖLÜM 8: FİNAL GAUNTLET (11500-13000) ============
        # DÜZELTME: Platform yüksekliklerini azalttım
        # Son zorlu bölüm
        final_gauntlet = [
            (11700, 'platform', -20, 4, 130, 'goomba'),
            (12000, 'pipe', 2, 0, 0, 'koopa'),
            (12200, 'platform', -50, 3, 130, 'flying'),
            (12500, 'pipe', 3, 0, 0, 'goomba'),
            (12700, 'platform', -30, 5, 130, 'koopa')
        ]
        
        for x, elem_type, height_param, length, coin_height, enemy in final_gauntlet:
            if elem_type == 'pipe':
                self.pipes.add(Pipe(x, SCREEN_HEIGHT - TILE_SIZE * height_param, height_param))
                if enemy != 'flying':
                    self.enemies.add(Enemy(x + 80, SCREEN_HEIGHT - TILE_SIZE - 32, enemy))
            else:
                for j in range(length):
                    self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + height_param, 'brick'))
                center_x = x + (length * TILE_SIZE) // 2 - 10
                self.tiles.add(Tile(center_x, platform_y + height_param - coin_height, 'question'))
                if enemy == 'flying':
                    self.enemies.add(Enemy(x + 100, platform_y - 240, 'flying'))
        
        # ============ BÖLÜM 9: VİCTORY LAP (13000-14000) ============
        # Zafer turu
        for i in range(12):
            self.tiles.add(Tile(13000 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Bol coin'li son bölüm
        victory_coins = [13130, 13230, 13330, 13430, 13530, 13630, 13730, 13830]
        for pos in victory_coins:
            self.tiles.add(Tile(pos, platform_y - 130, 'question'))
        
        # Son düşmanlar
        self.enemies.add(Enemy(13200, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(13500, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(13800, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # Final platformu
        for i in range(6):
            self.tiles.add(Tile(14000 + i * TILE_SIZE, platform_y - 20, 'brick'))  # Yüksekliği azalttım
        
        # Son bonus coin
        self.tiles.add(Tile(14080, platform_y - 150, 'question'))  # Yüksekliği azalttım
        
        # Bitiş bayrağı - prenses için temiz alan
        self.flag_position = (14150, platform_y - 180)  # Yüksekliği azalttım
    
    def create_level_5(self, level_width):
        # Level 5: Dengeli zorluk (~4 dakika) + MERDİVENLER
        platform_y = SCREEN_HEIGHT - TILE_SIZE - 120
        
        # Bölüm 1: Orta zorlukta başlangıç (0-1200)
        for i in range(3):
            self.tiles.add(Tile(250 + i * TILE_SIZE, platform_y, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(550 + i * TILE_SIZE, platform_y, 'brick'))
        for i in range(3):
            self.tiles.add(Tile(800 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Coin'ler platform seviyesinde
        self.tiles.add(Tile(350, platform_y - 80, 'question'))
        self.tiles.add(Tile(600, platform_y - 80, 'question'))
        self.tiles.add(Tile(950, platform_y - 80, 'question'))
        
        # Dengeli düşman yerleşimi
        self.enemies.add(Enemy(450, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(750, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # MERDİVEN 1 - Yukarı (orta diklikte)
        stairs1 = StairPlatform(1100, platform_y, 5, 'up')
        stairs1.add_to_group(self.tiles)
        self.tiles.add(Tile(1325, platform_y - 100, 'question'))
        
        # Merdiven üzerinde tek düşman
        self.enemies.add(Enemy(1250, platform_y - 80, 'goomba'))
        
        # Bölüm 2: Boru + platform kombinasyonu (1200-2400)
        self.pipes.add(Pipe(1300, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
        self.pipes.add(Pipe(1600, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        
        # Platform köprüsü
        for i in range(6):
            self.tiles.add(Tile(1900 + i * TILE_SIZE, platform_y - 40, 'brick'))
        
        self.tiles.add(Tile(2000, platform_y - 150, 'question'))
        self.tiles.add(Tile(2350, platform_y - 75, 'question'))
        
        # Köprü üzerinde düşmanlar
        self.enemies.add(Enemy(2050, platform_y - 40 - 32, 'koopa'))
        
        # Bölüm 3: Yüksek platformlar (2400-3600)
        for i in range(2):
            self.tiles.add(Tile(2500 + i * TILE_SIZE, platform_y - 60, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(2700 + i * TILE_SIZE, platform_y - 100, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(2900 + i * TILE_SIZE, platform_y - 80, 'brick'))
        
        self.tiles.add(Tile(2550, platform_y - 225, 'question'))
        self.tiles.add(Tile(2750, platform_y - 230, 'question'))
        self.tiles.add(Tile(2950, platform_y - 220, 'question'))
        
        # Yüksek platform düşmanları
        self.enemies.add(Enemy(2600, platform_y - 60 - 32, 'goomba'))
        self.enemies.add(Enemy(2800, platform_y - 100 - 32, 'koopa'))
        self.enemies.add(Enemy(2650, platform_y - 100, 'flying'))
        
        # CHECKPOINT 1 (5 coin)
        self.checkpoints.append(Checkpoint(3200, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
        # MERDİVEN 2 - Aşağı
        stairs1 = StairPlatform(3400, platform_y, 5, 'up')
        stairs1.add_to_group(self.tiles)
        
        # Bölüm 4: Karma bölüm (3600-5000)
        self.pipes.add(Pipe(3600, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
        
        for i in range(3):
            self.tiles.add(Tile(3800 + i * TILE_SIZE, platform_y - 20, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(4000 + i * TILE_SIZE, platform_y - 60, 'brick'))
        for i in range(3):
            self.tiles.add(Tile(4200 + i * TILE_SIZE, platform_y - 20, 'brick'))
        
        self.tiles.add(Tile(3850, platform_y - 150, 'question'))
        self.tiles.add(Tile(4050, platform_y - 180, 'question'))
        self.tiles.add(Tile(4250, platform_y - 150, 'question'))
        
        # Dengeli düşman grubu
        self.enemies.add(Enemy(3700, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(3900, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(4100, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(3950, platform_y - 80, 'flying'))
        
        # Bölüm 5: Sprint bölümü (5000-6500)
        for i in range(10):
            self.tiles.add(Tile(5000 + i * TILE_SIZE, platform_y, 'brick'))
        
        self.tiles.add(Tile(5100, platform_y - 100, 'question'))
        self.tiles.add(Tile(5300, platform_y - 100, 'question'))
        self.tiles.add(Tile(5500, platform_y - 70, 'question'))
        self.tiles.add(Tile(5700, platform_y - 70, 'question'))
        
        # Ritmik düşman patterni
        self.enemies.add(Enemy(5200, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(5400, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(5600, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(5250, platform_y - 80, 'flying'))
        self.enemies.add(Enemy(5450, platform_y - 80, 'flying'))
        
        # Bölüm 6: Zigzag platformlar (6500-7800)
        for i in range(2):
            self.tiles.add(Tile(6500 + i * TILE_SIZE, platform_y, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(6700 + i * TILE_SIZE, platform_y - 60, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(6900 + i * TILE_SIZE, platform_y - 100, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(7100 + i * TILE_SIZE, platform_y - 60, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(7300 + i * TILE_SIZE, platform_y, 'brick'))
        
        self.tiles.add(Tile(6550, platform_y - 90, 'question'))
        self.tiles.add(Tile(6750, platform_y - 150, 'question'))
        self.tiles.add(Tile(6950, platform_y - 200, 'question'))
        self.tiles.add(Tile(7150, platform_y - 150, 'question'))
        self.tiles.add(Tile(7350, platform_y - 90, 'question'))
        
        # Zigzag düşmanları
        self.enemies.add(Enemy(6650, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(6850, platform_y - 60 - 32, 'koopa'))
        self.enemies.add(Enemy(7050, platform_y - 100 - 32, 'goomba'))
        self.enemies.add(Enemy(6800, platform_y - 80, 'flying'))
        
        # CHECKPOINT 2 (5 coin)
        self.checkpoints.append(Checkpoint(7500, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
        # Bölüm 7: Final bölümü (7800-9500)
        self.pipes.add(Pipe(7600, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        self.pipes.add(Pipe(7900, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
        
        # Dalgalı platform deseni
        wave_platforms = [
            (8100, -20, 3), (8400, -60, 2), (8700, -40, 3), (9000, -20, 2)
        ]
        
        for i, (x, y_offset, length) in enumerate(wave_platforms):
            for j in range(length):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            
            center_x = x + (length * TILE_SIZE) // 2 - 10
            self.tiles.add(Tile(center_x, platform_y + y_offset - 100, 'question'))
        
        # Final düşmanları
        self.enemies.add(Enemy(8200, platform_y - 20 - 32, 'koopa'))
        self.enemies.add(Enemy(8500, platform_y - 60 - 32, 'goomba'))
        self.enemies.add(Enemy(8800, platform_y - 40 - 32, 'koopa'))
        self.enemies.add(Enemy(8300, platform_y - 80, 'flying'))
        self.enemies.add(Enemy(8600, platform_y - 80, 'flying'))
        
        # Bölüm 8: Victory sprint (9500-11000) - DÜZELTİLDİ
        for i in range(12):
            self.tiles.add(Tile(9500 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Sprint coin'leri - düzeltildi
        sprint_coins = [9600, 9750, 9900, 10050, 10200, 10350, 10500]
        for pos in sprint_coins:
            self.tiles.add(Tile(pos, platform_y - 100, 'question'))
        
        # Sprint düşmanları - düzeltildi
        self.enemies.add(Enemy(9650, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(9850, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(10050, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(10250, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(9750, platform_y - 80, 'flying'))
        self.enemies.add(Enemy(10100, platform_y - 80, 'flying'))
        
        # Bölüm 9: ULTIMATE FINAL GAUNTLET (11000-13000) - YENİ EKLENDİ
        # Büyük boru kombinasyonu
        self.pipes.add(Pipe(11000, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        self.pipes.add(Pipe(11200, SCREEN_HEIGHT - TILE_SIZE * 4, 4))
        self.pipes.add(Pipe(11400, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
        
        # Karmaşık platform deseni
        complex_platforms = [
            (11100, -40, 2), (11250, -80, 1), (11400, -120, 2),
            (11550, -80, 1), (11700, -40, 2), (11850, -60, 3)
        ]
        
        for i, (x, y_offset, length) in enumerate(complex_platforms):
            for j in range(length):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            
            center_x = x + (length * TILE_SIZE) // 2 - 10
            coin_height = 100 + (i * 10)
            self.tiles.add(Tile(center_x, platform_y + y_offset - coin_height, 'question'))
        
        # Ultimate düşman gauntlet
        self.enemies.add(Enemy(11150, platform_y - 40 - 32, 'koopa'))
        self.enemies.add(Enemy(11300, platform_y - 80 - 32, 'goomba'))
        self.enemies.add(Enemy(11450, platform_y - 120 - 32, 'koopa'))
        self.enemies.add(Enemy(11600, platform_y - 80 - 32, 'goomba'))
        self.enemies.add(Enemy(11200, platform_y - 100, 'flying'))
        self.enemies.add(Enemy(11400, platform_y - 140, 'flying'))
        self.enemies.add(Enemy(11650, platform_y - 100, 'flying'))
        
        # Son boru seti
        self.pipes.add(Pipe(11900, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        self.pipes.add(Pipe(12100, SCREEN_HEIGHT - TILE_SIZE * 5, 5))
        
        # Final platform köprüsü
        for i in range(8):
            self.tiles.add(Tile(12200 + i * TILE_SIZE, platform_y - 60, 'brick'))
        
        # Final coin'leri
        final_coins = [12250, 12380, 12510, 12640, 12770, 12900]
        for pos in final_coins:
            self.tiles.add(Tile(pos, platform_y - 120, 'question'))
        
        # Final düşman saldırısı
        self.enemies.add(Enemy(12300, platform_y - 60 - 32, 'koopa'))
        self.enemies.add(Enemy(12450, platform_y - 60 - 32, 'goomba'))
        self.enemies.add(Enemy(12600, platform_y - 60 - 32, 'koopa'))
        self.enemies.add(Enemy(12750, platform_y - 60 - 32, 'goomba'))
        self.enemies.add(Enemy(12380, platform_y - 120, 'flying'))
        self.enemies.add(Enemy(12620, platform_y - 120, 'flying'))
        self.enemies.add(Enemy(12850, platform_y - 120, 'flying'))
        
        # Son platform grubu
        for i in range(4):
            self.tiles.add(Tile(13000 + i * TILE_SIZE, platform_y - 40, 'brick'))
        for i in range(3):
            self.tiles.add(Tile(13150 + i * TILE_SIZE, platform_y - 80, 'brick'))
        
        self.tiles.add(Tile(13050, platform_y - 100, 'question'))
        self.tiles.add(Tile(13200, platform_y - 120, 'question'))
        
        # Son düşmanlar
        self.enemies.add(Enemy(13100, platform_y - 40 - 32, 'koopa'))
        self.enemies.add(Enemy(13200, platform_y - 80 - 32, 'goomba'))
        
        # Bitiş platformu
        for i in range(6):
            self.tiles.add(Tile(13300 + i * TILE_SIZE, platform_y - 20, 'brick'))
        
        self.tiles.add(Tile(13380, platform_y - 100, 'question'))

    def create_level_6(self, level_width):
    # Level 6: Gelişmiş Zorluk (~5 dakika) - 5. levelden daha zor
        platform_y = SCREEN_HEIGHT - TILE_SIZE - 120
        
        # Bölüm 1: Agresif Başlangıç (0-1500)
        for i in range(2):  # Daha dar platform
            self.tiles.add(Tile(300 + i * TILE_SIZE, platform_y, 'brick'))
        for i in range(1):  # Tek tile platform
            self.tiles.add(Tile(500 + i * TILE_SIZE, platform_y - 40, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(650 + i * TILE_SIZE, platform_y, 'brick'))
        
        self.tiles.add(Tile(350, platform_y - 100, 'question'))
        self.tiles.add(Tile(550, platform_y - 80, 'question'))  # Zor erişim
        self.tiles.add(Tile(700, platform_y - 100, 'question'))
        
        # Yoğun düşman başlangıcı
        self.enemies.add(Enemy(400, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(450, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(600, platform_y - 40 - 32, 'goomba'))  # Platform üzerinde
        self.enemies.add(Enemy(750, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(500, platform_y - 80, 'flying'))  # Hemen uçan
        
        # Bölüm 2: Yüksek Platform Labirenti (1500-3000)
        for i in range(2):
            self.tiles.add(Tile(1200 + i * TILE_SIZE, platform_y - 1, 'brick'))
        for i in range(2):  # Çok dar
            self.tiles.add(Tile(1400 + i * TILE_SIZE, platform_y - 70, 'brick'))
        for i in range(3):
            self.tiles.add(Tile(1550 + i * TILE_SIZE, platform_y - 110, 'brick'))  # Çok yüksek
        for i in range(2):
            self.tiles.add(Tile(1750 + i * TILE_SIZE, platform_y - 70, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(1900 + i * TILE_SIZE, platform_y - 30, 'brick'))
        
        self.tiles.add(Tile(1250, platform_y - 110, 'question'))
        self.tiles.add(Tile(1400, platform_y - 170, 'question'))  # Çok yüksek
        self.tiles.add(Tile(1600, platform_y - 200, 'question'))  # En yüksek
        self.tiles.add(Tile(1750, platform_y - 165, 'question'))
        self.tiles.add(Tile(1950, platform_y - 110, 'question'))
        
        # Yüksek platform düşmanları
        self.enemies.add(Enemy(1300, platform_y - 80 - 32, 'koopa'))
        self.enemies.add(Enemy(1500, platform_y - 120 - 32, 'goomba'))
        self.enemies.add(Enemy(1700, platform_y - 160 - 32, 'koopa'))
        self.enemies.add(Enemy(1650, platform_y - 200, 'flying'))  # Çok yüksek
        
        # Bölüm 3: Boru + Uçan Kombinasyonu (3000-4500)
        self.pipes.add(Pipe(2400, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        self.pipes.add(Pipe(2600, SCREEN_HEIGHT - TILE_SIZE * 4, 4))  # Daha yüksek
        self.pipes.add(Pipe(2800, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
        
        self.enemies.add(Enemy(2500, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(2550, platform_y - 100, 'flying'))
        self.enemies.add(Enemy(2700, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # Boru sonrası platform grubu
        for i in range(3):
            self.tiles.add(Tile(3000 + i * TILE_SIZE, platform_y - 40, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(3200 + i * TILE_SIZE, platform_y - 80, 'brick'))
        for i in range(3):
            self.tiles.add(Tile(3400 + i * TILE_SIZE, platform_y - 40, 'brick'))
        
        self.tiles.add(Tile(3050, platform_y - 130, 'question'))
        self.tiles.add(Tile(3250, platform_y - 170, 'question'))
        self.tiles.add(Tile(3450, platform_y - 140, 'question'))
        
        self.enemies.add(Enemy(3150, platform_y - 40 - 32, 'goomba'))
        self.enemies.add(Enemy(3350, platform_y - 80 - 32, 'koopa'))
        
        # CHECKPOINT 1 (6 coin) - Daha zor
        self.checkpoints.append(Checkpoint(3700, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=6))
        
        # Bölüm 4: Ultimate Gauntlet (3700-5500)
        # Yoğun düşman dalgası
        enemy_wave_1 = [
            (3800, 'goomba'), (4100, 'goomba'),
            (4400, 'goomba'), (4650, 'koopa'),
            (4850, 'koopa')
        ]
        
        for x, enemy_type in enemy_wave_1:
            self.enemies.add(Enemy(x, SCREEN_HEIGHT - TILE_SIZE - 32, enemy_type))
        
        # Platform köprüsü
        for i in range(10):
            self.tiles.add(Tile(5200 + i * TILE_SIZE, platform_y - 1, 'brick'))
        
        # Köprü coin'leri
        bridge_coins = [5250, 5350, 5450, 5550]
        for pos in bridge_coins:
            self.tiles.add(Tile(pos, platform_y - 85, 'question'))
        
        # Köprü düşmanları
        self.enemies.add(Enemy(5300, platform_y - 20 - 32, 'koopa'))
        self.enemies.add(Enemy(5500, platform_y - 20 - 32, 'goomba'))
        self.enemies.add(Enemy(5700, platform_y - 20 - 32, 'koopa'))
        
        # Bölüm 5: Karmaşık Platform Kombinasyonu (5500-7000)
        # Zigzag pattern
        zigzag_pattern = [
            (5600, -40, 2), (5800, -80, 1), (5950, -120, 2),
            (6150, -80, 1), (6300, -40, 2), (6450, -60, 3)
        ]
        
        for i, (x, y_offset, length) in enumerate(zigzag_pattern):
            for j in range(length):
                self.tiles.add(Tile(x + j * TILE_SIZE, platform_y + y_offset, 'brick'))
            
            center_x = x + (length * TILE_SIZE) // 2 - 10
            coin_height = 120 + (i * 15)
            self.tiles.add(Tile(center_x, platform_y + y_offset - coin_height, 'question'))
        
        # Zigzag düşmanları
        self.enemies.add(Enemy(5650, platform_y - 40 - 32, 'goomba'))
        self.enemies.add(Enemy(5850, platform_y - 80 - 32, 'koopa'))
        self.enemies.add(Enemy(6000, platform_y - 120 - 32, 'goomba'))
        self.enemies.add(Enemy(6200, platform_y - 80 - 32, 'koopa'))
        self.enemies.add(Enemy(5800, platform_y - 120, 'flying'))
        self.enemies.add(Enemy(6100, platform_y - 160, 'flying'))
        self.enemies.add(Enemy(6400, platform_y - 100, 'flying'))
        
        # Boru engeli
        self.pipes.add(Pipe(6600, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        self.pipes.add(Pipe(6750, SCREEN_HEIGHT - TILE_SIZE * 5, 5))  # Çok yüksek
        
        # Bölüm 6: Orta Sprint (7000-8500)
        for i in range(12):
            self.tiles.add(Tile(7000 + i * TILE_SIZE, platform_y, 'brick'))
        
        # Sprint coin'leri
        sprint_coins = [7050, 7150, 7250, 7350]
        for pos in sprint_coins:
            self.tiles.add(Tile(pos, platform_y - 100, 'question'))

        sprint_coins = [7550, 7650, 7750]
        for pos in sprint_coins:
            self.tiles.add(Tile(pos, platform_y - 50, 'question'))
        
        # Sprint düşmanları
        self.enemies.add(Enemy(7100, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(7200, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(7300, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(7400, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(7150, platform_y - 80, 'flying'))
        self.enemies.add(Enemy(7350, platform_y - 80, 'flying'))
        self.enemies.add(Enemy(7550, platform_y - 80, 'flying'))
        
        # CHECKPOINT 2 (6 coin) - Daha zor
        self.checkpoints.append(Checkpoint(7800, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=6))
        
        # Bölüm 7: Final Kombinasyon (7800-9500) - DÜZELTİLDİ
        for i in range(2):
            self.tiles.add(Tile(7900 + i * TILE_SIZE, platform_y - 60, 'brick'))
        for i in range(2):  # 1'den 2'ye çıkarıldı - daha güvenli
            self.tiles.add(Tile(8100 + i * TILE_SIZE, platform_y - 100, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(8250 + i * TILE_SIZE, platform_y - 140, 'brick'))  # Çok yüksek
        for i in range(2):  # 1'den 2'ye çıkarıldı - daha güvenli
            self.tiles.add(Tile(8450 + i * TILE_SIZE, platform_y - 100, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(8600 + i * TILE_SIZE, platform_y - 60, 'brick'))
        
        self.tiles.add(Tile(7950, platform_y - 160, 'question'))
        self.tiles.add(Tile(8150, platform_y - 200, 'question'))
        self.tiles.add(Tile(8300, platform_y - 240, 'question'))  # Çok yüksek
        self.tiles.add(Tile(8500, platform_y - 200, 'question'))
        self.tiles.add(Tile(8650, platform_y - 160, 'question'))
        
        # Final düşmanları - daha dengeli
        self.enemies.add(Enemy(8000, platform_y - 60 - 32, 'goomba'))
        self.enemies.add(Enemy(8200, platform_y - 100 - 32, 'koopa'))
        self.enemies.add(Enemy(8400, platform_y - 140 - 32, 'goomba'))
        self.enemies.add(Enemy(8050, platform_y - 120, 'flying'))
        self.enemies.add(Enemy(8350, platform_y - 180, 'flying'))  # Çok yüksek
        self.enemies.add(Enemy(8550, platform_y - 120, 'flying'))
        
        # Büyük boru finali
        self.pipes.add(Pipe(8700, SCREEN_HEIGHT - TILE_SIZE * 4, 4))
        self.pipes.add(Pipe(8850, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        
        # Bölüm 8: Ultimate Final Sprint (8800-10500) - DÜZELTİLDİ
        for i in range(12):  # 15'ten 12'ye indirildi - daha makul
            self.tiles.add(Tile(8800 + i * TILE_SIZE, platform_y - 20, 'brick'))
        
        # Ultimate coin'ler - daha dengeli dağılım
        ultimate_coins = [8850, 8950, 9050]
        for pos in ultimate_coins:
            self.tiles.add(Tile(pos, platform_y - 100, 'question'))

        ultimate_coins = [9350, 9450]
        for pos in ultimate_coins:
            self.tiles.add(Tile(pos, platform_y - 50, 'question'))
        
        # Ultimate düşman gauntlet - daha dengeli
        self.enemies.add(Enemy(8900, platform_y - 20 - 32, 'koopa'))
        self.enemies.add(Enemy(9000, platform_y - 20 - 32, 'goomba'))
        self.enemies.add(Enemy(9150, platform_y - 80, 'flying'))
        
        # Bölüm 9: Son Platform Grubu (9500-11000) - YENİ DÜZENLENDİ
        # MERDİVEN 5 - Son Yukarı Çıkış (daha kısa)
        stairs5 = StairPlatform(9500, platform_y, 6, 'up')  # 8'den 6'ya indirildi
        stairs5.add_to_group(self.tiles)
        
        # Son yüksek platform
        for i in range(3):  # 4'ten 3'e indirildi
            self.tiles.add(Tile(9800 + i * TILE_SIZE, platform_y - 180, 'brick'))  # Yükseklik azaltıldı
        
        for i in range(1):  # 4'ten 3'e indirildi
            self.tiles.add(Tile(10000 + i * TILE_SIZE, platform_y - 100, 'brick'))  # Yükseklik azaltıldı
        self.tiles.add(Tile(10025, platform_y - 240, 'question'))  # Yükseklik azaltıldı
    
        
        for i in range(3):  # 4'ten 3'e indirildi
            self.tiles.add(Tile(10150 + i * TILE_SIZE, platform_y - 180, 'brick'))  # Yükseklik azaltıldı
        
        self.tiles.add(Tile(10150, platform_y - 240, 'question'))  # Yükseklik azaltıldı
        
        # MERDİVEN 6 - Son Aşağı İniş (daha kısa)
        stairs6 = StairPlatform(10300, platform_y - 180, 5, 'down')  # 6'dan 5'e indirildi
        stairs6.add_to_group(self.tiles)
        
        # Bölüm 10: Victory Gauntlet (10500-12000) - DÜZELTİLDİ
        for i in range(10):  # 15'ten 10'a indirildi
            self.tiles.add(Tile(10500 + i * TILE_SIZE, platform_y - 20, 'brick'))
        
        # Victory coin'leri - daha dengeli
        victory_coins = [10550, 10650, 10750, 10850]
        for pos in victory_coins:
            self.tiles.add(Tile(pos, platform_y - 100, 'question'))
        
        # Victory düşman gauntlet - daha dengeli
        self.enemies.add(Enemy(10600, platform_y - 20 - 32, 'goomba'))
        self.enemies.add(Enemy(10700, platform_y - 20 - 32, 'koopa'))
        
        self.enemies.add(Enemy(10950, platform_y - 80, 'flying'))
        
        # Bölüm 11: Son Zorluk (11500-12500) - YENİ EKLENDİ
        # Son platform grubu - daha dengeli
        for i in range(3):
            self.tiles.add(Tile(11500 + i * TILE_SIZE, platform_y - 1, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(11650 + i * TILE_SIZE, platform_y - 20, 'brick'))
        for i in range(2):  # 1'den 2'ye çıkarıldı
            self.tiles.add(Tile(11800 + i * TILE_SIZE, platform_y - 30, 'brick'))
        
        self.tiles.add(Tile(11550, platform_y - 110, 'question'))
        self.tiles.add(Tile(11700, platform_y - 150, 'question'))
        self.tiles.add(Tile(11850, platform_y - 180, 'question'))
        
        # Son düşmanlar - daha dengeli
        self.enemies.add(Enemy(11600, platform_y - 60 - 32, 'koopa'))
        self.enemies.add(Enemy(11700, platform_y - 100 - 32, 'goomba'))
        self.enemies.add(Enemy(11750, platform_y - 140 - 32, 'koopa'))
        self.enemies.add(Enemy(11650, platform_y - 120, 'flying'))
        
        # Bölüm 12: Final Sprint (12000-13000) - YENİ EKLENDİ
        for i in range(8):
            self.tiles.add(Tile(12000 + i * TILE_SIZE, platform_y - 1, 'brick'))
        
        # Final coin'ler
        final_coins = [12050, 12150, 12250]
        for pos in final_coins:
            self.tiles.add(Tile(pos, platform_y - 120, 'question'))
        
        # Final düşmanlar
        self.enemies.add(Enemy(12100, platform_y - 40 - 32, 'goomba'))
        self.enemies.add(Enemy(12200, platform_y - 40 - 32, 'koopa'))
        self.enemies.add(Enemy(12150, platform_y - 100, 'flying'))
        
        # Bitiş platformu
        for i in range(6):
            self.tiles.add(Tile(12400 + i * TILE_SIZE, platform_y - 10, 'brick'))
        
        self.tiles.add(Tile(12450, platform_y - 120, 'question'))
        self.tiles.add(Tile(12550, platform_y - 120, 'question'))
        
    def create_level_7(self, level_width):
    # Level 7: Kaotik Labirent (~5.5-6 dakika) - Level 6'dan %10 daha zor ama farklı tasarım
        platform_y = SCREEN_HEIGHT - TILE_SIZE - 120
        
        # Bölüm 1: Hızlı Yükseliş (0-1200)
        # Merdiven ile agresif başlangıç
        stairs1 = StairPlatform(200, platform_y + 40, 5, 'up')
        stairs1.add_to_group(self.tiles)
        
        # Merdiven üstü tehlike
        self.enemies.add(Enemy(350, platform_y - 60 - 32, 'koopa'))
        self.enemies.add(Enemy(450, platform_y - 100 - 32, 'goomba'))
        
        # Yüksekten düşük platforma geçiş - zor
        for i in range(2):  # Tek tile
            self.tiles.add(Tile(550, platform_y - 120, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(700, platform_y - 60, 'brick'))
        for i in range(2):  # Tek tile
            self.tiles.add(Tile(880, platform_y - 10, 'brick'))
        
        self.tiles.add(Tile(560, platform_y - 210, 'question'))
        self.tiles.add(Tile(710, platform_y - 150, 'question'))
        self.tiles.add(Tile(890, platform_y - 110, 'question'))
        
        # Bölüm 2: Boru Ormanı (1200-2800)
        # Çoklu boru labirenti
        self.pipes.add(Pipe(1200, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
        self.pipes.add(Pipe(1350, SCREEN_HEIGHT - TILE_SIZE * 4, 4))
        self.pipes.add(Pipe(1500, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        self.pipes.add(Pipe(1650, SCREEN_HEIGHT - TILE_SIZE * 5, 5))
        self.pipes.add(Pipe(1800, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
        self.pipes.add(Pipe(1950, SCREEN_HEIGHT - TILE_SIZE * 4, 4))
        
        # Boru arası düşmanlar
        self.enemies.add(Enemy(1280, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(1430, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(1580, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(1730, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(1400, platform_y - 100, 'flying'))
        self.enemies.add(Enemy(1700, platform_y - 140, 'flying'))
        self.enemies.add(Enemy(1900, platform_y - 100, 'flying'))
        
        # Boru üstü platformlar
        for i in range(2):
            self.tiles.add(Tile(2100 + i * TILE_SIZE, platform_y - 80, 'brick'))
        
        self.tiles.add(Tile(2150, platform_y - 170, 'question'))
        
        # Bölüm 3: Dalga Platformları (2800-4200)
        # Yukarı-aşağı dalga deseni
        wave_platforms = [
            (2800, -10), (2920, -50), (3040, -90), (3160, -130),
            (3280, -90), (3400, -50), (3520, -10), (3640, -50),
            (3760, -90), (3880, -50), (4000, -10)
        ]
        
        for x, y_offset in wave_platforms:
            for i in range(2):
                self.tiles.add(Tile(x + i * TILE_SIZE, platform_y + y_offset, 'brick'))
        
        # Dalga coin'leri
        wave_coins = [2850, 3090, 3310, 3570, 3810, 4050]
        for pos in wave_coins:
            self.tiles.add(Tile(pos, platform_y - 180, 'question'))
        
        # Dalga düşmanları
        self.enemies.add(Enemy(2900, platform_y - 40 - 32, 'koopa'))
        self.enemies.add(Enemy(3100, platform_y - 120 - 32, 'goomba'))
        self.enemies.add(Enemy(3000, platform_y - 120, 'flying'))
        self.enemies.add(Enemy(3500, platform_y - 100, 'flying'))
        
        # CHECKPOINT 1 (4200) - 7 coin
        self.checkpoints.append(Checkpoint(4200, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
        # Bölüm 4: Çift Kat Tehlike (4200-5800)
        # Üst ve alt kat platformlar
        # Alt kat
        for i in range(3):
            self.tiles.add(Tile(4300 + i * TILE_SIZE, platform_y - 10, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(4500 + i * TILE_SIZE, platform_y - 10, 'brick'))
        for i in range(3):
            self.tiles.add(Tile(4700 + i * TILE_SIZE, platform_y - 10, 'brick'))
        
        # Üst kat
        for i in range(2):
            self.tiles.add(Tile(4350 + i * TILE_SIZE, platform_y - 140, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(4600 + i * TILE_SIZE, platform_y - 140, 'brick'))
        for i in range(2):
            self.tiles.add(Tile(4800 + i * TILE_SIZE, platform_y - 140, 'brick'))
        
        # Coin'ler
        self.tiles.add(Tile(4400, platform_y - 230, 'question'))
        self.tiles.add(Tile(4650, platform_y - 230, 'question'))
        self.tiles.add(Tile(4850, platform_y - 230, 'question'))
        
        # Her iki katta da düşman
        self.enemies.add(Enemy(4400, platform_y - 30 - 32, 'goomba'))
        self.enemies.add(Enemy(4600, platform_y - 30 - 32, 'koopa'))
        
        # Merdiven ile üste çıkış
        stairs2 = StairPlatform(5000, platform_y - 10, 6, 'up')
        stairs2.add_to_group(self.tiles)
        
        # Üst düzey platformlar
        for i in range(4):
            self.tiles.add(Tile(5200 + i * TILE_SIZE, platform_y - 160, 'brick'))
        
        self.tiles.add(Tile(5250, platform_y - 250, 'question'))
        self.tiles.add(Tile(5320, platform_y - 290, 'question'))
        
        self.enemies.add(Enemy(5300, platform_y - 180 - 32, 'koopa'))
        
        # Bölüm 5: Dar Geçit Gauntlet (5800-7200)
        # Çok dar platformlarla zorlu geçiş
        narrow_passages = [
            (5900, -10, 1), (6030, -50, 1), (6160, -90, 1),
            (6290, -50, 1), (6420, -10, 1), (6550, -30, 2),
            (6720, -70, 1), (6850, -10, 2)
        ]
        
        for x, y_offset, length in narrow_passages:
            for i in range(length):
                self.tiles.add(Tile(x + i * TILE_SIZE, platform_y + y_offset, 'brick'))
        
        # Coin'ler
        narrow_coins = [5930, 6060, 6190, 6320, 6450, 6600, 6750, 6900]
        for pos in narrow_coins:
            self.tiles.add(Tile(pos, platform_y - 170, 'question'))
        
        # Yoğun düşman yerleşimi
        self.enemies.add(Enemy(5950, platform_y - 50 - 32, 'koopa'))
        self.enemies.add(Enemy(6080, platform_y - 90 - 32, 'goomba'))
        self.enemies.add(Enemy(6210, platform_y - 130 - 32, 'koopa'))
        self.enemies.add(Enemy(6340, platform_y - 90 - 32, 'goomba'))
        
        # Bölüm 6: Boru ve Platform Kaos (7200-8600)
        # Karışık boru ve platform kombinasyonu
        self.pipes.add(Pipe(7200, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        
        for i in range(2):
            self.tiles.add(Tile(7350 + i * TILE_SIZE, platform_y - 60, 'brick'))
        
        self.pipes.add(Pipe(7500, SCREEN_HEIGHT - TILE_SIZE * 5, 5))
        
        for i in range(1):  # Tek tile
            self.tiles.add(Tile(7650, platform_y - 100, 'brick'))
        
        self.pipes.add(Pipe(7800, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        
        for i in range(2):
            self.tiles.add(Tile(7950 + i * TILE_SIZE, platform_y - 40, 'brick'))
        
        self.tiles.add(Tile(7400, platform_y - 150, 'question'))
        self.tiles.add(Tile(7650, platform_y - 190, 'question'))
        self.tiles.add(Tile(8000, platform_y - 130, 'question'))
        
        self.enemies.add(Enemy(7300, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(7450, platform_y - 60 - 32, 'goomba'))
        self.enemies.add(Enemy(7700, platform_y - 100 - 32, 'koopa'))
        self.enemies.add(Enemy(7900, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
        # CHECKPOINT 2 (8200) - 7 coin
        self.checkpoints.append(Checkpoint(8200, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=7))
        
        # Bölüm 7: Kademeli İniş (8600-10000)
        # Yukarıdan aşağıya inen merdiven sistemi
        stairs3 = StairPlatform(8600, platform_y - 10, 7, 'up')
        stairs3.add_to_group(self.tiles)
        
        # İniş sırasında platformlar
        descent_platforms = [
            (8900, -40, 2), (9050, -20, 2), (9200, -10, 3),
            (9380, -30, 2), (9550, -50, 2)
        ]
        
        for x, y_offset, length in descent_platforms:
            for i in range(length):
                self.tiles.add(Tile(x + i * TILE_SIZE, platform_y + y_offset, 'brick'))
        
        # Coin'ler
        descent_coins = [8950, 9100, 9250, 9430, 9600]
        for pos in descent_coins:
            self.tiles.add(Tile(pos, platform_y - 140, 'question'))
        
        # İniş düşmanları
        self.enemies.add(Enemy(8950, platform_y - 60 - 32, 'koopa'))
        self.enemies.add(Enemy(9100, platform_y - 40 - 32, 'goomba'))
        self.enemies.add(Enemy(9350, platform_y - 80, 'flying'))
        
        # Bölüm 8: Düşman Koridoru (10000-11200)
        # Uzun platform üzerinde yoğun düşman
        for i in range(14):
            self.tiles.add(Tile(10000 + i * TILE_SIZE, platform_y - 10, 'brick'))
        
        # Düşman dalgası
        enemy_corridor = [
            (10100, 'goomba'), (10300, 'goomba'),
            (10400, 'koopa'), (10600, 'koopa'),
            (10700, 'goomba'), (10900, 'goomba')
        ]
        
        for x, enemy_type in enemy_corridor:
            self.enemies.add(Enemy(x, platform_y - 40 - 32, enemy_type))
        
        # Üstte uçan düşmanlar
        flying_corridor = [10150, 10350, 10550, 10750, 10950]
        for x in flying_corridor:
            self.enemies.add(Enemy(x, platform_y - 110, 'flying'))
        
        # Coin'ler
        corridor_coins = [10050, 10200, 10400]
        for pos in corridor_coins:
            self.tiles.add(Tile(pos, platform_y - 120, 'question'))

        corridor_coins = [10600, 10800, 11000]
        for pos in corridor_coins:
            self.tiles.add(Tile(pos, platform_y - 60, 'question'))
        
        # Bölüm 9: Son Yükseliş (11200-12400)
        # Merdiven ile finale çıkış
        stairs4 = StairPlatform(11200, platform_y - 10, 8, 'up')
        stairs4.add_to_group(self.tiles)
        
        # Yüksek platformlar
        for i in range(3):
            self.tiles.add(Tile(11500 + i * TILE_SIZE, platform_y - 220, 'brick'))
        
        for i in range(2):
            self.tiles.add(Tile(11700 + i * TILE_SIZE, platform_y - 180, 'brick'))
        
        for i in range(2):
            self.tiles.add(Tile(11880 + i * TILE_SIZE, platform_y - 140, 'brick'))
        
        self.tiles.add(Tile(11550, platform_y - 310, 'question'))
        self.tiles.add(Tile(11750, platform_y - 270, 'question'))
        self.tiles.add(Tile(11930, platform_y - 230, 'question'))
        
        # Son düşmanlar
        self.enemies.add(Enemy(11600, platform_y - 240 - 32, 'koopa'))
        self.enemies.add(Enemy(11750, platform_y - 200 - 32, 'goomba'))
        self.enemies.add(Enemy(11930, platform_y - 160 - 32, 'koopa'))
        self.enemies.add(Enemy(11550, platform_y - 280, 'flying'))
        self.enemies.add(Enemy(11800, platform_y - 240, 'flying'))
        
        # Aşağı iniş
        stairs5 = StairPlatform(12020, platform_y - 140, 6, 'down')
        stairs5.add_to_group(self.tiles)
        
        # Bölüm 10: Finale Sprint (12400-13500)
        for i in range(10):
            self.tiles.add(Tile(12400 + i * TILE_SIZE, platform_y - 30, 'brick'))
        
        # Final coin'leri
        final_coins = [12450, 12550, 12650, 12750, 12850]
        for pos in final_coins:
            self.tiles.add(Tile(pos, platform_y - 130, 'question'))
        
        # Son düşmanlar
        self.enemies.add(Enemy(12500, platform_y - 50 - 32, 'goomba'))
        self.enemies.add(Enemy(12650, platform_y - 50 - 32, 'koopa'))
        self.enemies.add(Enemy(12800, platform_y - 50 - 32, 'goomba'))
        self.enemies.add(Enemy(12550, platform_y - 100, 'flying'))
        self.enemies.add(Enemy(12750, platform_y - 100, 'flying'))
        
        # Bitiş platformu
        for i in range(6):
            self.tiles.add(Tile(13000 + i * TILE_SIZE, platform_y - 10, 'brick'))
        
        self.tiles.add(Tile(13050, platform_y - 120, 'question'))
        self.tiles.add(Tile(13150, platform_y - 120, 'question'))

    def create_level_8(self, level_width):
    # Level 8: Nihayetçi Seviye (~6 dakika) - Level 7'den %10 daha zor
        platform_y = SCREEN_HEIGHT - TILE_SIZE - 120
        
        # Bölüm 1: Spiral Yükseliş (0-1600)
        # Dönen spiral gibi yukarı çıkan platformlar
        spiral_platforms = [
            (200, -10, 2), (380, -50, 2), (560, -90, 2),
            (740, -130, 2), (920, -170, 2), (1100, -210, 2)
        ]
        
        for x, y_offset, length in spiral_platforms:
            for i in range(length):
                self.tiles.add(Tile(x + i * TILE_SIZE, platform_y + y_offset, 'brick'))
        
        # Spiral coin'leri
        spiral_coins = [250, 430, 610, 790, 970, 1150]
        for pos in spiral_coins:
            self.tiles.add(Tile(pos, platform_y - 260, 'question'))
        
        # Spiral düşmanları - optimize sayıda
        self.enemies.add(Enemy(300, platform_y - 30 - 32, 'koopa'))
        self.enemies.add(Enemy(640, platform_y - 110 - 32, 'goomba'))
        self.enemies.add(Enemy(1000, platform_y - 190 - 32, 'koopa'))
        self.enemies.add(Enemy(450, platform_y - 120, 'flying'))
        self.enemies.add(Enemy(900, platform_y - 200, 'flying'))
        
        # Spiralden çıkış - yüksek platform
        for i in range(3):
            self.tiles.add(Tile(1300 + i * TILE_SIZE, platform_y - 240, 'brick'))
        
        self.tiles.add(Tile(1350, platform_y - 330, 'question'))
        
        # Bölüm 2: Boru Labirenti V2 (1600-3200)
        # Farklı yüksekliklerde borular - labirent gibi
        pipe_maze = [
            (1700, 2), (1900, 4), (2100, 3), (2300, 5),
            (2500, 2), (2700, 4), (2900, 3)
        ]
        
        for x, height in pipe_maze:
            self.pipes.add(Pipe(x, SCREEN_HEIGHT - TILE_SIZE * height, height))
        
        # Boru arası düşmanlar - seyrek
        self.enemies.add(Enemy(1800, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(2200, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(2600, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(2000, platform_y - 120, 'flying'))
        self.enemies.add(Enemy(2400, platform_y - 160, 'flying'))
        self.enemies.add(Enemy(2800, platform_y - 120, 'flying'))
        
        # Labirent çıkışı
        for i in range(3):
            self.tiles.add(Tile(3100 + i * TILE_SIZE, platform_y - 70, 'brick'))
        
        self.tiles.add(Tile(3150, platform_y - 160, 'question'))
        
        # Bölüm 3: Çarpraz Platformlar (3200-4800)
        # X şeklinde kesişen platformlar
        cross_platforms = [
            # Sol yukarı - sağ aşağı diyagonal
            (3300, -100, 2), (3480, -70, 2), (3660, -40, 2), (3840, -10, 2),
            # Sağ yukarı - sol aşağı diyagonal (geri dönüş)
            (4020, -30, 2), (4200, -60, 2), (4380, -90, 2), (4560, -120, 2)
        ]
        
        for x, y_offset, length in cross_platforms:
            for i in range(length):
                self.tiles.add(Tile(x + i * TILE_SIZE, platform_y + y_offset, 'brick'))
        
        # Çarpraz coin'ler
        cross_coins = [3350, 3530, 3710, 3890, 4070, 4250, 4430, 4610]
        for pos in cross_coins:
            self.tiles.add(Tile(pos, platform_y - 180, 'question'))
        
        # Çarpraz düşmanlar
        self.enemies.add(Enemy(3400, platform_y - 120 - 32, 'koopa'))
        self.enemies.add(Enemy(3760, platform_y - 60 - 32, 'goomba'))
        self.enemies.add(Enemy(4120, platform_y - 50 - 32, 'koopa'))
        self.enemies.add(Enemy(4480, platform_y - 110 - 32, 'goomba'))
        self.enemies.add(Enemy(3600, platform_y - 130, 'flying'))
        self.enemies.add(Enemy(4300, platform_y - 140, 'flying'))
        
        # CHECKPOINT 1 (4800) - 8 coin
        self.checkpoints.append(Checkpoint(4800, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=8))
        
        # Bölüm 4: Tek Tile Meydan Okuması (4800-6400)
        # Sadece tek tile'larla geçiş
        single_tiles = [
            (4950, -40), (5100, -80), (5250, -120), (5400, -160),
            (5550, -120), (5700, -80), (5850, -40), (6000, -70),
            (6150, -110), (6300, -70)
        ]
        
        for x, y_offset in single_tiles:
            self.tiles.add(Tile(x, platform_y + y_offset, 'brick'))
        
        # Tek tile coin'leri - çok zor erişim
        single_coins = [4960, 5260, 5560, 6010, 6310]
        for pos in single_coins:
            self.tiles.add(Tile(pos, platform_y - 200, 'question'))
        
        # Uçan düşmanlar - tek tile'da zorluk
        self.enemies.add(Enemy(5150, platform_y - 130, 'flying'))
        self.enemies.add(Enemy(5450, platform_y - 170, 'flying'))
        self.enemies.add(Enemy(5750, platform_y - 130, 'flying'))
        self.enemies.add(Enemy(6100, platform_y - 150, 'flying'))
        
        # Zemin düşmanları
        self.enemies.add(Enemy(5000, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(5500, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        self.enemies.add(Enemy(6000, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
        # Bölüm 5: Merdiven Piramidi (6400-8000)
        # Yukarı-Aşağı piramit
        stairs5a = StairPlatform(6500, platform_y - 20, 8, 'up')
        stairs5a.add_to_group(self.tiles)
        
        # Piramit üstü
        for i in range(3):
            self.tiles.add(Tile(6850 + i * TILE_SIZE, platform_y - 240, 'brick'))
        
        self.tiles.add(Tile(6900, platform_y - 330, 'question'))
        self.tiles.add(Tile(7000, platform_y - 330, 'question'))
        
        self.enemies.add(Enemy(6950, platform_y - 260 - 32, 'koopa'))
        self.enemies.add(Enemy(6750, platform_y - 280, 'flying'))
        
        # Aşağı iniş
        stairs5b = StairPlatform(7050, platform_y - 240, 8, 'down')
        stairs5b.add_to_group(self.tiles)
        
        # İniş sonrası
        for i in range(4):
            self.tiles.add(Tile(7450 + i * TILE_SIZE, platform_y - 30, 'brick'))
        
        self.tiles.add(Tile(7500, platform_y - 120, 'question'))
        self.tiles.add(Tile(7600, platform_y - 120, 'question'))
        
        self.enemies.add(Enemy(7550, platform_y - 50 - 32, 'goomba'))
        
        # Bölüm 6: Boru ve Platform Kaos V2 (8000-9600)
        # Karmaşık kombinasyon
        chaos_sequence = [
            ('pipe', 8100, 3), ('platform', 8300, -60, 2),
            ('pipe', 8500, 5), ('platform', 8700, -100, 1),
            ('pipe', 8850, 3), ('platform', 9050, -70, 2),
            ('pipe', 9250, 4), ('platform', 9450, -50, 3)
        ]
        
        for item in chaos_sequence:
            if item[0] == 'pipe':
                _, x, height = item
                self.pipes.add(Pipe(x, SCREEN_HEIGHT - TILE_SIZE * height, height))
            else:
                _, x, y_offset, length = item
                for i in range(length):
                    self.tiles.add(Tile(x + i * TILE_SIZE, platform_y + y_offset, 'brick'))
        
        # Kaos coin'leri
        chaos_coins = [8350, 8720, 9100, 9500]
        for pos in chaos_coins:
            self.tiles.add(Tile(pos, platform_y - 170, 'question'))
        
        # Kaos düşmanları
        self.enemies.add(Enemy(8200, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(8400, platform_y - 80 - 32, 'goomba'))
        self.enemies.add(Enemy(8900, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        self.enemies.add(Enemy(9150, platform_y - 90 - 32, 'goomba'))
        self.enemies.add(Enemy(8500, platform_y - 150, 'flying'))
        self.enemies.add(Enemy(9000, platform_y - 130, 'flying'))
        self.enemies.add(Enemy(9400, platform_y - 110, 'flying'))
        
        # CHECKPOINT 2 (9600) - 8 coin
        self.checkpoints.append(Checkpoint(9600, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=8))
        
        # Bölüm 7: Dalga Finali (9600-11200)
        # Büyük dalga platformları
        wave_final = [
            (9750, -20, 3), (9980, -60, 2), (10180, -100, 2),
            (10380, -140, 2), (10580, -100, 2), (10780, -60, 3),
            (11010, -20, 3)
        ]
        
        for x, y_offset, length in wave_final:
            for i in range(length):
                self.tiles.add(Tile(x + i * TILE_SIZE, platform_y + y_offset, 'brick'))
        
        # Dalga coin'leri
        wave_final_coins = [9800, 10030, 10230, 10430, 10630, 10830, 11060]
        for pos in wave_final_coins:
            self.tiles.add(Tile(pos, platform_y - 200, 'question'))
        
        # Dalga düşmanları
        self.enemies.add(Enemy(9850, platform_y - 40 - 32, 'koopa'))
        self.enemies.add(Enemy(10130, platform_y - 80 - 32, 'goomba'))
        self.enemies.add(Enemy(10330, platform_y - 120 - 32, 'koopa'))
        self.enemies.add(Enemy(10680, platform_y - 80 - 32, 'goomba'))
        self.enemies.add(Enemy(10080, platform_y - 140, 'flying'))
        self.enemies.add(Enemy(10480, platform_y - 180, 'flying'))
        self.enemies.add(Enemy(10880, platform_y - 120, 'flying'))
        
        # Bölüm 8: Çift Katlı Final (11200-12800)
        # Alt kat sprint
        for i in range(10):
            self.tiles.add(Tile(11300 + i * TILE_SIZE, platform_y - 20, 'brick'))
        
        # Üst kat - paralel
        for i in range(8):
            self.tiles.add(Tile(11380 + i * TILE_SIZE, platform_y - 150, 'brick'))
        
        # Coin'ler her iki katta
        double_coins_lower = [11350, 11500, 11650, 11800]
        for pos in double_coins_lower:
            self.tiles.add(Tile(pos, platform_y - 110, 'question'))
        
        double_coins_upper = [11430, 11630, 11830]
        for pos in double_coins_upper:
            self.tiles.add(Tile(pos, platform_y - 240, 'question'))
        
        # Her iki katta düşman
        self.enemies.add(Enemy(11450, platform_y - 40 - 32, 'koopa'))
        self.enemies.add(Enemy(11650, platform_y - 40 - 32, 'goomba'))
        self.enemies.add(Enemy(11500, platform_y - 170 - 32, 'koopa'))
        self.enemies.add(Enemy(11700, platform_y - 170 - 32, 'goomba'))
        self.enemies.add(Enemy(11550, platform_y - 190, 'flying'))
        self.enemies.add(Enemy(11750, platform_y - 100, 'flying'))
        
        # Bölüm 9: Son Yükseliş (12800-13800)
        # Final merdiveni
        stairs_final = StairPlatform(12800, platform_y - 20, 9, 'up')  # En uzun merdiven
        stairs_final.add_to_group(self.tiles)
        
        # Zirve platformu
        for i in range(4):
            self.tiles.add(Tile(13200 + i * TILE_SIZE, platform_y - 280, 'brick'))
        
        self.tiles.add(Tile(13250, platform_y - 370, 'question'))
        self.tiles.add(Tile(13350, platform_y - 370, 'question'))
        
        # Son düşmanlar
        self.enemies.add(Enemy(13300, platform_y - 300 - 32, 'koopa'))
        self.enemies.add(Enemy(13200, platform_y - 340, 'flying'))
        self.enemies.add(Enemy(13350, platform_y - 340, 'flying'))
        
        # Finale iniş
        stairs_finale = StairPlatform(13450, platform_y - 280, 8, 'down')
        stairs_finale.add_to_group(self.tiles)
        
        # Bölüm 10: Victory Sprint (13800-14800)
        for i in range(9):
            self.tiles.add(Tile(13900 + i * TILE_SIZE, platform_y - 30, 'brick'))
        
        # Victory coin'leri
        victory_coins = [13950, 14050, 14150, 14250, 14350]
        for pos in victory_coins:
            self.tiles.add(Tile(pos, platform_y - 130, 'question'))
        
        # Son düşmanlar
        self.enemies.add(Enemy(14000, platform_y - 50 - 32, 'koopa'))
        self.enemies.add(Enemy(14150, platform_y - 50 - 32, 'goomba'))
        self.enemies.add(Enemy(14300, platform_y - 50 - 32, 'koopa'))
        self.enemies.add(Enemy(14100, platform_y - 100, 'flying'))
        self.enemies.add(Enemy(14250, platform_y - 100, 'flying'))
        
        # Bitiş platformu
        for i in range(6):
            self.tiles.add(Tile(14500 + i * TILE_SIZE, platform_y - 10, 'brick'))
        
        self.tiles.add(Tile(14550, platform_y - 120, 'question'))
        self.tiles.add(Tile(14650, platform_y - 120, 'question'))
        
    # def create_level_9(self, level_width):
    #     # Level 9: Kaotik aksiyon (~5+ dakika) + MERDİVENLER
    #     platform_y = SCREEN_HEIGHT - TILE_SIZE - 120
        
    #     # Bölüm 1: Hızlı başlangıç (0-1400)
    #     for i in range(2):
    #         self.tiles.add(Tile(250 + i * TILE_SIZE, platform_y + 40, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(550 + i * TILE_SIZE, platform_y, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(850 + i * TILE_SIZE, platform_y - 40, 'brick'))
    #     self.tiles.add(Tile(350, platform_y - 40, 'question'))
    #     self.tiles.add(Tile(650, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(950, platform_y - 80, 'question'))
    #     self.enemies.add(Enemy(450, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(750, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(1050, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(700, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
        
    #     # MERDİVEN 1 - Yukarı
    #     stairs1 = StairPlatform(1200, platform_y, 5, 'up')
    #     stairs1.add_to_group(self.tiles)
        
    #     # Bölüm 2: Uçan gauntlet (1400-2600)
    #     self.enemies.add(Enemy(1500, platform_y - 90, 'flying'))
    #     self.enemies.add(Enemy(1700, platform_y - 100, 'flying'))  # Düzeltildi: -110 -> -100
    #     self.enemies.add(Enemy(1900, platform_y - 100, 'flying'))
    #     for i in range(3):
    #         self.tiles.add(Tile(2200 + i * TILE_SIZE, platform_y, 'brick'))
    #     self.tiles.add(Tile(2300, platform_y - 80, 'question'))
    #     self.enemies.add(Enemy(2400, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
    #     # Bölüm 3: Boru labirenti (2600-4200)
    #     self.pipes.add(Pipe(2700, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
    #     self.enemies.add(Enemy(2800, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.pipes.add(Pipe(3000, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
    #     self.enemies.add(Enemy(3100, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     self.pipes.add(Pipe(3350, SCREEN_HEIGHT - TILE_SIZE * 4, 4))
    #     self.pipes.add(Pipe(3700, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
    #     self.enemies.add(Enemy(3800, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     for i in range(5):
    #         self.tiles.add(Tile(4100 + i * TILE_SIZE, platform_y, 'brick'))
    #     self.tiles.add(Tile(4200, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(4400, platform_y - 80, 'question'))
        
    #     # CHECKPOINT 1 (5 coin)
    #     self.checkpoints.append(Checkpoint(4650, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
    #     # MERDİVEN 2 - Aşağı
    #     stairs2 = StairPlatform(4850, platform_y - 80, 4, 'down')
    #     stairs2.add_to_group(self.tiles)
        
    #     # Bölüm 4: Düşman ordusu (4650-6300)
    #     self.enemies.add(Enemy(4950, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(5100, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(5250, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(5400, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(5550, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(5150, platform_y - 100, 'flying'))
    #     self.enemies.add(Enemy(5400, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     for i in range(7):
    #         self.tiles.add(Tile(5900 + i * TILE_SIZE, platform_y, 'brick'))
    #     self.tiles.add(Tile(6000, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(6200, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(6400, platform_y - 80, 'question'))
        
    #     # Bölüm 5: Zigzag ekstrem (6300-7800)
    #     for i in range(2):
    #         self.tiles.add(Tile(6800 + i * TILE_SIZE, platform_y - 60, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(7100 + i * TILE_SIZE, platform_y - 100, 'brick'))
    #     self.tiles.add(Tile(6900, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(7200, platform_y - 100, 'question'))
    #     self.enemies.add(Enemy(7000, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(7300, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(7150, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
        
    #     # Bölüm 6: Orta yoğun (7800-9300)
    #     for i in range(8):
    #         self.tiles.add(Tile(7800 + i * TILE_SIZE, platform_y, 'brick'))
    #     self.tiles.add(Tile(7900, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(8100, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(8300, platform_y - 80, 'question'))
    #     self.enemies.add(Enemy(8000, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(8200, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(8400, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(8150, platform_y - 100, 'flying'))
    #     self.enemies.add(Enemy(8350, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
        
    #     # CHECKPOINT 2 (5 coin)
    #     self.checkpoints.append(Checkpoint(8800, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
    #     # Bölüm 7: Karma (8800-10300)
    #     for i in range(2):
    #         self.tiles.add(Tile(9100 + i * TILE_SIZE, platform_y - 40, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(9400 + i * TILE_SIZE, platform_y - 80, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(9700 + i * TILE_SIZE, platform_y - 40, 'brick'))
    #     self.tiles.add(Tile(9200, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(9500, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(9800, platform_y - 80, 'question'))
    #     self.enemies.add(Enemy(9200, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(9350, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     self.enemies.add(Enemy(9500, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(9800, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
    #     # Bölüm 8: Boru finale (10300-11700)
    #     self.pipes.add(Pipe(10300, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
    #     self.pipes.add(Pipe(10650, SCREEN_HEIGHT - TILE_SIZE * 4, 4))
    #     self.enemies.add(Enemy(10400, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(10750, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
    #     # Bölüm 9: Final sprint (11700-14000) - EKSİKLİK DOLDURULDU
    #     for i in range(12):
    #         self.tiles.add(Tile(11100 + i * TILE_SIZE, platform_y, 'brick'))
    #     self.tiles.add(Tile(11200, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(11400, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(11600, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(11800, platform_y - 80, 'question'))
    #     self.enemies.add(Enemy(11300, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(11500, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(11700, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(11900, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(11550, platform_y - 100, 'flying'))
    #     self.enemies.add(Enemy(11850, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
        
    #     for i in range(7):
    #         self.tiles.add(Tile(12200 + i * TILE_SIZE, platform_y - 60, 'brick'))
    #     self.tiles.add(Tile(12300, platform_y - 100, 'question'))
    #     self.enemies.add(Enemy(12400, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(12600, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))

    # def create_level_10(self, level_width):
    #     # Level 10: ULTIMATE CHALLENGE (~6+ dakika) - En zor level
    #     platform_y = SCREEN_HEIGHT - TILE_SIZE - 120
        
    #     # Bölüm 1: İmkansız başlangıç (0-1600)
    #     for i in range(2):
    #         self.tiles.add(Tile(200 + i * TILE_SIZE, platform_y + 60, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(500 + i * TILE_SIZE, platform_y + 20, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(800 + i * TILE_SIZE, platform_y - 20, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(1100 + i * TILE_SIZE, platform_y - 60, 'brick'))
        
    #     self.tiles.add(Tile(350, platform_y, 'question'))
    #     self.tiles.add(Tile(650, platform_y - 40, 'question'))
    #     self.tiles.add(Tile(950, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(1200, platform_y - 80, 'question'))
        
    #     self.enemies.add(Enemy(450, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(750, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(1050, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(1350, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(900, platform_y - 100, 'flying'))
        
    #     # Bölüm 2: Uçan cehennemi (1600-3000)
    #     self.enemies.add(Enemy(1800, platform_y - 80, 'flying'))
    #     self.enemies.add(Enemy(2000, platform_y - 110, 'flying'))
    #     self.enemies.add(Enemy(2200, platform_y - 100, 'flying'))
    #     self.enemies.add(Enemy(2400, platform_y - 120, 'flying'))
    #     self.enemies.add(Enemy(2600, platform_y - 100, 'flying'))
        
    #     for i in range(4):
    #         self.tiles.add(Tile(2900 + i * TILE_SIZE, platform_y, 'brick'))
    #     self.tiles.add(Tile(3000, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(3150, platform_y - 80, 'question'))
    #     self.enemies.add(Enemy(3100, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
    #     # Bölüm 3: Boru ultimate maze (3000-4800)
    #     self.pipes.add(Pipe(3500, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
    #     self.enemies.add(Enemy(3600, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.pipes.add(Pipe(3800, SCREEN_HEIGHT - TILE_SIZE * 4, 4))
    #     self.enemies.add(Enemy(3900, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     self.pipes.add(Pipe(4150, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
    #     self.enemies.add(Enemy(4250, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.pipes.add(Pipe(4500, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
        
    #     for i in range(5):
    #         self.tiles.add(Tile(4900 + i * TILE_SIZE, platform_y, 'brick'))
    #     self.tiles.add(Tile(5000, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(5200, platform_y - 80, 'question'))
        
    #     # CHECKPOINT 1 (5 coin)
    #     self.checkpoints.append(Checkpoint(5450, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
    #     # Bölüm 4: Düşman armageddon (5450-7200)
    #     self.enemies.add(Enemy(5750, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(5900, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(6050, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(6200, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(6350, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(6500, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(5950, platform_y - 100, 'flying'))
    #     self.enemies.add(Enemy(6200, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     self.enemies.add(Enemy(6450, platform_y - 100, 'flying'))  # Düzeltildi: -110 -> -100
        
    #     for i in range(8):
    #         self.tiles.add(Tile(6850 + i * TILE_SIZE, platform_y, 'brick'))
    #     self.tiles.add(Tile(6950, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(7150, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(7350, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(7550, platform_y - 80, 'question'))
        
    #     # Bölüm 5: Hassas platform labirenti (7200-8800)
    #     for i in range(2):
    #         self.tiles.add(Tile(7950 + i * TILE_SIZE, platform_y - 80, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(8300 + i * TILE_SIZE, platform_y - 100, 'brick'))
        
    #     self.tiles.add(Tile(8050, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(8400, platform_y - 100, 'question'))
        
    #     self.enemies.add(Enemy(8150, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(8500, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(8350, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
        
    #     # Bölüm 6: Orta checkpoint zorluğu (8800-10300)
    #     for i in range(6):
    #         self.tiles.add(Tile(9150 + i * TILE_SIZE, platform_y, 'brick'))
        
    #     self.tiles.add(Tile(9250, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(9450, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(9650, platform_y - 80, 'question'))
        
    #     self.enemies.add(Enemy(9350, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(9550, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(9750, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(9450, platform_y - 100, 'flying'))
        
    #     # CHECKPOINT 2 (5 coin)
    #     self.checkpoints.append(Checkpoint(10000, SCREEN_HEIGHT - TILE_SIZE - 120, required_coins=5))
        
    #     # Bölüm 7: Zigzag ölüm tüneli (10300-11900)
    #     for i in range(2):
    #         self.tiles.add(Tile(10300 + i * TILE_SIZE, platform_y + 40, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(10600 + i * TILE_SIZE, platform_y - 40, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(10900 + i * TILE_SIZE, platform_y - 80, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(11200 + i * TILE_SIZE, platform_y - 100, 'brick'))
        
    #     self.tiles.add(Tile(10400, platform_y - 40, 'question'))
    #     self.tiles.add(Tile(10700, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(11000, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(11300, platform_y - 100, 'question'))
        
    #     self.enemies.add(Enemy(10450, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(10750, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(11050, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(11350, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(10700, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     self.enemies.add(Enemy(11000, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     self.enemies.add(Enemy(11300, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
        
    #     # Bölüm 8: Son boru cehennemi (11900-13400)
    #     self.pipes.add(Pipe(11700, SCREEN_HEIGHT - TILE_SIZE * 2, 2))
    #     self.pipes.add(Pipe(12000, SCREEN_HEIGHT - TILE_SIZE * 4, 4))
    #     self.pipes.add(Pipe(12350, SCREEN_HEIGHT - TILE_SIZE * 3, 3))
        
    #     self.enemies.add(Enemy(11800, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(12100, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(12450, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(12050, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     self.enemies.add(Enemy(12400, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
        
    #     # Bölüm 9: Pre-finale gauntlet (13400-14900)
    #     for i in range(7):
    #         self.tiles.add(Tile(12800 + i * TILE_SIZE, platform_y, 'brick'))
        
    #     self.tiles.add(Tile(12900, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(13100, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(13300, platform_y - 80, 'question'))
        
    #     self.enemies.add(Enemy(13000, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(13200, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(13400, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(13150, platform_y - 100, 'flying'))
    #     self.enemies.add(Enemy(13350, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
        
    #     # Bölüm 10: ULTIMATE FINALE (14900-18000)
    #     for i in range(2):
    #         self.tiles.add(Tile(13800 + i * TILE_SIZE, platform_y - 60, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(14150 + i * TILE_SIZE, platform_y - 100, 'brick'))
    #     for i in range(2):
    #         self.tiles.add(Tile(14500 + i * TILE_SIZE, platform_y - 60, 'brick'))
        
    #     self.tiles.add(Tile(13900, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(14250, platform_y - 100, 'question'))
    #     self.tiles.add(Tile(14600, platform_y - 80, 'question'))
        
    #     self.enemies.add(Enemy(13900, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(14050, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     self.enemies.add(Enemy(14250, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(14400, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     self.enemies.add(Enemy(14600, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
        
    #     self.pipes.add(Pipe(14900, SCREEN_HEIGHT - TILE_SIZE * 4, 4))
        
    #     # Final sprint - son düşman dalgası (15300-19000) - EKSİKLİK DOLDURULDU
    #     for i in range(14):
    #         self.tiles.add(Tile(15300 + i * TILE_SIZE, platform_y, 'brick'))
        
    #     self.tiles.add(Tile(15400, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(15600, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(15800, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(16000, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(16200, platform_y - 80, 'question'))
        
    #     self.enemies.add(Enemy(15500, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(15700, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(15900, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(16100, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(16300, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
    #     self.enemies.add(Enemy(15650, platform_y - 100, 'flying'))
    #     self.enemies.add(Enemy(15950, platform_y - 100, 'flying'))  # Düzeltildi: -120 -> -100
    #     self.enemies.add(Enemy(16250, platform_y - 100, 'flying'))  # Düzeltildi: -110 -> -100
        
    #     # Ekstra son platformlar
    #     for i in range(6):
    #         self.tiles.add(Tile(16700 + i * TILE_SIZE, platform_y - 60, 'brick'))
        
    #     self.tiles.add(Tile(16800, platform_y - 80, 'question'))
        
    #     self.enemies.add(Enemy(16800, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(16950, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
    #     # Son çeyrek düşman
    #     for i in range(5):
    #         self.tiles.add(Tile(17200 + i * TILE_SIZE, platform_y - 40, 'brick'))
        
    #     self.tiles.add(Tile(17300, platform_y - 100, 'question'))
    #     self.enemies.add(Enemy(17300, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(17450, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))
        
    #     # Victory platformları
    #     for i in range(8):
    #         self.tiles.add(Tile(17700 + i * TILE_SIZE, platform_y, 'brick'))
        
    #     self.tiles.add(Tile(17800, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(18000, platform_y - 80, 'question'))
    #     self.tiles.add(Tile(18200, platform_y - 80, 'question'))
        
    #     self.enemies.add(Enemy(17900, SCREEN_HEIGHT - TILE_SIZE - 32, 'koopa'))
    #     self.enemies.add(Enemy(18100, SCREEN_HEIGHT - TILE_SIZE - 32, 'goomba'))

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            mouse_pos = pygame.mouse.get_pos()
            
            if self.state == MENU:
                for button in self.menu_buttons:
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        if button.text == "KULLANICI SEC":
                            self.state = USER_SELECT
                            self.user_list_offset = 0
                            self.create_buttons()
                        elif button.text == "OYUN MODU SEC":
                            self.state = MODE_SELECT
                        elif button.text == "CIKIS":
                            pygame.quit()
                            sys.exit()
            
            elif self.state == USER_SELECT:
                if self.input_box:
                    result = self.input_box.handle_event(event)
                    if result is not None:
                        self.create_new_user(result)
                        self.input_box = None
                        self.create_buttons()
                else:
                    for button in self.user_buttons:
                        button.check_hover(mouse_pos)
                        if button.is_clicked(mouse_pos, event):
                            if button.text == "GERI":
                                self.state = MENU
                            elif button.text == "YUKARI":
                                if self.user_list_offset > 0:
                                    self.user_list_offset -= 1
                                    self.create_buttons()
                            elif button.text == "ASAGI":
                                if self.user_list_offset + 5 < len(self.users):
                                    self.user_list_offset += 1
                                    self.create_buttons()
                            elif button.text == "YENI KULLANICI":
                                self.input_box = InputBox(SCREEN_WIDTH//2 - 150, 300, 300, 50)
                            else:
                                self.current_user = button.text
                                self.create_buttons()
                                self.state = LEVEL_SELECT
            
            elif self.state == MODE_SELECT:
                for button in self.mode_buttons:
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        if button.text == "GERI":
                            self.state = MENU
                        elif button.text == "TEK OYUNCU":
                            self.game_mode = "single"
                            self.state = LEVEL_SELECT
                        elif button.text == "IKI OYUNCULU":
                            self.game_mode = "multi"
                            self.state = LEVEL_SELECT
            
            elif self.state == LEVEL_SELECT:
                for i, button in enumerate(self.level_buttons):
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        if button.text == "GERI":
                            self.state = MENU
                        elif i < self.max_levels:
                            if self.current_user and self.current_user in self.users:
                                max_unlocked = self.users[self.current_user]['max_level_unlocked']
                                if i < max_unlocked:
                                    self.current_level = i + 1
                                    self.create_level(self.current_level)
                                    self.state = PLAYING
                            else:
                                if i == 0:
                                    self.current_level = 1
                                    self.create_level(self.current_level)
                                    self.state = PLAYING
            
            elif self.state == PLAYING:
                for button in self.game_buttons:
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        if button.text == "DURAKLAT":
                            self.state = PAUSED
                        elif button.text == "YENIDEN":
                            self.create_level(self.current_level)
                        elif button.text == "MENU":
                            self.state = MENU
            
            elif self.state == PAUSED:
                for button in self.pause_buttons:
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        if button.text == "DEVAM ET":
                            self.state = PLAYING
                        elif button.text == "YENIDEN BASLAT":
                            self.create_level(self.current_level)
                            self.state = PLAYING
                        elif button.text == "MENU":
                            self.state = MENU
            
            elif self.state == LEVEL_COMPLETE:
                for button in self.level_complete_buttons:
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        if button.text == "SONRAKI LEVEL":
                            if self.current_level < self.max_levels:
                                self.current_level += 1
                                if self.current_user and self.current_user in self.users:
                                    if self.current_level > self.users[self.current_user]['max_level_unlocked']:
                                        SaveManager.update_user(self.current_user, {
                                            'max_level_unlocked': self.current_level
                                        })
                                        self.users = SaveManager.load_users()
                                self.create_level(self.current_level)
                                self.state = PLAYING
                            else:
                                self.state = GAME_COMPLETE
                        elif button.text == "MENU":
                            self.state = MENU
            
            elif self.state == GAME_OVER:
                for button in self.game_over_buttons:
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        if button.text == "YENIDEN BASLA":
                            self.create_level(self.current_level)
                            self.state = PLAYING
                        elif button.text == "MENU":
                            self.state = MENU
            
            elif self.state == GAME_COMPLETE:
                for button in self.game_complete_buttons:
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        if button.text == "MENU":
                            self.state = MENU

    def create_new_user(self, username):
        if username.strip():
            SaveManager.create_user(username)
            self.users = SaveManager.load_users()
            self.current_user = username
            self.create_buttons()

    def update(self):
        if self.state == PLAYING:
            self.clouds.update()
            self.butterflies.update()
            self.bees.update()
            
            # Oyuncuları güncelle
            if self.game_mode == "single":
                self.player1.update(self.tiles, self.enemies, self.items, self.pipes, 
                                {'left': pygame.K_LEFT, 'right': pygame.K_RIGHT, 'jump': pygame.K_UP})
                self.player1.check_coin_to_life()
            else:
                self.player1.update(self.tiles, self.enemies, self.items, self.pipes,
                                {'left': pygame.K_a, 'right': pygame.K_d, 'jump': pygame.K_w})
                if self.player2:
                    self.player2.update(self.tiles, self.enemies, self.items, self.pipes,
                                    {'left': pygame.K_LEFT, 'right': pygame.K_RIGHT, 'jump': pygame.K_UP})
                    self.player1.check_coin_to_life()
                    self.player2.check_coin_to_life()
            
            self.enemies.update(self.tiles, self.pipes)
            
            for tile in self.tiles:
                if hasattr(tile, 'update'):
                    tile.update()

            # Soru bloklarından coin item çıkar
            for tile in self.tiles:
                if tile.type == 'question' and tile.hit and not tile.coin_created:
                    tile.coin_created = True
                    coin_item = Item(tile.rect.centerx - 15, tile.rect.top, 'coin')
                    self.items.add(coin_item)
                    self.particles.append(ParticleEffect(tile.rect.centerx, tile.rect.top, GOLD, 'coin'))
                    
                    # COIN EKLEMEYİ BURAYA TAŞIYORUZ ←
                    # En yakın oyuncuya coin ver (multiplayer için)
                    if self.game_mode == "single":
                        self.player1.coins += 0
                        self.player1.score += 000
                    else:
                        # İki oyuncu modunda, bloğa en yakın oyuncuya coin ver
                        players = [self.player1]
                        if self.player2:
                            players.append(self.player2)
                        
                        closest_player = min(players, 
                                        key=lambda p: abs(p.rect.centerx - tile.rect.centerx))
                        closest_player.coins += 0
                        closest_player.score += 0    
            
            # Items güncelleme - tiles ve pipes parametreleri eklendi
            for item in self.items:
                item.update(self.tiles, self.pipes)
            
            for particle in self.particles[:]:
                particle.update()
                if particle.is_finished():
                    self.particles.remove(particle)
            
            # Kamera güncelleme
            if self.game_mode == "single":
                self.camera.update(self.player1)
            else:
                # İki oyuncu modunda kamerayı ortaya konumlandır
                center_x = (self.player1.rect.centerx + self.player2.rect.centerx) // 2
                center_y = (self.player1.rect.centery + self.player2.rect.centery) // 2
                
                class TempSprite:
                    def __init__(self, rect):
                        self.rect = rect
                
                temp_rect = pygame.Rect(center_x, center_y, 1, 1)
                temp_sprite = TempSprite(temp_rect)
                self.camera.update(temp_sprite)
            
            self.check_collisions()

            for checkpoint in self.checkpoints:
                checkpoint.update()
                players_to_check = [self.player1]
                if self.game_mode == "multi" and self.player2:
                    players_to_check.append(self.player2)
                
                for player in players_to_check:
                    if player.rect.colliderect(checkpoint.rect):
                        result = checkpoint.activate(player)
                        if result:
                            # SPAWN NOKTASINI KAYDET ← BU KISMI EKLE
                            self.last_activated_checkpoint = checkpoint
                            self.particles.append(ParticleEffect(
                                checkpoint.rect.centerx, 
                                checkpoint.rect.centery, 
                                GOLD, 
                                'coin'
                            ))
                            print(f"Checkpoint aktif! Spawn noktası güncellendi: ({checkpoint.rect.x}, {checkpoint.rect.y})")
            
            # Prenses ile çarpışma kontrolü
            if not self.level_complete:
                # Her iki oyuncu için kontrol
                players_to_check = [self.player1]
                if self.game_mode == "multi" and self.player2:
                    players_to_check.append(self.player2)
                
                for player in players_to_check:
                    if player.rect.colliderect(self.princess.rect):
                        self.level_complete = True
                        self.level_complete_timer = 60
                        # Skorları kaydet
                        if self.current_user and self.current_user in self.users:
                            if player.score > self.users[self.current_user]['high_score']:
                                SaveManager.update_user(self.current_user, {
                                    'high_score': player.score,
                                    'coins_collected': self.users[self.current_user]['coins_collected'] + player.coins,
                                    'levels_completed': self.users[self.current_user]['levels_completed'] + 1
                                })
                                self.users = SaveManager.load_users()
                        break
            
            # Level tamamlama timer'ı
            if self.level_complete:
                self.level_complete_timer -= 1
                if self.level_complete_timer <= 0:
                    self.state = LEVEL_COMPLETE
            
            # Oyun bitti kontrolü
            if self.game_mode == "single":
                if self.player1.lives <= 0:
                    self.state = GAME_OVER
                elif self.player1.rect.top > SCREEN_HEIGHT + 200:  # Düşme kontrolü
                    self.player1.die(self)  # ← self parametresi eklendi
            else:
                if self.player2:
                    if self.player1.lives <= 0 and self.player2.lives <= 0:
                        self.state = GAME_OVER
                    else:
                        # Oyuncular ayrı ayrı düşme kontrolü
                        if self.player1.rect.top > SCREEN_HEIGHT + 200:
                            self.player1.die(self)
                        if self.player2.rect.top > SCREEN_HEIGHT + 200:
                            self.player2.die(self)
                else:
                    if self.player1.lives <= 0:
                        self.state = GAME_OVER
                    elif self.player1.rect.top > SCREEN_HEIGHT + 200:
                        self.player1.die(self)

    def check_collisions(self):
        # Oyuncu-düşman çarpışmaları
        players = [self.player1]
        if self.game_mode == "multi" and self.player2:
            players.append(self.player2)
        
        for player in players:
            enemies_hit = pygame.sprite.spritecollide(player, self.enemies, False)
            for enemy in enemies_hit:
                if player.vel_y > 0 and player.rect.bottom < enemy.rect.centery:
                    enemy.alive = False
                    player.vel_y = -10
                    player.score += 100
                    self.particles.append(ParticleEffect(enemy.rect.centerx, enemy.rect.centery, RED, 'enemy_death'))
                    enemy.kill()
                elif not player.invincible:
                    player.hit(self)
        
        # Oyuncu-eşya çarpışmaları
        for player in players:
            items_hit = pygame.sprite.spritecollide(player, self.items, True)
            for item in items_hit:
                if item.type == 'coin':
                    player.coins += 1
                    player.score += 200
                    self.particles.append(ParticleEffect(item.rect.centerx, item.rect.centery, GOLD))
                elif item.type == 'mushroom':
                    player.grow()
                    player.score += 1000
                elif item.type == 'flower':
                    player.get_fire_power()
                    player.score += 1000
                elif item.type == 'star':
                    player.get_star()
                    player.score += 1000

    def draw(self):
        screen.fill(SKY_BLUE)
        
        if self.state == MENU:
            self.draw_menu()
        elif self.state == USER_SELECT:
            self.draw_user_select()
        elif self.state == MODE_SELECT:
            self.draw_mode_select()
        elif self.state == LEVEL_SELECT:
            self.draw_level_select()
        elif self.state == PLAYING:
            self.draw_game()
        elif self.state == PAUSED:
            self.draw_game()
            self.draw_pause_menu()
        elif self.state == LEVEL_COMPLETE:
            self.draw_game()
            self.draw_level_complete()
        elif self.state == GAME_OVER:
            self.draw_game_over()
        elif self.state == GAME_COMPLETE:
            self.draw_game_complete()

    def draw_menu(self):
        self.clouds.draw(screen)
        self.butterflies.draw(screen)
        self.bees.draw(screen)
        self.flowers.draw(screen)
        
        title_text = COURIER_FONT_XXLARGE.render("SUPER MARIO", True, RED)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 100))
        
        for button in self.menu_buttons:
            button.draw(screen)

    def draw_user_select(self):
        screen.fill(SKY_BLUE)
        
        self.clouds.draw(screen)
        self.butterflies.draw(screen)
        self.bees.draw(screen)
        self.flowers.draw(screen)
        
        title_text = COURIER_FONT_XLARGE.render("KULLANICI SEC", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 100))
        
        if self.input_box:
            self.input_box.draw(screen)
            instruction_text = COURIER_FONT.render("Kullanici adini gir ve ENTER tusuna bas", True, WHITE)
            screen.blit(instruction_text, (SCREEN_WIDTH//2 - instruction_text.get_width()//2, 370))
        else:
            for button in self.user_buttons:
                button.draw(screen)
            
            user_count_text = COURIER_FONT_SMALL.render(f"Toplam {len(self.users)} kullanici", True, WHITE)
            screen.blit(user_count_text, (SCREEN_WIDTH//2 - user_count_text.get_width()//2, 600))

    def draw_mode_select(self):
        screen.fill(SKY_BLUE)
        
        self.clouds.draw(screen)
        self.butterflies.draw(screen)
        self.bees.draw(screen)
        self.flowers.draw(screen)
        
        title_text = COURIER_FONT_XLARGE.render("OYUN MODU SEC", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 100))
        
        for button in self.mode_buttons:
            button.draw(screen)

    def draw_level_select(self):
        screen.fill(SKY_BLUE)
        
        self.clouds.draw(screen)
        self.butterflies.draw(screen)
        self.bees.draw(screen)
        self.flowers.draw(screen)
        
        title_text = COURIER_FONT_XLARGE.render("SEVIYE SEC", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 100))
        
        if self.current_user:
            info_text = COURIER_FONT.render(f"Kullanici: {self.current_user}", True, WHITE)
            screen.blit(info_text, (SCREEN_WIDTH//2 - info_text.get_width()//2, 170))
        
        for button in self.level_buttons:
            button.draw(screen)

    def draw_game(self):
        screen.fill(SKY_BLUE)
        
        self.clouds.draw(screen)
        self.butterflies.draw(screen)
        self.bees.draw(screen)
        self.flowers.draw(screen)

        for deco in self.static_decorations:
            screen_pos = (deco.x + self.camera.camera.x, deco.y + self.camera.camera.y)
            # Sadece ekranda olanları çiz
            if -100 < screen_pos[0] < SCREEN_WIDTH + 100:
                screen.blit(deco.image, screen_pos)
        
        for tile in self.tiles:
            screen.blit(tile.image, self.camera.apply(tile))
        
        for pipe in self.pipes:
            screen.blit(pipe.image, self.camera.apply(pipe))
        
        for enemy in self.enemies:
            screen.blit(enemy.image, self.camera.apply(enemy))

        for checkpoint in self.checkpoints:
            screen.blit(checkpoint.image, self.camera.apply(checkpoint))    
        
        for item in self.items:
            screen.blit(item.image, self.camera.apply(item))
        
        for particle in self.particles:
            particle.draw(screen, self.camera)
        
        if self.game_mode == "single":
            screen.blit(self.player1.image, self.camera.apply(self.player1))
        else:
            screen.blit(self.player1.image, self.camera.apply(self.player1))
            if self.player2:
                screen.blit(self.player2.image, self.camera.apply(self.player2))
        
        if self.princess:
            screen.blit(self.princess.image, self.camera.apply(self.princess))
        
        self.draw_hud()

        if self.progress_bar:
            active_player = self.player1
            self.progress_bar.draw(screen, active_player.rect.x, self.checkpoints)
        
        for button in self.game_buttons:
            button.draw(screen)
        
        self.draw_powerup_info()

    def draw_hud(self):
        score_text = COURIER_FONT.render(f"SKOR: {self.player1.score}", True, WHITE)
        screen.blit(score_text, (20, 20))
        
        for i in range(self.player1.lives):
            self.draw_pixel_heart(20 + i * 30, 60)
        
        coin_color = GREEN if self.player1.coins >= 3 else GOLD
        coin_text = COURIER_FONT.render(f"COIN: {self.player1.coins}/3", True, coin_color)
        screen.blit(coin_text, (20, 100))
        
        if self.game_mode == "multi" and self.player2:
            score_text2 = COURIER_FONT.render(f"SKOR 2: {self.player2.score}", True, WHITE)
            screen.blit(score_text2, (SCREEN_WIDTH - 200, 20))
            
            for i in range(self.player2.lives):
                self.draw_pixel_heart(SCREEN_WIDTH - 150 + i * 30, 60, BLUE)
            
            coin_color2 = GREEN if self.player2.coins >= 3 else GOLD
            coin_text2 = COURIER_FONT.render(f"COIN 2: {self.player2.coins}/3", True, coin_color2)
            screen.blit(coin_text2, (SCREEN_WIDTH - 200, 100))
        
        level_text = COURIER_FONT.render(f"SEVIYE: {self.current_level}", True, WHITE)
        screen.blit(level_text, (SCREEN_WIDTH//2 - level_text.get_width()//2, 20))
        
        if self.current_user:
            user_text = COURIER_FONT_SMALL.render(f"KULLANICI: {self.current_user}", True, WHITE)
            screen.blit(user_text, (20, SCREEN_HEIGHT - 40))

        if self.last_activated_checkpoint:
            spawn_text = COURIER_FONT_SMALL.render("SPAWN: CHECKPOINT", True, GREEN)
        else:
            spawn_text = COURIER_FONT_SMALL.render("SPAWN: BASLANGIC", True, YELLOW)
        screen.blit(spawn_text, (SCREEN_WIDTH - 200, SCREEN_HEIGHT - 40))    
    
    def draw_powerup_info(self):
        info_x = 20
        info_y = 140
        info_spacing = 35
        symbol_size = 25
        
        mushroom_surf = pygame.Surface((symbol_size, symbol_size), pygame.SRCALPHA)
        pygame.draw.ellipse(mushroom_surf, RED, (2, 8, 21, 14))
        pygame.draw.circle(mushroom_surf, RED, (12, 10), 10)
        pygame.draw.circle(mushroom_surf, WHITE, (8, 6), 4)
        pygame.draw.circle(mushroom_surf, WHITE, (16, 6), 4)
        pygame.draw.rect(mushroom_surf, WHITE, (9, 16, 7, 9))
        screen.blit(mushroom_surf, (info_x, info_y))
        text1 = COURIER_FONT_SMALL.render("Buyut", True, WHITE)
        screen.blit(text1, (info_x + symbol_size + 10, info_y + 5))
        
        flower_surf = pygame.Surface((symbol_size, symbol_size), pygame.SRCALPHA)
        pygame.draw.circle(flower_surf, ORANGE, (12, 10), 8)
        pygame.draw.circle(flower_surf, RED, (8, 6), 3)
        pygame.draw.circle(flower_surf, RED, (16, 6), 3)
        pygame.draw.circle(flower_surf, RED, (8, 14), 3)
        pygame.draw.circle(flower_surf, RED, (16, 14), 3)
        pygame.draw.circle(flower_surf, YELLOW, (12, 10), 4)
        pygame.draw.rect(flower_surf, GREEN, (11, 18, 3, 7))
        screen.blit(flower_surf, (info_x, info_y + info_spacing))
        text2 = COURIER_FONT_SMALL.render("Ates", True, WHITE)
        screen.blit(text2, (info_x + symbol_size + 10, info_y + info_spacing + 5))
        
        star_surf = pygame.Surface((symbol_size, symbol_size), pygame.SRCALPHA)
        points = []
        for i in range(10):
            angle = i * 36 - 90
            r = 12 if i % 2 == 0 else 6
            x = 12 + r * pygame.math.Vector2(1, 0).rotate(angle).x
            y = 12 + r * pygame.math.Vector2(1, 0).rotate(angle).y
            points.append((x, y))
        pygame.draw.polygon(star_surf, GOLD, points)
        screen.blit(star_surf, (info_x, info_y + info_spacing * 2))
        text3 = COURIER_FONT_SMALL.render("Gucsuz", True, WHITE)
        screen.blit(text3, (info_x + symbol_size + 10, info_y + info_spacing * 2 + 5))
        
        coin_surf = pygame.Surface((symbol_size, symbol_size), pygame.SRCALPHA)
        pygame.draw.circle(coin_surf, GOLD, (12, 12), 10)
        pygame.draw.circle(coin_surf, YELLOW, (12, 12), 8)
        pygame.draw.circle(coin_surf, GOLD, (12, 12), 4)
        screen.blit(coin_surf, (info_x, info_y + info_spacing * 3))
        text4 = COURIER_FONT_SMALL.render("3=Can", True, WHITE)
        screen.blit(text4, (info_x + symbol_size + 10, info_y + info_spacing * 3 + 5))

    def draw_pixel_heart(self, x, y, color=RED):
        heart_surf = pygame.Surface((20, 18), pygame.SRCALPHA)
        
        pixels = [
            "  XX  XX  ",
            " XXXXXXXXX ",
            "XXXXXXXXXXX",
            "XXXXXXXXXXX",
            "XXXXXXXXXXX",
            " XXXXXXXXX ",
            "  XXXXXXX  ",
            "   XXXXX   ",
            "    XXX    ",
            "     X     "
        ]
        
        for row, line in enumerate(pixels):
            for col, char in enumerate(line):
                if char == 'X':
                    pygame.draw.rect(heart_surf, color, (col*2, row*2, 2, 2))
        
        screen.blit(heart_surf, (x, y))

    def draw_pause_menu(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        
        title_text = COURIER_FONT_XLARGE.render("DURAKLATILDI", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 150))
        
        for button in self.pause_buttons:
            button.draw(screen)

    def draw_level_complete(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        
        title_text = COURIER_FONT_XLARGE.render("SEVIYE TAMAMLANDI!", True, GREEN)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 150))
        
        stats_text = COURIER_FONT_LARGE.render(f"Skor: {self.player1.score}", True, WHITE)
        coins_text = COURIER_FONT_LARGE.render(f"Coin: {self.player1.coins}", True, GOLD)
        
        screen.blit(stats_text, (SCREEN_WIDTH//2 - stats_text.get_width()//2, 250))
        screen.blit(coins_text, (SCREEN_WIDTH//2 - coins_text.get_width()//2, 300))
        
        for button in self.level_complete_buttons:
            button.draw(screen)

    def draw_game_over(self):
        screen.fill(BLACK)
        
        title_text = COURIER_FONT_XXLARGE.render("OYUN BITTI", True, RED)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 200))
        
        stats_text = COURIER_FONT_LARGE.render(f"Son Skor: {self.player1.score}", True, WHITE)
        screen.blit(stats_text, (SCREEN_WIDTH//2 - stats_text.get_width()//2, 300))
        
        for button in self.game_over_buttons:
            button.draw(screen)

    def draw_game_complete(self):
        screen.fill(BLACK)
        
        title_text = COURIER_FONT_XXLARGE.render("TEBRIKLER!", True, GOLD)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 200))
        
        subtitle_text = COURIER_FONT_XLARGE.render("Oyunu Tamamladiniz!", True, GREEN)
        screen.blit(subtitle_text, (SCREEN_WIDTH//2 - subtitle_text.get_width()//2, 280))
        
        stats_text = COURIER_FONT_LARGE.render(f"Toplam Skor: {self.player1.score}", True, WHITE)
        screen.blit(stats_text, (SCREEN_WIDTH//2 - stats_text.get_width()//2, 350))
        
        for button in self.game_complete_buttons:
            button.draw(screen)

def main():
    game = Game()
    
    while True:
        game.handle_events()
        game.update()
        game.draw()
        
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()


    #pyinstaller --onefile --windowed --icon=mario.ico --add-data "mario_save.json;." --name "super mario" --noconsole mario.py