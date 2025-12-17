import pygame
import math
import sys
import random

pygame.init()

# Ekran ayarları
WIDTH, HEIGHT = 1200, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Angry Birds")
clock = pygame.time.Clock()

# Renkler
SKY_BLUE = (135, 206, 250)
GROUND_GREEN = (34, 139, 34)
WOOD_BROWN = (139, 69, 19)
STONE_GRAY = (105, 105, 105)
GLASS_BLUE = (173, 216, 230)
RED = (220, 20, 60)
YELLOW = (255, 215, 0)
BLUE = (30, 144, 255)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (50, 205, 50)
DARK_BROWN = (101, 67, 33)
ORANGE = (255, 140, 0)
PURPLE = (128, 0, 128)
PINK = (255, 192, 203)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
LIME = (50, 205, 50)
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)
BRONZE = (205, 127, 50)
COIN_GOLD = (255, 223, 0)

# Courier font
try:
    FONT_XL = pygame.font.SysFont('couriernew', 72, bold=True)
    FONT_LARGE = pygame.font.SysFont('couriernew', 48, bold=True)
    FONT_MED = pygame.font.SysFont('couriernew', 36, bold=True)
    FONT_SMALL = pygame.font.SysFont('couriernew', 28, bold=True)
    FONT_TINY = pygame.font.SysFont('couriernew', 22, bold=True)
    FONT_MINI = pygame.font.SysFont('couriernew', 16, bold=True)
except:
    try:
        FONT_XL = pygame.font.SysFont('courier', 72, bold=True)
        FONT_LARGE = pygame.font.SysFont('courier', 48, bold=True)
        FONT_MED = pygame.font.SysFont('courier', 36, bold=True)
        FONT_SMALL = pygame.font.SysFont('courier', 28, bold=True)
        FONT_TINY = pygame.font.SysFont('courier', 22, bold=True)
        FONT_MINI = pygame.font.SysFont('courier', 16, bold=True)
    except:
        FONT_XL = pygame.font.Font(None, 72)
        FONT_LARGE = pygame.font.Font(None, 48)
        FONT_MED = pygame.font.Font(None, 36)
        FONT_SMALL = pygame.font.Font(None, 28)
        FONT_TINY = pygame.font.Font(None, 22)
        FONT_MINI = pygame.font.Font(None, 16)

# Sabitler
GRAVITY = 0.5
DRAG_POWER = 0.25
SLING_X, SLING_Y = 180, 450
MAX_DRAG = 120
GROUND_Y = 550

class Cloud:
    def __init__(self, level_type):
        self.x = random.randint(-100, WIDTH)
        self.y = random.randint(50, 250)
        self.speed = random.uniform(0.2, 0.6)
        self.size = random.randint(40, 80)
        self.level_type = level_type
        # Level türüne göre renk değiştir
        if level_type == "normal":
            self.color = WHITE
        elif level_type == "night":
            self.color = (180, 180, 220)  # Gece rengi
        elif level_type == "sunset":
            self.color = (255, 200, 150)  # Gün batımı rengi
        else:
            self.color = WHITE
    
    def update(self):
        self.x += self.speed
        if self.x > WIDTH + 100:
            self.x = -100
            self.y = random.randint(50, 250)
    
    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)
        pygame.draw.circle(screen, self.color, (int(self.x + 30), int(self.y)), self.size - 10)
        pygame.draw.circle(screen, self.color, (int(self.x - 30), int(self.y)), self.size - 10)
        pygame.draw.circle(screen, self.color, (int(self.x + 15), int(self.y - 15)), self.size - 15)

class Butterfly:
    def __init__(self, level_type):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(100, 400)
        self.vx = random.uniform(-1, 1)
        self.vy = random.uniform(-0.5, 0.5)
        self.wing_angle = 0
        self.level_type = level_type
        # Level türüne göre renk değiştir
        if level_type == "normal":
            self.color = random.choice([(255, 192, 203), (255, 165, 0), (147, 112, 219)])
        elif level_type == "night":
            self.color = random.choice([(150, 100, 200), (200, 150, 255), (180, 120, 220)])
        elif level_type == "sunset":
            self.color = random.choice([(255, 150, 100), (255, 200, 100), (255, 100, 150)])
        else:
            self.color = random.choice([(255, 192, 203), (255, 165, 0), (147, 112, 219)])
    
    def update(self):
        self.x += self.vx
        self.y += self.vy + math.sin(self.x * 0.05) * 0.5
        self.wing_angle += 0.2
        
        if self.x < -20 or self.x > WIDTH + 20:
            self.vx *= -1
        if self.y < 50 or self.y > 450:
            self.vy *= -1
    
    def draw(self, screen):
        wing_offset = abs(math.sin(self.wing_angle)) * 8
        # Sol kanat
        pygame.draw.ellipse(screen, self.color, (self.x - 10 - wing_offset, self.y - 5, 12, 8))
        # Sağ kanat
        pygame.draw.ellipse(screen, self.color, (self.x - 2 + wing_offset, self.y - 5, 12, 8))
        # Gövde
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), 2)

class Bee:
    def __init__(self, level_type):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(100, 400)
        self.vx = random.uniform(-1.5, 1.5)
        self.vy = random.uniform(-0.8, 0.8)
        self.wing_angle = 0
        self.level_type = level_type
    
    def update(self):
        self.x += self.vx
        self.y += self.vy + math.sin(self.x * 0.08) * 0.3
        self.wing_angle += 0.3
        
        if self.x < -20 or self.x > WIDTH + 20:
            self.vx *= -1
        if self.y < 50 or self.y > 450:
            self.vy *= -1
    
    def draw(self, screen):
        # Kanatlar
        wing_offset = abs(math.sin(self.wing_angle)) * 4
        wing_color = (200, 200, 255) if self.level_type == "normal" else (180, 180, 220)
        pygame.draw.ellipse(screen, wing_color, (self.x - 6, self.y - 4 - wing_offset, 6, 4))
        pygame.draw.ellipse(screen, wing_color, (self.x, self.y - 4 - wing_offset, 6, 4))
        # Gövde
        pygame.draw.ellipse(screen, (255, 215, 0), (self.x - 4, self.y - 2, 8, 6))
        pygame.draw.line(screen, BLACK, (self.x - 2, self.y - 2), (self.x - 2, self.y + 4), 1)
        pygame.draw.line(screen, BLACK, (self.x + 2, self.y - 2), (self.x + 2, self.y + 4), 1)

class Flower:
    def __init__(self, level_type):
        self.x = random.randint(50, WIDTH - 50)
        self.y = GROUND_Y
        self.level_type = level_type
        # Level türüne göre renk değiştir
        if level_type == "normal":
            self.color = random.choice([(255, 105, 180), (255, 255, 0), (255, 165, 0), (148, 0, 211)])
        elif level_type == "night":
            self.color = random.choice([(150, 50, 200), (100, 200, 255), (200, 100, 255)])
        elif level_type == "sunset":
            self.color = random.choice([(255, 100, 50), (255, 150, 0), (255, 50, 100)])
        else:
            self.color = random.choice([(255, 105, 180), (255, 255, 0), (255, 165, 0), (148, 0, 211)])
    
    def draw(self, screen):
        # Petaller
        for i in range(5):
            angle = (i * 72) * math.pi / 180
            petal_x = self.x + math.cos(angle) * 8
            petal_y = self.y + math.sin(angle) * 8
            pygame.draw.circle(screen, self.color, (int(petal_x), int(petal_y)), 5)
        # Merkez
        center_color = (255, 255, 0) if self.level_type == "normal" else (255, 255, 150)
        pygame.draw.circle(screen, center_color, (self.x, self.y), 3)
        # Sap
        sap_color = GREEN if self.level_type == "normal" else (50, 150, 50)
        pygame.draw.line(screen, sap_color, (self.x, self.y), (self.x, self.y + 15), 2)

class Button:
    def __init__(self, x, y, width, height, icon_type):
        self.rect = pygame.Rect(x, y, width, height)
        self.icon_type = icon_type
        self.hover = False
    
    def draw(self, screen):
        color = (100, 200, 100) if self.hover else (70, 170, 70)
        pygame.draw.rect(screen, color, self.rect, border_radius=15)
        pygame.draw.rect(screen, BLACK, self.rect, 4, border_radius=15)
        
        cx, cy = self.rect.centerx, self.rect.centery
        
        if self.icon_type == 'play':
            # Play üçgeni
            points = [(cx - 15, cy - 20), (cx - 15, cy + 20), (cx + 20, cy)]
            pygame.draw.polygon(screen, WHITE, points)
            pygame.draw.polygon(screen, BLACK, points, 3)
        
        elif self.icon_type == 'restart':
            # Yenileme oku
            pygame.draw.arc(screen, WHITE, (cx - 20, cy - 20, 40, 40), 0.5, 5.5, 6)
            pygame.draw.polygon(screen, WHITE, [(cx + 18, cy - 15), (cx + 25, cy - 8), (cx + 18, cy)])
        
        elif self.icon_type == 'menu':
            # Home ikonu
            points = [(cx, cy - 15), (cx + 20, cy), (cx + 15, cy), (cx + 15, cy + 15), 
                     (cx - 15, cy + 15), (cx - 15, cy), (cx - 20, cy)]
            pygame.draw.polygon(screen, WHITE, points)
            pygame.draw.polygon(screen, BLACK, points, 3)
        
        elif self.icon_type == 'next':
            # İleri ok
            pygame.draw.polygon(screen, WHITE, [(cx - 10, cy - 15), (cx + 10, cy), (cx - 10, cy + 15)])
            pygame.draw.polygon(screen, WHITE, [(cx, cy - 15), (cx + 20, cy), (cx, cy + 15)])
        
        elif self.icon_type == 'yes':
            # Onay işareti
            pygame.draw.arc(screen, WHITE, (cx - 20, cy - 20, 40, 40), 0, math.pi*2, 3)
            pygame.draw.line(screen, WHITE, (cx - 12, cy), (cx - 4, cy + 8), 4)
            pygame.draw.line(screen, WHITE, (cx - 4, cy + 8), (cx + 16, cy - 12), 4)
        
        elif self.icon_type == 'no':
            # Çarpı işareti
            pygame.draw.arc(screen, WHITE, (cx - 20, cy - 20, 40, 40), 0, math.pi*2, 3)
            pygame.draw.line(screen, WHITE, (cx - 12, cy - 12), (cx + 12, cy + 12), 4)
            pygame.draw.line(screen, WHITE, (cx + 12, cy - 12), (cx - 12, cy + 12), 4)
    
    def check_hover(self, pos):
        self.hover = self.rect.collidepoint(pos)
        return self.hover
    
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

class Bird:
    def __init__(self, x, y, radius, color, bird_type, power):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.bird_type = bird_type
        self.power = power
        self.vx = 0
        self.vy = 0
        self.trail = []
    
    def draw(self, screen):
        # İz
        for i, pos in enumerate(self.trail):
            alpha_size = int(self.radius * (i / max(len(self.trail), 1)))
            if alpha_size > 2:
                pygame.draw.circle(screen, self.color, (int(pos[0]), int(pos[1])), alpha_size)
        
        # Kuş gövdesi
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), self.radius, 3)
        
        # Göz beyazı
        pygame.draw.circle(screen, WHITE, (int(self.x + 6), int(self.y - 4)), 6)
        # Göz bebeği
        pygame.draw.circle(screen, BLACK, (int(self.x + 8), int(self.y - 4)), 3)
        
        # Gaga
        points = [(self.x + self.radius - 3, self.y), 
                 (self.x + self.radius + 8, self.y - 3),
                 (self.x + self.radius + 8, self.y + 3)]
        pygame.draw.polygon(screen, ORANGE, points)
        pygame.draw.polygon(screen, BLACK, points, 2)
        
        # Tüy detayı
        pygame.draw.circle(screen, self.color, (int(self.x - self.radius + 5), int(self.y - self.radius + 5)), 4)
        pygame.draw.circle(screen, self.color, (int(self.x - self.radius + 3), int(self.y)), 5)
    
    def update(self):
        self.vy += GRAVITY
        self.x += self.vx
        self.y += self.vy
        
        if len(self.trail) > 15:
            self.trail.pop(0)
        self.trail.append((self.x, self.y))
        
        if self.y + self.radius > GROUND_Y:
            self.y = GROUND_Y - self.radius
            self.vy *= -0.4
            self.vx *= 0.8
            
            if abs(self.vx) < 0.5 and abs(self.vy) < 0.5:
                return True
        
        if self.x < 0 or self.x > WIDTH or self.y > HEIGHT:
            return True
        
        return False

class Structure:
    def __init__(self, x, y, width, height, struct_type, health, has_coin=False):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.type = struct_type
        self.health = health
        self.max_health = health
        self.has_coin = has_coin
        self.coin_collected = False
        
        if struct_type == 'wood':
            self.color = WOOD_BROWN
        elif struct_type == 'stone':
            self.color = STONE_GRAY
        else:
            self.color = GLASS_BLUE
    
    def draw(self, screen):
        health_percent = self.health / self.max_health
        
        # Ana renk
        color = tuple(int(c * (0.4 + health_percent * 0.6)) for c in self.color)
        pygame.draw.rect(screen, color, (self.x, self.y, self.width, self.height))
        
        # Kenar
        pygame.draw.rect(screen, BLACK, (self.x, self.y, self.width, self.height), 3)
        
        # Coin göstergesi
        if self.has_coin and not self.coin_collected:
            coin_x = self.x + self.width // 2
            coin_y = self.y + self.height // 2
            pygame.draw.circle(screen, COIN_GOLD, (coin_x, coin_y), 10)
            pygame.draw.circle(screen, BLACK, (coin_x, coin_y), 10, 2)
            pygame.draw.circle(screen, (255, 255, 200), (coin_x, coin_y), 6)
        
        # Doku detayı
        if self.type == 'wood':
            for i in range(int(self.height / 15)):
                y_pos = self.y + i * 15 + 7
                pygame.draw.line(screen, (101, 67, 33), (self.x + 3, y_pos), (self.x + self.width - 3, y_pos), 1)
        elif self.type == 'stone':
            for i in range(int(self.height / 20)):
                for j in range(int(self.width / 20)):
                    pygame.draw.rect(screen, (80, 80, 80), (self.x + j * 20 + 2, self.y + i * 20 + 2, 16, 16), 1)
        else:
            pygame.draw.line(screen, (100, 150, 200), (self.x, self.y), (self.x + self.width, self.y + self.height), 2)
            pygame.draw.line(screen, (100, 150, 200), (self.x + self.width, self.y), (self.x, self.y + self.height), 2)
    
    def check_collision(self, bird):
        if (bird.x + bird.radius > self.x and 
            bird.x - bird.radius < self.x + self.width and
            bird.y + bird.radius > self.y and 
            bird.y - bird.radius < self.y + self.height):
            
            damage = math.sqrt(bird.vx**2 + bird.vy**2) * bird.power
            self.health -= damage
            bird.vx *= -0.3
            bird.vy *= -0.3
            
            # Coin kontrolü - SADECE 1 COIN
            coin_earned = False
            if self.has_coin and not self.coin_collected:
                self.coin_collected = True
                coin_earned = True
            
            return self.health <= 0, coin_earned
        return False, False

class Pig:
    def __init__(self, x, y, radius, health):
        self.x = x
        self.y = y
        self.radius = radius
        self.health = health
        self.max_health = health
    
    def draw(self, screen):
        health_percent = self.health / self.max_health
        r = int(100 + (155 * (1 - health_percent)))
        g = int(200 * health_percent)
        color = (r, g, 100)
        
        # Gövde
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), self.radius, 3)
        
        # Kulaklar
        pygame.draw.circle(screen, color, (int(self.x - self.radius + 5), int(self.y - self.radius + 2)), 6)
        pygame.draw.circle(screen, color, (int(self.x + self.radius - 5), int(self.y - self.radius + 2)), 6)
        pygame.draw.circle(screen, BLACK, (int(self.x - self.radius + 5), int(self.y - self.radius + 2)), 6, 2)
        pygame.draw.circle(screen, BLACK, (int(self.x + self.radius - 5), int(self.y - self.radius + 2)), 6, 2)
        
        # Göz beyazı
        pygame.draw.circle(screen, WHITE, (int(self.x - 6), int(self.y - 3)), 6)
        pygame.draw.circle(screen, WHITE, (int(self.x + 6), int(self.y - 3)), 6)
        # Göz bebeği
        pygame.draw.circle(screen, BLACK, (int(self.x - 6), int(self.y - 3)), 3)
        pygame.draw.circle(screen, BLACK, (int(self.x + 6), int(self.y - 3)), 3)
        
        # Burun
        pygame.draw.circle(screen, (255, 192, 203), (int(self.x), int(self.y + 5)), 5)
        pygame.draw.circle(screen, BLACK, (int(self.x - 2), int(self.y + 5)), 2)
        pygame.draw.circle(screen, BLACK, (int(self.x + 2), int(self.y + 5)), 2)
    
    def check_collision(self, bird):
        dx = bird.x - self.x
        dy = bird.y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance < bird.radius + self.radius:
            damage = math.sqrt(bird.vx**2 + bird.vy**2) * bird.power
            self.health -= damage
            bird.vx *= -0.5
            bird.vy *= -0.5
            
            return self.health <= 0
        return False

class Game:
    def __init__(self):
        self.state = 'menu'
        self.current_level = 0
        self.score = 0
        self.coins = 0  # Coins sıfırlanmaz, levelden levele taşınır
        self.streak = 0
        self.continue_attempts = 0
        self.birds = []
        self.structures = []
        self.pigs = []
        self.projectile = None
        self.bird_index = 0
        self.drag_start = None
        self.show_continue_popup = False
        self.continue_options = []
        self.level_type = "normal"  # normal, night, sunset
        
        # Başlangıçta boş dekoratif elemanlar
        self.clouds = []
        self.butterflies = []
        self.bees = []
        self.flowers = []
        
        # Butonlar
        self.restart_btn = Button(WIDTH - 180, 20, 70, 70, 'restart')
        self.menu_btn = Button(WIDTH - 90, 20, 70, 70, 'menu')
        
        self.levels = self.create_levels()
        self.update_decorations()  # İlk dekorasyonları oluştur
    
    def update_decorations(self):
        """Level türüne göre dekorasyonları güncelle"""
        # Level türünü belirle ve sky_color'u Game sınıfına kaydet
        if self.current_level < 10:
            self.level_type = "normal"
            self.sky_color = (135, 206, 250)  # Orijinal SKY_BLUE
        elif self.current_level < 20:
            self.level_type = "sunset"
            self.sky_color = (244, 193, 200)  # Gün batımı rengi
        else:
            self.level_type = "night"
            self.sky_color = (70, 70, 120)  # Gece rengi - DAHA AÇIK
        
        # Dekoratif elemanları yeniden oluştur
        self.clouds = [Cloud(self.level_type) for _ in range(5)]
        self.butterflies = [Butterfly(self.level_type) for _ in range(3)]
        self.bees = [Bee(self.level_type) for _ in range(2)]
        self.flowers = [Flower(self.level_type) for _ in range(8)]
    
    def create_levels(self):
        """Tüm seviyeleri oluştur"""
        levels = []
        
        # Level 1: Çok Basit - Tek Kule
        levels.append({
            'name': "1",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10}
            ],
            'structures': [
                {'x': 700, 'y': 470, 'width': 120, 'height': 20, 'type': 'wood', 'health': 20, 'has_coin': True},
                {'x': 700, 'y': 450, 'width': 120, 'height': 20, 'type': 'wood', 'health': 20},
                {'x': 710, 'y': 430, 'width': 100, 'height': 20, 'type': 'wood', 'health': 15}
            ],
            'pigs': [
                {'x': 760, 'y': 440, 'radius': 18, 'health': 25}
            ]
        })
        
        # Level 2: Dikey Kuleler
        levels.append({
            'name': "2",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10}
            ],
            'structures': [
                {'x': 700, 'y': 420, 'width': 20, 'height': 130, 'type': 'wood', 'health': 25},
                {'x': 850, 'y': 420, 'width': 20, 'height': 130, 'type': 'wood', 'health': 25, 'has_coin': True},
                {'x': 710, 'y': 410, 'width': 140, 'height': 20, 'type': 'wood', 'health': 20},
                {'x': 710, 'y': 490, 'width': 140, 'height': 20, 'type': 'wood', 'health': 20},
                {'x': 775, 'y': 430, 'width': 20, 'height': 60, 'type': 'glass', 'health': 15}
            ],
            'pigs': [
                {'x': 775, 'y': 460, 'radius': 18, 'health': 30}
            ]
        })
        
        # Level 3: T Şekli
        levels.append({
            'name': "3",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15}
            ],
            'structures': [
                {'x': 700, 'y': 470, 'width': 20, 'height': 80, 'type': 'wood', 'health': 30},
                {'x': 850, 'y': 470, 'width': 20, 'height': 80, 'type': 'wood', 'health': 30, 'has_coin': True},
                {'x': 710, 'y': 430, 'width': 150, 'height': 20, 'type': 'wood', 'health': 25},
                {'x': 710, 'y': 450, 'width': 150, 'height': 20, 'type': 'wood', 'health': 25},
                {'x': 775, 'y': 410, 'width': 20, 'height': 40, 'type': 'stone', 'health': 35},
                {'x': 775, 'y': 390, 'width': 40, 'height': 20, 'type': 'glass', 'health': 20}
            ],
            'pigs': [
                {'x': 735, 'y': 440, 'radius': 18, 'health': 35},
                {'x': 815, 'y': 440, 'radius': 18, 'health': 35}
            ]
        })
        
        # Level 4: Piramit Şekli
        levels.append({
            'name': "4",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8}
            ],
            'structures': [
                {'x': 750, 'y': 470, 'width': 20, 'height': 80, 'type': 'stone', 'health': 40},
                {'x': 700, 'y': 430, 'width': 20, 'height': 80, 'type': 'stone', 'health': 40, 'has_coin': True},
                {'x': 800, 'y': 430, 'width': 20, 'height': 80, 'type': 'stone', 'health': 40},
                {'x': 670, 'y': 410, 'width': 160, 'height': 20, 'type': 'wood', 'health': 30},
                {'x': 670, 'y': 370, 'width': 160, 'height': 20, 'type': 'wood', 'health': 30},
                {'x': 720, 'y': 350, 'width': 60, 'height': 20, 'type': 'glass', 'health': 20},
                {'x': 720, 'y': 330, 'width': 20, 'height': 40, 'type': 'glass', 'health': 18}
            ],
            'pigs': [
                {'x': 750, 'y': 440, 'radius': 18, 'health': 40},
                {'x': 675, 'y': 400, 'radius': 18, 'health': 40},
                {'x': 825, 'y': 400, 'radius': 18, 'health': 40},
                {'x': 750, 'y': 360, 'radius': 20, 'health': 45}
            ]
        })
        
        # Level 5: Kale Tasarımı
        levels.append({
            'name': "5",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8}
            ],
            'structures': [
                {'x': 650, 'y': 470, 'width': 20, 'height': 80, 'type': 'stone', 'health': 45},
                {'x': 900, 'y': 470, 'width': 20, 'height': 80, 'type': 'stone', 'health': 45},
                {'x': 670, 'y': 470, 'width': 230, 'height': 20, 'type': 'stone', 'health': 40},
                {'x': 670, 'y': 450, 'width': 230, 'height': 20, 'type': 'wood', 'health': 35},
                {'x': 670, 'y': 410, 'width': 230, 'height': 20, 'type': 'wood', 'health': 35},
                {'x': 770, 'y': 370, 'width': 40, 'height': 40, 'type': 'glass', 'health': 25},
                {'x': 755, 'y': 355, 'width': 10, 'height': 70, 'type': 'stone', 'health': 40},
                {'x': 775, 'y': 355, 'width': 10, 'height': 70, 'type': 'stone', 'health': 40}
            ],
            'pigs': [
                {'x': 700, 'y': 440, 'radius': 18, 'health': 45},
                {'x': 850, 'y': 440, 'radius': 18, 'health': 45},
                {'x': 775, 'y': 350, 'radius': 20, 'health': 50},
                {'x': 775, 'y': 400, 'radius': 22, 'health': 55}
            ]
        })
        
        # Level 6: Köprü Tasarımı
        levels.append({
            'name': "6",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15}
            ],
            'structures': [
                {'x': 600, 'y': 370, 'width': 20, 'height': 180, 'type': 'stone', 'health': 50, 'has_coin': True},
                {'x': 950, 'y': 370, 'width': 20, 'height': 180, 'type': 'stone', 'health': 50},
                {'x': 620, 'y': 370, 'width': 330, 'height': 20, 'type': 'wood', 'health': 35},
                {'x': 620, 'y': 470, 'width': 330, 'height': 20, 'type': 'wood', 'health': 35},
                {'x': 620, 'y': 390, 'width': 330, 'height': 20, 'type': 'wood', 'health': 35},
                {'x': 620, 'y': 450, 'width': 330, 'height': 20, 'type': 'wood', 'health': 35},
                {'x': 775, 'y': 390, 'width': 20, 'height': 60, 'type': 'glass', 'health': 30},
                {'x': 720, 'y': 420, 'width': 110, 'height': 20, 'type': 'glass', 'health': 25},
                {'x': 720, 'y': 440, 'width': 110, 'height': 20, 'type': 'stone', 'health': 40},
                {'x': 735, 'y': 400, 'width': 20, 'height': 40, 'type': 'wood', 'health': 30},
                {'x': 815, 'y': 400, 'width': 20, 'height': 40, 'type': 'wood', 'health': 30}
            ],
            'pigs': [
                {'x': 650, 'y': 440, 'radius': 18, 'health': 50},
                {'x': 900, 'y': 440, 'radius': 18, 'health': 50},
                {'x': 775, 'y': 380, 'radius': 20, 'health': 55},
                {'x': 775, 'y': 420, 'radius': 20, 'health': 55},
                {'x': 775, 'y': 460, 'radius': 22, 'health': 60}
            ]
        })
        
        # Level 7: Zigzag Tasarımı
        levels.append({
            'name': "7",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8}
            ],
            'structures': [
                {'x': 650, 'y': 470, 'width': 20, 'height': 80, 'type': 'stone', 'health': 55},
                {'x': 750, 'y': 430, 'width': 20, 'height': 120, 'type': 'stone', 'health': 60, 'has_coin': True},
                {'x': 850, 'y': 470, 'width': 20, 'height': 80, 'type': 'stone', 'health': 55},
                {'x': 660, 'y': 350, 'width': 210, 'height': 20, 'type': 'glass', 'health': 35},
                {'x': 710, 'y': 330, 'width': 110, 'height': 20, 'type': 'glass', 'health': 30},
                {'x': 660, 'y': 370, 'width': 210, 'height': 20, 'type': 'stone', 'health': 45},
                {'x': 710, 'y': 310, 'width': 20, 'height': 40, 'type': 'wood', 'health': 35},
                {'x': 790, 'y': 310, 'width': 20, 'height': 40, 'type': 'wood', 'health': 35},
                {'x': 750, 'y': 290, 'width': 40, 'height': 20, 'type': 'glass', 'health': 25}
            ],
            'pigs': [
                {'x': 700, 'y': 440, 'radius': 18, 'health': 55},
                {'x': 800, 'y': 400, 'radius': 20, 'health': 60},
                {'x': 775, 'y': 340, 'radius': 22, 'health': 65},
                {'x': 850, 'y': 440, 'radius': 18, 'health': 55},
                {'x': 750, 'y': 300, 'radius': 24, 'health': 70}
            ]
        })
        
        # Level 8: Konsol Tasarımı
        levels.append({
            'name': "8",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8}
            ],
            'structures': [
                {'x': 700, 'y': 320, 'width': 20, 'height': 230, 'type': 'stone', 'health': 65, 'has_coin': True},
                {'x': 720, 'y': 320, 'width': 180, 'height': 20, 'type': 'stone', 'health': 60},
                {'x': 740, 'y': 450, 'width': 140, 'height': 20, 'type': 'wood', 'health': 45},
                {'x': 820, 'y': 380, 'width': 20, 'height': 90, 'type': 'wood', 'health': 50},
                {'x': 760, 'y': 360, 'width': 60, 'height': 20, 'type': 'glass', 'health': 35},
                {'x': 780, 'y': 340, 'width': 20, 'height': 40, 'type': 'glass', 'health': 30},
                {'x': 720, 'y': 340, 'width': 60, 'height': 20, 'type': 'stone', 'health': 55},
                {'x': 720, 'y': 440, 'width': 60, 'height': 20, 'type': 'stone', 'health': 55},
                {'x': 820, 'y': 360, 'width': 60, 'height': 20, 'type': 'wood', 'health': 40},
                {'x': 820, 'y': 460, 'width': 60, 'height': 20, 'type': 'wood', 'health': 40},
                {'x': 770, 'y': 400, 'width': 20, 'height': 50, 'type': 'glass', 'health': 32}
            ],
            'pigs': [
                {'x': 750, 'y': 310, 'radius': 22, 'health': 70},
                {'x': 890, 'y': 440, 'radius': 18, 'health': 60},
                {'x': 830, 'y': 370, 'radius': 20, 'health': 65},
                {'x': 770, 'y': 350, 'radius': 20, 'health': 65},
                {'x': 780, 'y': 460, 'radius': 24, 'health': 75},
                {'x': 770, 'y': 390, 'radius': 22, 'health': 68}
            ]
        })
        
        # Level 9: Labirent Tasarımı
        levels.append({
            'name': "9",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8}
            ],
            'structures': [
                {'x': 600, 'y': 300, 'width': 20, 'height': 250, 'type': 'stone', 'health': 70},
                {'x': 900, 'y': 300, 'width': 20, 'height': 250, 'type': 'stone', 'health': 70, 'has_coin': True},
                {'x': 620, 'y': 300, 'width': 280, 'height': 20, 'type': 'stone', 'health': 65},
                {'x': 620, 'y': 470, 'width': 280, 'height': 20, 'type': 'stone', 'health': 65},
                {'x': 700, 'y': 320, 'width': 20, 'height': 150, 'type': 'wood', 'health': 50},
                {'x': 800, 'y': 320, 'width': 20, 'height': 150, 'type': 'wood', 'health': 50},
                {'x': 650, 'y': 350, 'width': 100, 'height': 20, 'type': 'glass', 'health': 40},
                {'x': 750, 'y': 400, 'width': 100, 'height': 20, 'type': 'glass', 'health': 40},
                {'x': 690, 'y': 420, 'width': 20, 'height': 50, 'type': 'wood', 'health': 45},
                {'x': 810, 'y': 370, 'width': 20, 'height': 50, 'type': 'wood', 'health': 45},
                {'x': 720, 'y': 380, 'width': 60, 'height': 20, 'type': 'glass', 'health': 35},
                {'x': 620, 'y': 320, 'width': 80, 'height': 20, 'type': 'stone', 'health': 55},
                {'x': 820, 'y': 420, 'width': 80, 'height': 20, 'type': 'stone', 'health': 55},
                {'x': 680, 'y': 360, 'width': 40, 'height': 20, 'type': 'wood', 'health': 42},
                {'x': 780, 'y': 440, 'width': 40, 'height': 20, 'type': 'wood', 'health': 42},
                {'x': 730, 'y': 340, 'width': 20, 'height': 40, 'type': 'glass', 'health': 38}
            ],
            'pigs': [
                {'x': 650, 'y': 440, 'radius': 18, 'health': 70},
                {'x': 850, 'y': 440, 'radius': 18, 'health': 70},
                {'x': 710, 'y': 340, 'radius': 20, 'health': 75},
                {'x': 790, 'y': 390, 'radius': 20, 'health': 75},
                {'x': 750, 'y': 310, 'radius': 24, 'health': 80},
                {'x': 750, 'y': 370, 'radius': 22, 'health': 78},
                {'x': 680, 'y': 370, 'radius': 20, 'health': 72},
                {'x': 820, 'y': 430, 'radius': 20, 'health': 72}
            ]
        })
        
        # Level 10: Kale ve Sur Tasarımı
        levels.append({
            'name': "10",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 300, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8}
            ],
            'structures': [
                # Dış surlar
                {'x': 550, 'y': 400, 'width': 20, 'height': 150, 'type': 'stone', 'health': 80, 'has_coin': True},
                {'x': 950, 'y': 400, 'width': 20, 'height': 150, 'type': 'stone', 'health': 80},
                {'x': 570, 'y': 400, 'width': 380, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 570, 'y': 530, 'width': 380, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 570, 'y': 420, 'width': 380, 'height': 20, 'type': 'wood', 'health': 60},
                {'x': 570, 'y': 510, 'width': 380, 'height': 20, 'type': 'wood', 'health': 60},
                
                # İç kale
                {'x': 650, 'y': 300, 'width': 20, 'height': 230, 'type': 'stone', 'health': 85},
                {'x': 850, 'y': 300, 'width': 20, 'height': 230, 'type': 'stone', 'health': 85},
                {'x': 670, 'y': 300, 'width': 180, 'height': 20, 'type': 'stone', 'health': 80},
                {'x': 670, 'y': 450, 'width': 180, 'height': 20, 'type': 'stone', 'health': 80},
                {'x': 670, 'y': 320, 'width': 180, 'height': 20, 'type': 'wood', 'health': 65},
                {'x': 670, 'y': 430, 'width': 180, 'height': 20, 'type': 'wood', 'health': 65},
                
                # Köprü
                {'x': 730, 'y': 450, 'width': 20, 'height': 80, 'type': 'wood', 'health': 60},
                {'x': 770, 'y': 450, 'width': 20, 'height': 80, 'type': 'wood', 'health': 60},
                {'x': 730, 'y': 470, 'width': 60, 'height': 20, 'type': 'wood', 'health': 55},
                {'x': 730, 'y': 490, 'width': 60, 'height': 20, 'type': 'stone', 'health': 70},
                
                # Kuleler
                {'x': 700, 'y': 250, 'width': 20, 'height': 100, 'type': 'stone', 'health': 90},
                {'x': 800, 'y': 250, 'width': 20, 'height': 100, 'type': 'stone', 'health': 90},
                {'x': 690, 'y': 250, 'width': 140, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 690, 'y': 270, 'width': 140, 'height': 20, 'type': 'wood', 'health': 70},
                
                # İç bölmeler
                {'x': 720, 'y': 320, 'width': 20, 'height': 80, 'type': 'wood', 'health': 65},
                {'x': 780, 'y': 320, 'width': 20, 'height': 80, 'type': 'wood', 'health': 65},
                {'x': 740, 'y': 320, 'width': 40, 'height': 20, 'type': 'glass', 'health': 45},
                {'x': 740, 'y': 380, 'width': 40, 'height': 20, 'type': 'glass', 'health': 45},
                {'x': 760, 'y': 340, 'width': 20, 'height': 40, 'type': 'glass', 'health': 40},
                {'x': 720, 'y': 360, 'width': 20, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 780, 'y': 360, 'width': 20, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 750, 'y': 350, 'width': 20, 'height': 20, 'type': 'wood', 'health': 62}
            ],
            'pigs': [
                {'x': 600, 'y': 480, 'radius': 18, 'health': 80},
                {'x': 900, 'y': 480, 'radius': 18, 'health': 80},
                {'x': 750, 'y': 420, 'radius': 20, 'health': 85},
                {'x': 700, 'y': 350, 'radius': 22, 'health': 90},
                {'x': 800, 'y': 350, 'radius': 22, 'health': 90},
                {'x': 750, 'y': 300, 'radius': 24, 'health': 95},
                {'x': 750, 'y': 240, 'radius': 26, 'health': 100},
                {'x': 750, 'y': 370, 'radius': 28, 'health': 120},
                {'x': 650, 'y': 420, 'radius': 20, 'health': 88},
                {'x': 850, 'y': 420, 'radius': 20, 'health': 88}
            ]
        })
        
        # Level 11: ÇAPRAZ KÖPRÜ
        levels.append({
            'name': "11",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10}
            ],
            'structures': [
                {'x': 600, 'y': 400, 'width': 20, 'height': 150, 'type': 'stone', 'health': 75},
                {'x': 1000, 'y': 400, 'width': 20, 'height': 150, 'type': 'stone', 'health': 75},
                {'x': 650, 'y': 350, 'width': 20, 'height': 200, 'type': 'stone', 'health': 80},
                {'x': 950, 'y': 350, 'width': 20, 'height': 200, 'type': 'stone', 'health': 80},
                {'x': 610, 'y': 400, 'width': 340, 'height': 20, 'type': 'wood', 'health': 60},
                {'x': 650, 'y': 350, 'width': 300, 'height': 20, 'type': 'wood', 'health': 60},
                {'x': 620, 'y': 530, 'width': 360, 'height': 20, 'type': 'stone', 'health': 70},
                {'x': 660, 'y': 550, 'width': 280, 'height': 20, 'type': 'stone', 'health': 70},
                {'x': 780, 'y': 300, 'width': 40, 'height': 250, 'type': 'stone', 'health': 90},
                {'x': 760, 'y': 300, 'width': 80, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 760, 'y': 470, 'width': 80, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 700, 'y': 420, 'width': 20, 'height': 80, 'type': 'wood', 'health': 55},
                {'x': 860, 'y': 420, 'width': 20, 'height': 80, 'type': 'wood', 'health': 55},
                {'x': 730, 'y': 380, 'width': 20, 'height': 100, 'type': 'glass', 'health': 45},
                {'x': 830, 'y': 380, 'width': 20, 'height': 100, 'type': 'glass', 'health': 45},
                {'x': 680, 'y': 360, 'width': 100, 'height': 20, 'type': 'wood', 'health': 58},
                {'x': 820, 'y': 360, 'width': 100, 'height': 20, 'type': 'wood', 'health': 58},
                {'x': 690, 'y': 500, 'width': 100, 'height': 20, 'type': 'stone', 'health': 68},
                {'x': 810, 'y': 500, 'width': 100, 'height': 20, 'type': 'stone', 'health': 68},
                {'x': 720, 'y': 320, 'width': 60, 'height': 20, 'type': 'glass', 'health': 48},
                {'x': 720, 'y': 460, 'width': 60, 'height': 20, 'type': 'glass', 'health': 48}
            ],
            'pigs': [
                {'x': 670, 'y': 440, 'radius': 20, 'health': 85},
                {'x': 890, 'y': 440, 'radius': 20, 'health': 85},
                {'x': 780, 'y': 320, 'radius': 22, 'health': 90},
                {'x': 780, 'y': 460, 'radius': 22, 'health': 90},
                {'x': 730, 'y': 380, 'radius': 20, 'health': 88},
                {'x': 830, 'y': 380, 'radius': 20, 'health': 88},
                {'x': 780, 'y': 390, 'radius': 24, 'health': 95},
                {'x': 780, 'y': 550, 'radius': 26, 'health': 100}
            ]
        })
        
        # Level 12: DÖRTGEN KALE
        levels.append({
            'name': "12",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10}
            ],
            'structures': [
                {'x': 500, 'y': 350, 'width': 20, 'height': 200, 'type': 'stone', 'health': 80},
                {'x': 1000, 'y': 350, 'width': 20, 'height': 200, 'type': 'stone', 'health': 80},
                {'x': 520, 'y': 350, 'width': 480, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 520, 'y': 530, 'width': 480, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 600, 'y': 370, 'width': 20, 'height': 160, 'type': 'wood', 'health': 65},
                {'x': 900, 'y': 370, 'width': 20, 'height': 160, 'type': 'wood', 'health': 65},
                {'x': 700, 'y': 370, 'width': 20, 'height': 160, 'type': 'stone', 'health': 78},
                {'x': 800, 'y': 370, 'width': 20, 'height': 160, 'type': 'stone', 'health': 78},
                {'x': 520, 'y': 420, 'width': 480, 'height': 20, 'type': 'wood', 'health': 62},
                {'x': 520, 'y': 470, 'width': 480, 'height': 20, 'type': 'stone', 'health': 72},
                {'x': 620, 'y': 390, 'width': 160, 'height': 20, 'type': 'glass', 'health': 50},
                {'x': 720, 'y': 510, 'width': 160, 'height': 20, 'type': 'glass', 'health': 50},
                {'x': 550, 'y': 300, 'width': 40, 'height': 50, 'type': 'stone', 'health': 85},
                {'x': 1010, 'y': 300, 'width': 40, 'height': 50, 'type': 'stone', 'health': 85},
                {'x': 550, 'y': 530, 'width': 40, 'height': 20, 'type': 'wood', 'health': 70},
                {'x': 1010, 'y': 530, 'width': 40, 'height': 20, 'type': 'wood', 'health': 70},
                {'x': 750, 'y': 400, 'width': 20, 'height': 100, 'type': 'stone', 'health': 88},
                {'x': 730, 'y': 400, 'width': 40, 'height': 20, 'type': 'glass', 'health': 55},
                {'x': 730, 'y': 480, 'width': 40, 'height': 20, 'type': 'glass', 'health': 55},
                {'x': 720, 'y': 420, 'width': 60, 'height': 20, 'type': 'wood', 'health': 68},
                {'x': 720, 'y': 460, 'width': 60, 'height': 20, 'type': 'wood', 'health': 68},
                {'x': 530, 'y': 360, 'width': 70, 'height': 20, 'type': 'stone', 'health': 76},
                {'x': 1000, 'y': 360, 'width': 70, 'height': 20, 'type': 'stone', 'health': 76},
                {'x': 530, 'y': 520, 'width': 70, 'height': 20, 'type': 'wood', 'health': 66},
                {'x': 1000, 'y': 520, 'width': 70, 'height': 20, 'type': 'wood', 'health': 66}
            ],
            'pigs': [
                {'x': 575, 'y': 440, 'radius': 20, 'health': 82},
                {'x': 1025, 'y': 440, 'radius': 20, 'health': 82},
                {'x': 650, 'y': 400, 'radius': 22, 'health': 86},
                {'x': 950, 'y': 400, 'radius': 22, 'health': 86},
                {'x': 750, 'y': 350, 'radius': 24, 'health': 90},
                {'x': 750, 'y': 530, 'radius': 24, 'health': 90},
                {'x': 750, 'y': 440, 'radius': 26, 'health': 95},
                {'x': 850, 'y': 490, 'radius': 22, 'health': 87},
                {'x': 650, 'y': 490, 'radius': 22, 'health': 87},
                {'x': 750, 'y': 300, 'radius': 28, 'health': 100}
            ]
        })
        
        # Level 13: SPİRAL KULE
        levels.append({
            'name': "13",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15}
            ],
            'structures': [
                {'x': 750, 'y': 300, 'width': 40, 'height': 250, 'type': 'stone', 'health': 95},
                {'x': 700, 'y': 320, 'width': 50, 'height': 20, 'type': 'wood', 'health': 65},
                {'x': 800, 'y': 350, 'width': 50, 'height': 20, 'type': 'wood', 'health': 65},
                {'x': 690, 'y': 380, 'width': 60, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 810, 'y': 410, 'width': 60, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 680, 'y': 440, 'width': 70, 'height': 20, 'type': 'wood', 'health': 68},
                {'x': 820, 'y': 470, 'width': 70, 'height': 20, 'type': 'wood', 'health': 68},
                {'x': 670, 'y': 500, 'width': 80, 'height': 20, 'type': 'stone', 'health': 78},
                {'x': 830, 'y': 530, 'width': 80, 'height': 20, 'type': 'stone', 'health': 78},
                {'x': 700, 'y': 320, 'width': 20, 'height': 80, 'type': 'glass', 'health': 55},
                {'x': 830, 'y': 350, 'width': 20, 'height': 80, 'type': 'glass', 'health': 55},
                {'x': 690, 'y': 380, 'width': 20, 'height': 80, 'type': 'wood', 'health': 70},
                {'x': 850, 'y': 410, 'width': 20, 'height': 80, 'type': 'wood', 'health': 70},
                {'x': 680, 'y': 440, 'width': 20, 'height': 80, 'type': 'glass', 'health': 58},
                {'x': 870, 'y': 470, 'width': 20, 'height': 80, 'type': 'glass', 'health': 58},
                {'x': 670, 'y': 500, 'width': 20, 'height': 50, 'type': 'stone', 'health': 80},
                {'x': 890, 'y': 530, 'width': 20, 'height': 20, 'type': 'stone', 'health': 80},
                {'x': 720, 'y': 340, 'width': 30, 'height': 20, 'type': 'wood', 'health': 62},
                {'x': 780, 'y': 370, 'width': 30, 'height': 20, 'type': 'wood', 'health': 62},
                {'x': 740, 'y': 400, 'width': 30, 'height': 20, 'type': 'glass', 'health': 52},
                {'x': 760, 'y': 430, 'width': 30, 'height': 20, 'type': 'glass', 'health': 52},
                {'x': 730, 'y': 460, 'width': 40, 'height': 20, 'type': 'stone', 'health': 72},
                {'x': 770, 'y': 490, 'width': 40, 'height': 20, 'type': 'stone', 'health': 72},
                {'x': 720, 'y': 520, 'width': 60, 'height': 20, 'type': 'wood', 'health': 66},
                {'x': 780, 'y': 550, 'width': 60, 'height': 20, 'type': 'wood', 'health': 66},
                {'x': 650, 'y': 550, 'width': 200, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 660, 'y': 530, 'width': 180, 'height': 20, 'type': 'wood', 'health': 70}
            ],
            'pigs': [
                {'x': 730, 'y': 330, 'radius': 20, 'health': 84},
                {'x': 850, 'y': 360, 'radius': 20, 'health': 84},
                {'x': 710, 'y': 390, 'radius': 22, 'health': 88},
                {'x': 870, 'y': 420, 'radius': 22, 'health': 88},
                {'x': 700, 'y': 450, 'radius': 24, 'health': 92},
                {'x': 880, 'y': 480, 'radius': 24, 'health': 92},
                {'x': 690, 'y': 510, 'radius': 26, 'health': 96},
                {'x': 890, 'y': 540, 'radius': 26, 'health': 96},
                {'x': 750, 'y': 425, 'radius': 28, 'health': 100},
                {'x': 750, 'y': 325, 'radius': 30, 'health': 110}
            ]
        })
        
        # Level 14: ÇİFT KALE
        levels.append({
            'name': "14",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 300, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10}
            ],
            'structures': [
                {'x': 550, 'y': 350, 'width': 40, 'height': 200, 'type': 'stone', 'health': 90, 'has_coin': True},
                {'x': 530, 'y': 350, 'width': 80, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 530, 'y': 530, 'width': 80, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 550, 'y': 370, 'width': 60, 'height': 20, 'type': 'wood', 'health': 70},
                {'x': 550, 'y': 510, 'width': 60, 'height': 20, 'type': 'wood', 'health': 70},
                {'x': 570, 'y': 390, 'width': 20, 'height': 140, 'type': 'glass', 'health': 60},
                {'x': 590, 'y': 410, 'width': 20, 'height': 100, 'type': 'wood', 'health': 75},
                {'x': 950, 'y': 350, 'width': 40, 'height': 200, 'type': 'stone', 'health': 90},
                {'x': 930, 'y': 350, 'width': 80, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 930, 'y': 530, 'width': 80, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 950, 'y': 370, 'width': 60, 'height': 20, 'type': 'wood', 'health': 70},
                {'x': 950, 'y': 510, 'width': 60, 'height': 20, 'type': 'wood', 'health': 70},
                {'x': 970, 'y': 390, 'width': 20, 'height': 140, 'type': 'glass', 'health': 60},
                {'x': 990, 'y': 410, 'width': 20, 'height': 100, 'type': 'wood', 'health': 75},
                {'x': 630, 'y': 440, 'width': 340, 'height': 20, 'type': 'stone', 'health': 80},
                {'x': 640, 'y': 420, 'width': 320, 'height': 20, 'type': 'wood', 'health': 68},
                {'x': 650, 'y': 460, 'width': 300, 'height': 20, 'type': 'stone', 'health': 78},
                {'x': 660, 'y': 400, 'width': 280, 'height': 20, 'type': 'glass', 'health': 58},
                {'x': 700, 'y': 360, 'width': 20, 'height': 80, 'type': 'wood', 'health': 72},
                {'x': 880, 'y': 360, 'width': 20, 'height': 80, 'type': 'wood', 'health': 72},
                {'x': 750, 'y': 480, 'width': 20, 'height': 70, 'type': 'stone', 'health': 82},
                {'x': 830, 'y': 480, 'width': 20, 'height': 70, 'type': 'stone', 'health': 82},
                {'x': 670, 'y': 380, 'width': 60, 'height': 20, 'type': 'wood', 'health': 65},
                {'x': 870, 'y': 380, 'width': 60, 'height': 20, 'type': 'wood', 'health': 65},
                {'x': 720, 'y': 500, 'width': 60, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 820, 'y': 500, 'width': 60, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 770, 'y': 430, 'width': 20, 'height': 40, 'type': 'glass', 'health': 62},
                {'x': 760, 'y': 430, 'width': 40, 'height': 20, 'type': 'wood', 'health': 70}
            ],
            'pigs': [
                {'x': 580, 'y': 440, 'radius': 22, 'health': 88},
                {'x': 980, 'y': 440, 'radius': 22, 'health': 88},
                {'x': 750, 'y': 440, 'radius': 24, 'health': 92},
                {'x': 850, 'y': 440, 'radius': 24, 'health': 92},
                {'x': 700, 'y': 400, 'radius': 20, 'health': 85},
                {'x': 900, 'y': 400, 'radius': 20, 'health': 85},
                {'x': 750, 'y': 500, 'radius': 26, 'health': 96},
                {'x': 850, 'y': 500, 'radius': 26, 'health': 96},
                {'x': 580, 'y': 500, 'radius': 24, 'health': 93},
                {'x': 980, 'y': 500, 'radius': 24, 'health': 93},
                {'x': 770, 'y': 380, 'radius': 28, 'health': 100}
            ]
        })
        
        # Level 15: MEGA KALE
        levels.append({
            'name': "15",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 300, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 350, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10}
            ],
            'structures': [
                {'x': 750, 'y': 250, 'width': 60, 'height': 300, 'type': 'stone', 'health': 120, 'has_coin': True},
                {'x': 650, 'y': 300, 'width': 40, 'height': 250, 'type': 'stone', 'health': 100},
                {'x': 910, 'y': 300, 'width': 40, 'height': 250, 'type': 'stone', 'health': 100},
                {'x': 690, 'y': 350, 'width': 60, 'height': 20, 'type': 'wood', 'health': 75},
                {'x': 870, 'y': 350, 'width': 40, 'height': 20, 'type': 'wood', 'health': 75},
                {'x': 680, 'y': 450, 'width': 70, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 880, 'y': 450, 'width': 30, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 670, 'y': 550, 'width': 80, 'height': 20, 'type': 'wood', 'health': 78},
                {'x': 890, 'y': 550, 'width': 20, 'height': 20, 'type': 'wood', 'health': 78},
                {'x': 600, 'y': 320, 'width': 50, 'height': 20, 'type': 'glass', 'health': 65},
                {'x': 1000, 'y': 320, 'width': 50, 'height': 20, 'type': 'glass', 'health': 65},
                {'x': 590, 'y': 420, 'width': 60, 'height': 20, 'type': 'wood', 'health': 72},
                {'x': 1010, 'y': 420, 'width': 40, 'height': 20, 'type': 'wood', 'health': 72},
                {'x': 580, 'y': 520, 'width': 70, 'height': 20, 'type': 'stone', 'health': 82},
                {'x': 1020, 'y': 520, 'width': 30, 'height': 20, 'type': 'stone', 'health': 82},
                {'x': 620, 'y': 340, 'width': 30, 'height': 20, 'type': 'wood', 'health': 70},
                {'x': 980, 'y': 340, 'width': 20, 'height': 20, 'type': 'wood', 'health': 70},
                {'x': 610, 'y': 440, 'width': 40, 'height': 20, 'type': 'stone', 'health': 80},
                {'x': 990, 'y': 440, 'width': 20, 'height': 20, 'type': 'stone', 'health': 80},
                {'x': 600, 'y': 540, 'width': 50, 'height': 20, 'type': 'wood', 'health': 74},
                {'x': 1000, 'y': 540, 'width': 20, 'height': 20, 'type': 'wood', 'health': 74},
                {'x': 760, 'y': 280, 'width': 40, 'height': 20, 'type': 'glass', 'health': 68},
                {'x': 760, 'y': 330, 'width': 40, 'height': 20, 'type': 'wood', 'health': 76},
                {'x': 760, 'y': 380, 'width': 40, 'height': 20, 'type': 'glass', 'health': 70},
                {'x': 760, 'y': 430, 'width': 40, 'height': 20, 'type': 'wood', 'health': 78},
                {'x': 760, 'y': 480, 'width': 40, 'height': 20, 'type': 'glass', 'health': 72},
                {'x': 760, 'y': 530, 'width': 40, 'height': 20, 'type': 'wood', 'health': 80},
                {'x': 550, 'y': 550, 'width': 400, 'height': 20, 'type': 'stone', 'health': 90},
                {'x': 560, 'y': 530, 'width': 380, 'height': 20, 'type': 'wood', 'health': 85}
            ],
            'pigs': [
                {'x': 750, 'y': 280, 'radius': 24, 'health': 100},
                {'x': 750, 'y': 380, 'radius': 26, 'health': 105},
                {'x': 750, 'y': 480, 'radius': 28, 'health': 110},
                {'x': 670, 'y': 360, 'radius': 22, 'health': 95},
                {'x': 830, 'y': 360, 'radius': 22, 'health': 95},
                {'x': 690, 'y': 460, 'radius': 24, 'health': 100},
                {'x': 810, 'y': 460, 'radius': 24, 'health': 100},
                {'x': 710, 'y': 560, 'radius': 26, 'health': 105},
                {'x': 790, 'y': 560, 'radius': 26, 'health': 105},
                {'x': 610, 'y': 330, 'radius': 20, 'health': 90},
                {'x': 890, 'y': 330, 'radius': 20, 'health': 90},
                {'x': 620, 'y': 430, 'radius': 22, 'health': 96},
                {'x': 880, 'y': 430, 'radius': 22, 'health': 96},
                {'x': 630, 'y': 530, 'radius': 24, 'health': 102},
                {'x': 870, 'y': 530, 'radius': 24, 'health': 102},
                {'x': 750, 'y': 200, 'radius': 30, 'health': 150}
            ]
        })
        
        # Level 16: ÜÇGEN KULELER
        levels.append({
            'name': "16",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20}
            ],
            'structures': [
                {'x': 600, 'y': 400, 'width': 20, 'height': 150, 'type': 'stone', 'health': 85, 'has_coin': True},
                {'x': 700, 'y': 350, 'width': 20, 'height': 200, 'type': 'stone', 'health': 90},
                {'x': 800, 'y': 400, 'width': 20, 'height': 150, 'type': 'stone', 'health': 85},
                {'x': 900, 'y': 350, 'width': 20, 'height': 200, 'type': 'stone', 'health': 90, 'has_coin': True},
                {'x': 1000, 'y': 400, 'width': 20, 'height': 150, 'type': 'stone', 'health': 85},
                {'x': 650, 'y': 400, 'width': 50, 'height': 20, 'type': 'wood', 'health': 65},
                {'x': 750, 'y': 350, 'width': 50, 'height': 20, 'type': 'wood', 'health': 65},
                {'x': 850, 'y': 400, 'width': 50, 'height': 20, 'type': 'wood', 'health': 65},
                {'x': 950, 'y': 350, 'width': 50, 'height': 20, 'type': 'wood', 'health': 65},
                {'x': 620, 'y': 450, 'width': 360, 'height': 20, 'type': 'stone', 'health': 75},
                {'x': 720, 'y': 500, 'width': 160, 'height': 20, 'type': 'stone', 'health': 70},
                {'x': 820, 'y': 450, 'width': 160, 'height': 20, 'type': 'stone', 'health': 70},
                {'x': 670, 'y': 420, 'width': 60, 'height': 20, 'type': 'glass', 'health': 55},
                {'x': 870, 'y': 370, 'width': 60, 'height': 20, 'type': 'glass', 'health': 55},
                {'x': 770, 'y': 400, 'width': 60, 'height': 20, 'type': 'wood', 'health': 68},
                {'x': 680, 'y': 470, 'width': 40, 'height': 20, 'type': 'glass', 'health': 58},
                {'x': 880, 'y': 420, 'width': 40, 'height': 20, 'type': 'glass', 'health': 58}
            ],
            'pigs': [
                {'x': 650, 'y': 440, 'radius': 20, 'health': 85},
                {'x': 750, 'y': 390, 'radius': 22, 'health': 90},
                {'x': 850, 'y': 440, 'radius': 20, 'health': 85},
                {'x': 950, 'y': 390, 'radius': 22, 'health': 90},
                {'x': 700, 'y': 480, 'radius': 24, 'health': 95},
                {'x': 800, 'y': 430, 'radius': 24, 'health': 95},
                {'x': 750, 'y': 450, 'radius': 26, 'health': 100}
            ]
        })
        
        # Level 17: ÇAPRAZ AĞ
        levels.append({
            'name': "17",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 300, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15}
            ],
            'structures': [
                {'x': 550, 'y': 350, 'width': 20, 'height': 200, 'type': 'stone', 'health': 90, 'has_coin': True},
                {'x': 1050, 'y': 350, 'width': 20, 'height': 200, 'type': 'stone', 'health': 90},
                {'x': 650, 'y': 300, 'width': 20, 'height': 250, 'type': 'wood', 'health': 75},
                {'x': 950, 'y': 300, 'width': 20, 'height': 250, 'type': 'wood', 'health': 75, 'has_coin': True},
                {'x': 750, 'y': 250, 'width': 20, 'height': 300, 'type': 'stone', 'health': 95},
                {'x': 850, 'y': 250, 'width': 20, 'height': 300, 'type': 'stone', 'health': 95},
                {'x': 570, 'y': 350, 'width': 80, 'height': 20, 'type': 'wood', 'health': 70},
                {'x': 1050, 'y': 350, 'width': -80, 'height': 20, 'type': 'wood', 'health': 70},
                {'x': 670, 'y': 300, 'width': 80, 'height': 20, 'type': 'stone', 'health': 80},
                {'x': 950, 'y': 300, 'width': -80, 'height': 20, 'type': 'stone', 'health': 80},
                {'x': 770, 'y': 250, 'width': 80, 'height': 20, 'type': 'glass', 'health': 60},
                {'x': 850, 'y': 250, 'width': -80, 'height': 20, 'type': 'glass', 'health': 60},
                {'x': 590, 'y': 450, 'width': 120, 'height': 20, 'type': 'stone', 'health': 78},
                {'x': 1010, 'y': 450, 'width': -120, 'height': 20, 'type': 'stone', 'health': 78},
                {'x': 690, 'y': 400, 'width': 120, 'height': 20, 'type': 'wood', 'health': 72},
                {'x': 930, 'y': 400, 'width': -120, 'height': 20, 'type': 'wood', 'health': 72},
                {'x': 790, 'y': 350, 'width': 120, 'height': 20, 'type': 'glass', 'health': 62},
                {'x': 850, 'y': 350, 'width': -60, 'height': 20, 'type': 'glass', 'health': 62}
            ],
            'pigs': [
                {'x': 600, 'y': 440, 'radius': 22, 'health': 88},
                {'x': 1000, 'y': 440, 'radius': 22, 'health': 88},
                {'x': 700, 'y': 390, 'radius': 24, 'health': 92},
                {'x': 900, 'y': 390, 'radius': 24, 'health': 92},
                {'x': 800, 'y': 340, 'radius': 26, 'health': 96},
                {'x': 750, 'y': 290, 'radius': 28, 'health': 100},
                {'x': 850, 'y': 290, 'radius': 28, 'health': 100},
                {'x': 800, 'y': 480, 'radius': 30, 'health': 110}
            ]
        })
        
        # Level 18: YILDIZ FORMASYONU
        levels.append({
            'name': "18",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 300, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 350, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8}
            ],
            'structures': [
                {'x': 750, 'y': 400, 'width': 40, 'height': 150, 'type': 'stone', 'health': 100, 'has_coin': True},
                {'x': 680, 'y': 330, 'width': 20, 'height': 140, 'type': 'wood', 'health': 80},
                {'x': 820, 'y': 330, 'width': 20, 'height': 140, 'type': 'wood', 'health': 80},
                {'x': 610, 'y': 380, 'width': 20, 'height': 120, 'type': 'stone', 'health': 85},
                {'x': 890, 'y': 380, 'width': 20, 'height': 120, 'type': 'stone', 'health': 85},
                {'x': 550, 'y': 430, 'width': 20, 'height': 100, 'type': 'wood', 'health': 75},
                {'x': 950, 'y': 430, 'width': 20, 'height': 100, 'type': 'wood', 'health': 75},
                {'x': 690, 'y': 330, 'width': 60, 'height': 20, 'type': 'glass', 'health': 65},
                {'x': 820, 'y': 330, 'width': -60, 'height': 20, 'type': 'glass', 'health': 65},
                {'x': 630, 'y': 380, 'width': 50, 'height': 20, 'type': 'stone', 'health': 78},
                {'x': 890, 'y': 380, 'width': -50, 'height': 20, 'type': 'stone', 'health': 78},
                {'x': 570, 'y': 430, 'width': 40, 'height': 20, 'type': 'wood', 'health': 72},
                {'x': 950, 'y': 430, 'width': -40, 'height': 20, 'type': 'wood', 'health': 72},
                {'x': 750, 'y': 480, 'width': 100, 'height': 20, 'type': 'stone', 'health': 85},
                {'x': 710, 'y': 450, 'width': 80, 'height': 20, 'type': 'wood', 'health': 75},
                {'x': 750, 'y': 420, 'width': 60, 'height': 20, 'type': 'glass', 'health': 68}
            ],
            'pigs': [
                {'x': 750, 'y': 450, 'radius': 24, 'health': 95},
                {'x': 680, 'y': 380, 'radius': 22, 'health': 90},
                {'x': 820, 'y': 380, 'radius': 22, 'health': 90},
                {'x': 610, 'y': 430, 'radius': 20, 'health': 85},
                {'x': 890, 'y': 430, 'radius': 20, 'health': 85},
                {'x': 550, 'y': 480, 'radius': 22, 'health': 88},
                {'x': 950, 'y': 480, 'radius': 22, 'health': 88},
                {'x': 750, 'y': 380, 'radius': 26, 'health': 100},
                {'x': 750, 'y': 520, 'radius': 28, 'health': 105}
            ]
        })
        
        # Level 19: KALE SURLARI
        levels.append({
            'name': "19",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 300, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 350, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 400, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10}
            ],
            'structures': [
                {'x': 500, 'y': 300, 'width': 20, 'height': 250, 'type': 'stone', 'health': 95, 'has_coin': True},
                {'x': 1100, 'y': 300, 'width': 20, 'height': 250, 'type': 'stone', 'health': 95},
                {'x': 520, 'y': 300, 'width': 580, 'height': 20, 'type': 'stone', 'health': 90},
                {'x': 520, 'y': 530, 'width': 580, 'height': 20, 'type': 'stone', 'health': 90},
                {'x': 600, 'y': 320, 'width': 20, 'height': 210, 'type': 'wood', 'health': 80},
                {'x': 1000, 'y': 320, 'width': 20, 'height': 210, 'type': 'wood', 'health': 80, 'has_coin': True},
                {'x': 700, 'y': 340, 'width': 20, 'height': 190, 'type': 'stone', 'health': 85},
                {'x': 900, 'y': 340, 'width': 20, 'height': 190, 'type': 'stone', 'health': 85},
                {'x': 800, 'y': 360, 'width': 20, 'height': 170, 'type': 'wood', 'health': 82},
                {'x': 620, 'y': 320, 'width': 80, 'height': 20, 'type': 'glass', 'health': 70},
                {'x': 1000, 'y': 320, 'width': -80, 'height': 20, 'type': 'glass', 'health': 70},
                {'x': 720, 'y': 340, 'width': 80, 'height': 20, 'type': 'stone', 'health': 78},
                {'x': 900, 'y': 340, 'width': -80, 'height': 20, 'type': 'stone', 'health': 78},
                {'x': 820, 'y': 360, 'width': 60, 'height': 20, 'type': 'wood', 'health': 75},
                {'x': 800, 'y': 360, 'width': -60, 'height': 20, 'type': 'wood', 'health': 75},
                {'x': 750, 'y': 400, 'width': 100, 'height': 20, 'type': 'glass', 'health': 72}
            ],
            'pigs': [
                {'x': 550, 'y': 440, 'radius': 22, 'health': 90},
                {'x': 1050, 'y': 440, 'radius': 22, 'health': 90},
                {'x': 650, 'y': 400, 'radius': 24, 'health': 94},
                {'x': 950, 'y': 400, 'radius': 24, 'health': 94},
                {'x': 750, 'y': 380, 'radius': 26, 'health': 98},
                {'x': 850, 'y': 380, 'radius': 26, 'health': 98},
                {'x': 700, 'y': 480, 'radius': 24, 'health': 96},
                {'x': 800, 'y': 480, 'radius': 24, 'health': 96},
                {'x': 750, 'y': 440, 'radius': 28, 'health': 100},
                {'x': 750, 'y': 520, 'radius': 30, 'health': 110}
            ]
        })
        
        # Level 20: SON SAVAŞ
        levels.append({
            'name': "20",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 300, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 350, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 400, 'y': SLING_Y + 60, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 450, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20}
            ],
            'structures': [
                {'x': 400, 'y': 250, 'width': 20, 'height': 300, 'type': 'stone', 'health': 120, 'has_coin': True},
                {'x': 1200, 'y': 250, 'width': 20, 'height': 300, 'type': 'stone', 'health': 120},
                {'x': 420, 'y': 250, 'width': 780, 'height': 20, 'type': 'stone', 'health': 110},
                {'x': 420, 'y': 530, 'width': 780, 'height': 20, 'type': 'stone', 'health': 110},
                {'x': 500, 'y': 270, 'width': 20, 'height': 260, 'type': 'wood', 'health': 100},
                {'x': 1100, 'y': 270, 'width': 20, 'height': 260, 'type': 'wood', 'health': 100, 'has_coin': True},
                {'x': 600, 'y': 290, 'width': 20, 'height': 240, 'type': 'stone', 'health': 105},
                {'x': 1000, 'y': 290, 'width': 20, 'height': 240, 'type': 'stone', 'health': 105},
                {'x': 700, 'y': 310, 'width': 20, 'height': 220, 'type': 'wood', 'health': 102},
                {'x': 900, 'y': 310, 'width': 20, 'height': 220, 'type': 'wood', 'health': 102},
                {'x': 800, 'y': 330, 'width': 20, 'height': 200, 'type': 'stone', 'health': 108},
                {'x': 520, 'y': 270, 'width': 80, 'height': 20, 'type': 'glass', 'health': 85},
                {'x': 1100, 'y': 270, 'width': -80, 'height': 20, 'type': 'glass', 'health': 85},
                {'x': 620, 'y': 290, 'width': 80, 'height': 20, 'type': 'stone', 'health': 95},
                {'x': 1000, 'y': 290, 'width': -80, 'height': 20, 'type': 'stone', 'health': 95},
                {'x': 720, 'y': 310, 'width': 80, 'height': 20, 'type': 'wood', 'health': 92},
                {'x': 900, 'y': 310, 'width': -80, 'height': 20, 'type': 'wood', 'health': 92},
                {'x': 820, 'y': 330, 'width': 60, 'height': 20, 'type': 'glass', 'health': 88},
                {'x': 800, 'y': 330, 'width': -60, 'height': 20, 'type': 'glass', 'health': 88},
                {'x': 750, 'y': 400, 'width': 100, 'height': 20, 'type': 'stone', 'health': 98}
            ],
            'pigs': [
                {'x': 450, 'y': 400, 'radius': 24, 'health': 100},
                {'x': 1150, 'y': 400, 'radius': 24, 'health': 100},
                {'x': 550, 'y': 350, 'radius': 26, 'health': 105},
                {'x': 1050, 'y': 350, 'radius': 26, 'health': 105},
                {'x': 650, 'y': 400, 'radius': 28, 'health': 110},
                {'x': 950, 'y': 400, 'radius': 28, 'health': 110},
                {'x': 750, 'y': 350, 'radius': 30, 'health': 115},
                {'x': 850, 'y': 350, 'radius': 30, 'health': 115},
                {'x': 700, 'y': 450, 'radius': 26, 'health': 108},
                {'x': 800, 'y': 450, 'radius': 26, 'health': 108},
                {'x': 750, 'y': 500, 'radius': 32, 'health': 120},
                {'x': 750, 'y': 300, 'radius': 35, 'health': 150}
            ]
        })
        
        # Level 21: DAİRESEL KALE - YENİ TASARIM
        levels.append({
            'name': "21",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20}
            ],
            'structures': [
                # Merkez kule
                {'x': 750, 'y': 300, 'width': 100, 'height': 200, 'type': 'stone', 'health': 200, 'has_coin': True},
                
                # Sol kolon
                {'x': 550, 'y': 350, 'width': 20, 'height': 150, 'type': 'stone', 'health': 120},
                {'x': 570, 'y': 350, 'width': 80, 'height': 20, 'type': 'wood', 'health': 80},
                {'x': 570, 'y': 480, 'width': 80, 'height': 20, 'type': 'stone', 'health': 100},
                {'x': 590, 'y': 370, 'width': 40, 'height': 20, 'type': 'glass', 'health': 60},
                
                # Sağ kolon
                {'x': 950, 'y': 350, 'width': 20, 'height': 150, 'type': 'stone', 'health': 120},
                {'x': 770, 'y': 350, 'width': 80, 'height': 20, 'type': 'wood', 'health': 80},
                {'x': 770, 'y': 480, 'width': 80, 'height': 20, 'type': 'stone', 'health': 100},
                {'x': 790, 'y': 370, 'width': 40, 'height': 20, 'type': 'glass', 'health': 60},
                
                # Üst platform
                {'x': 650, 'y': 280, 'width': 200, 'height': 20, 'type': 'stone', 'health': 150},
                {'x': 670, 'y': 260, 'width': 160, 'height': 20, 'type': 'wood', 'health': 90},
                
                # Alt platform
                {'x': 650, 'y': 480, 'width': 200, 'height': 20, 'type': 'stone', 'health': 140},
                {'x': 670, 'y': 500, 'width': 160, 'height': 20, 'type': 'wood', 'health': 85},
                
                # İç bölmeler
                {'x': 750, 'y': 350, 'width': 20, 'height': 100, 'type': 'wood', 'health': 70},
                {'x': 730, 'y': 380, 'width': 40, 'height': 20, 'type': 'glass', 'health': 50},
                {'x': 750, 'y': 410, 'width': 40, 'height': 20, 'type': 'stone', 'health': 90},
            ],
            'pigs': [
                {'x': 750, 'y': 320, 'radius': 25, 'health': 150},
                {'x': 600, 'y': 380, 'radius': 20, 'health': 100},
                {'x': 900, 'y': 380, 'radius': 20, 'health': 100},
                {'x': 680, 'y': 270, 'radius': 22, 'health': 120},
                {'x': 820, 'y': 270, 'radius': 22, 'health': 120},
                {'x': 750, 'y': 490, 'radius': 24, 'health': 130}
            ]
        })
        
        # Level 22: PİRAMİT KALE - YENİ TASARIM
        levels.append({
            'name': "22",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15}
            ],
            'structures': [
                # Alt taban
                {'x': 600, 'y': 470, 'width': 200, 'height': 20, 'type': 'stone', 'health': 180, 'has_coin': True},
                {'x': 620, 'y': 450, 'width': 160, 'height': 20, 'type': 'wood', 'health': 100},
                
                # Orta taban
                {'x': 650, 'y': 400, 'width': 100, 'height': 20, 'type': 'stone', 'health': 160},
                {'x': 670, 'y': 380, 'width': 60, 'height': 20, 'type': 'wood', 'health': 90},
                
                # Üst taban
                {'x': 700, 'y': 330, 'width': 100, 'height': 20, 'type': 'stone', 'health': 140},
                {'x': 720, 'y': 310, 'width': 60, 'height': 20, 'type': 'wood', 'health': 80},
                
                # Sol destek kuleler
                {'x': 600, 'y': 370, 'width': 20, 'height': 100, 'type': 'stone', 'health': 120},
                {'x': 780, 'y': 370, 'width': 20, 'height': 100, 'type': 'stone', 'health': 120},
                
                # Sağ destek kuleler
                {'x': 640, 'y': 300, 'width': 20, 'height': 100, 'type': 'wood', 'health': 110},
                {'x': 760, 'y': 300, 'width': 20, 'height': 100, 'type': 'wood', 'health': 110},
                
                # Köprüler
                {'x': 620, 'y': 370, 'width': 80, 'height': 20, 'type': 'glass', 'health': 70},
                {'x': 720, 'y': 370, 'width': 60, 'height': 20, 'type': 'glass', 'health': 70},
                
                # İç bölmeler
                {'x': 700, 'y': 400, 'width': 20, 'height': 50, 'type': 'stone', 'health': 90},
                {'x': 680, 'y': 410, 'width': 40, 'height': 20, 'type': 'wood', 'health': 75},
                
                # Tepe noktası
                {'x': 750, 'y': 280, 'width': 20, 'height': 50, 'type': 'stone', 'health': 100},
            ],
            'pigs': [
                {'x': 700, 'y': 440, 'radius': 24, 'health': 140},
                {'x': 650, 'y': 390, 'radius': 22, 'health': 120},
                {'x': 750, 'y': 390, 'radius': 22, 'health': 120},
                {'x': 700, 'y': 340, 'radius': 20, 'health': 110},
                {'x': 620, 'y': 420, 'radius': 18, 'health': 100},
                {'x': 780, 'y': 420, 'radius': 18, 'health': 100},
                {'x': 750, 'y': 300, 'radius': 26, 'health': 150}
            ]
        })
        
        # Level 23: LABİRENT KALE - YENİ TASARIM
        levels.append({
            'name': "23",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 300, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8}
            ],
            'structures': [
                # Dış çerçeve
                {'x': 550, 'y': 320, 'width': 20, 'height': 200, 'type': 'stone', 'health': 200, 'has_coin': True},
                {'x': 1050, 'y': 320, 'width': 20, 'height': 200, 'type': 'stone', 'health': 200},
                {'x': 570, 'y': 320, 'width': 480, 'height': 20, 'type': 'stone', 'health': 180},
                {'x': 570, 'y': 500, 'width': 480, 'height': 20, 'type': 'stone', 'health': 180},
                
                # İç duvarlar - yatay
                {'x': 600, 'y': 350, 'width': 150, 'height': 20, 'type': 'wood', 'health': 100},
                {'x': 800, 'y': 350, 'width': 150, 'height': 20, 'type': 'wood', 'health': 100},
                {'x': 650, 'y': 410, 'width': 100, 'height': 20, 'type': 'stone', 'health': 120},
                {'x': 750, 'y': 410, 'width': 100, 'height': 20, 'type': 'stone', 'health': 120},
                {'x': 700, 'y': 470, 'width': 100, 'height': 20, 'type': 'wood', 'health': 90},
                
                # İç duvarlar - dikey
                {'x': 700, 'y': 350, 'width': 20, 'height': 60, 'type': 'glass', 'health': 80},
                {'x': 800, 'y': 370, 'width': 20, 'height': 60, 'type': 'glass', 'health': 80},
                {'x': 600, 'y': 370, 'width': 20, 'height': 60, 'type': 'glass', 'health': 80},
                {'x': 900, 'y': 380, 'width': 20, 'height': 40, 'type': 'stone', 'health': 100},
                {'x': 650, 'y': 430, 'width': 20, 'height': 40, 'type': 'wood', 'health': 85},
                
                # Köşe kuleleri
                {'x': 620, 'y': 380, 'width': 40, 'height': 40, 'type': 'stone', 'health': 130},
                {'x': 960, 'y': 380, 'width': 40, 'height': 40, 'type': 'stone', 'health': 130},
                {'x': 620, 'y': 440, 'width': 40, 'height': 40, 'type': 'wood', 'health': 110},
                {'x': 960, 'y': 440, 'width': 40, 'height': 40, 'type': 'wood', 'health': 110},
                
                # Merkez kule
                {'x': 750, 'y': 370, 'width': 60, 'height': 60, 'type': 'stone', 'health': 150},
            ],
            'pigs': [
                {'x': 750, 'y': 400, 'radius': 26, 'health': 160},
                {'x': 640, 'y': 400, 'radius': 22, 'health': 120},
                {'x': 860, 'y': 400, 'radius': 22, 'health': 120},
                {'x': 680, 'y': 360, 'radius': 20, 'health': 110},
                {'x': 820, 'y': 360, 'radius': 20, 'health': 110},
                {'x': 640, 'y': 460, 'radius': 18, 'health': 100},
                {'x': 860, 'y': 460, 'radius': 18, 'health': 100},
                {'x': 750, 'y': 440, 'radius': 24, 'health': 130}
            ]
        })
        
        # Level 24: KÖPRÜLÜ KALE - YENİ TASARIM
        levels.append({
            'name': "24",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 300, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 350, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20}
            ],
            'structures': [
                # Ana kuleler
                {'x': 500, 'y': 350, 'width': 60, 'height': 150, 'type': 'stone', 'health': 220, 'has_coin': True},
                {'x': 1050, 'y': 350, 'width': 60, 'height': 150, 'type': 'stone', 'health': 220},
                
                # Köprü ayakları
                {'x': 600, 'y': 400, 'width': 20, 'height': 100, 'type': 'stone', 'health': 150},
                {'x': 1000, 'y': 400, 'width': 20, 'height': 100, 'type': 'stone', 'health': 150},
                {'x': 700, 'y': 420, 'width': 20, 'height': 80, 'type': 'wood', 'health': 120},
                {'x': 900, 'y': 420, 'width': 20, 'height': 80, 'type': 'wood', 'health': 120},
                
                # Köprü platformları
                {'x': 620, 'y': 400, 'width': 180, 'height': 20, 'type': 'stone', 'health': 180},
                {'x': 820, 'y': 400, 'width': 180, 'height': 20, 'type': 'stone', 'health': 180},
                {'x': 650, 'y': 380, 'width': 140, 'height': 20, 'type': 'wood', 'health': 130},
                {'x': 830, 'y': 380, 'width': 140, 'height': 20, 'type': 'wood', 'health': 130},
                
                # Üst platformlar
                {'x': 550, 'y': 300, 'width': 100, 'height': 20, 'type': 'stone', 'health': 160},
                {'x': 970, 'y': 300, 'width': 100, 'height': 20, 'type': 'stone', 'health': 160},
                {'x': 570, 'y': 280, 'width': 60, 'height': 20, 'type': 'wood', 'health': 110},
                {'x': 990, 'y': 280, 'width': 60, 'height': 20, 'type': 'wood', 'health': 110},
                
                # Destek kirişleri
                {'x': 750, 'y': 350, 'width': 20, 'height': 50, 'type': 'glass', 'health': 90},
                {'x': 850, 'y': 350, 'width': 20, 'height': 50, 'type': 'glass', 'health': 90},
                {'x': 800, 'y': 370, 'width': 20, 'height': 30, 'type': 'stone', 'health': 100},
                
                # Alt platform
                {'x': 650, 'y': 500, 'width': 300, 'height': 20, 'type': 'stone', 'health': 140},
                {'x': 670, 'y': 480, 'width': 260, 'height': 20, 'type': 'wood', 'health': 100},
            ],
            'pigs': [
                {'x': 530, 'y': 425, 'radius': 28, 'health': 180},
                {'x': 1080, 'y': 425, 'radius': 28, 'health': 180},
                {'x': 750, 'y': 390, 'radius': 24, 'health': 140},
                {'x': 850, 'y': 390, 'radius': 24, 'health': 140},
                {'x': 800, 'y': 360, 'radius': 22, 'health': 130},
                {'x': 580, 'y': 310, 'radius': 20, 'health': 120},
                {'x': 1040, 'y': 310, 'radius': 20, 'health': 120},
                {'x': 800, 'y': 490, 'radius': 26, 'health': 150},
                {'x': 650, 'y': 450, 'radius': 18, 'health': 110},
                {'x': 950, 'y': 450, 'radius': 18, 'health': 110}
            ]
        })
        
        # Level 25: KRALIN KALESİ - YENİ TASARIM
        levels.append({
            'name': "25",
            'birds': [
                {'x': SLING_X, 'y': SLING_Y, 'radius': 15, 'color': RED, 'type': 'red', 'power': 10},
                {'x': SLING_X - 50, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 100, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 150, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 200, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 250, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 300, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8},
                {'x': SLING_X - 350, 'y': SLING_Y + 60, 'radius': 18, 'color': BLACK, 'type': 'black', 'power': 20},
                {'x': SLING_X - 400, 'y': SLING_Y + 60, 'radius': 14, 'color': YELLOW, 'type': 'yellow', 'power': 15},
                {'x': SLING_X - 450, 'y': SLING_Y + 60, 'radius': 12, 'color': BLUE, 'type': 'blue', 'power': 8}
            ],
            'structures': [
                # Ana kule
                {'x': 750, 'y': 250, 'width': 100, 'height': 250, 'type': 'stone', 'health': 300, 'has_coin': True},
                
                # Yan kuleler
                {'x': 600, 'y': 300, 'width': 60, 'height': 200, 'type': 'stone', 'health': 200},
                {'x': 960, 'y': 300, 'width': 60, 'height': 200, 'type': 'stone', 'health': 200},
                
                # Köprüler
                {'x': 660, 'y': 350, 'width': 90, 'height': 20, 'type': 'stone', 'health': 150},
                {'x': 870, 'y': 350, 'width': 90, 'height': 20, 'type': 'stone', 'health': 150},
                {'x': 680, 'y': 330, 'width': 70, 'height': 20, 'type': 'wood', 'health': 120},
                {'x': 880, 'y': 330, 'width': 70, 'height': 20, 'type': 'wood', 'health': 120},
                
                # Platformlar
                {'x': 650, 'y': 450, 'width': 200, 'height': 20, 'type': 'stone', 'health': 180},
                {'x': 670, 'y': 430, 'width': 160, 'height': 20, 'type': 'wood', 'health': 140},
                {'x': 690, 'y': 410, 'width': 120, 'height': 20, 'type': 'glass', 'health': 100},
                
                # Destekler
                {'x': 700, 'y': 300, 'width': 20, 'height': 100, 'type': 'stone', 'health': 160},
                {'x': 900, 'y': 300, 'width': 20, 'height': 100, 'type': 'stone', 'health': 160},
                {'x': 730, 'y': 280, 'width': 20, 'height': 120, 'type': 'wood', 'health': 130},
                {'x': 870, 'y': 280, 'width': 20, 'height': 120, 'type': 'wood', 'health': 130},
                
                # Üst platform
                {'x': 720, 'y': 200, 'width': 160, 'height': 20, 'type': 'stone', 'health': 170},
                {'x': 740, 'y': 180, 'width': 120, 'height': 20, 'type': 'wood', 'health': 125},
                
                # İç bölmeler
                {'x': 780, 'y': 300, 'width': 40, 'height': 100, 'type': 'stone', 'health': 140},
                {'x': 770, 'y': 350, 'width': 60, 'height': 20, 'type': 'glass', 'health': 90},
                {'x': 790, 'y': 400, 'width': 20, 'height': 50, 'type': 'wood', 'health': 110},
            ],
            'pigs': [
                {'x': 800, 'y': 375, 'radius': 30, 'health': 200},
                {'x': 630, 'y': 400, 'radius': 26, 'health': 160},
                {'x': 990, 'y': 400, 'radius': 26, 'health': 160},
                {'x': 750, 'y': 300, 'radius': 28, 'health': 180},
                {'x': 850, 'y': 300, 'radius': 28, 'health': 180},
                {'x': 700, 'y': 440, 'radius': 24, 'health': 150},
                {'x': 900, 'y': 440, 'radius': 24, 'health': 150},
                {'x': 800, 'y': 190, 'radius': 32, 'health': 220},
                {'x': 730, 'y': 350, 'radius': 22, 'health': 140},
                {'x': 870, 'y': 350, 'radius': 22, 'health': 140},
                {'x': 800, 'y': 450, 'radius': 26, 'health': 170},
                {'x': 800, 'y': 250, 'radius': 34, 'health': 250}
            ]
        })
        
        # Tüm objeleri ekran içinde olacak şekilde ayarla - SIKIŞTIRMA SORUNU ÇÖZÜMÜ
        for level in levels:
            for pig in level['pigs']:
                pig['x'] = min(max(pig['x'], 50), WIDTH - 50)
            
            for struct in level['structures']:
                struct['x'] = min(max(struct['x'], 10), WIDTH - struct['width'] - 10)
        
        return levels
    
    def start_level(self, level_index):
        if level_index < len(self.levels):
            level = self.levels[level_index]
            self.current_level = level_index
            
            # Devam etme denemesi sayacını sıfırla
            self.continue_attempts = 0
            
            # Başarısız level streak'i sıfırla
            if self.state == 'lost':
                self.streak = 0
            
            # Score sıfırla ama coins sıfırlama
            self.score = 0  # Level başında score sıfırlanır
            
            self.birds = [Bird(b['x'], b['y'], b['radius'], b['color'], b['type'], b['power']) 
                          for b in level['birds']]
            self.structures = [Structure(s['x'], s['y'], s['width'], s['height'], s['type'], s['health'], s.get('has_coin', False)) 
                              for s in level['structures']]
            self.pigs = [Pig(p['x'], p['y'], p['radius'], p['health']) 
                        for p in level['pigs']]
            
            self.projectile = None
            self.bird_index = 0
            self.state = 'playing'
            self.show_continue_popup = False
            
            # Level değişince dekorasyonları güncelle
            self.update_decorations()
    
    def draw_background(self):
        # Arka plan rengini tema göre ayarla
        if self.level_type == "normal":
            screen.fill(SKY_BLUE)
        elif self.level_type == "sunset":
            screen.fill((244, 193, 200))  # Gün batımı rengi
        else:  # night
            screen.fill((70, 70, 120))  # Gece rengi - DAHA AÇIK
        
        # Bulutlar
        for cloud in self.clouds:
            cloud.update()
            cloud.draw(screen)
        
        # Kelebekler
        for butterfly in self.butterflies:
            butterfly.update()
            butterfly.draw(screen)
        
        # Arılar
        for bee in self.bees:
            bee.update()
            bee.draw(screen)
        
        # Zemin
        ground_color = GROUND_GREEN
        if self.level_type == "night":
            ground_color = (20, 80, 20)  # Koyu yeşil
        elif self.level_type == "sunset":
            ground_color = (50, 120, 50)  # Daha açık yeşil
            
        pygame.draw.rect(screen, ground_color, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        pygame.draw.rect(screen, (0, 100, 0), (0, GROUND_Y, WIDTH, 5))
        
        # Çiçekler
        for flower in self.flowers:
            flower.draw(screen)
    
    def draw_slingshot(self):
        # Sapan gövdesi
        pygame.draw.line(screen, DARK_BROWN, (SLING_X - 35, SLING_Y + 40), (SLING_X - 35, SLING_Y - 60), 12)
        pygame.draw.line(screen, DARK_BROWN, (SLING_X + 35, SLING_Y + 40), (SLING_X + 35, SLING_Y - 60), 12)
        
        # Lastik
        if self.bird_index < len(self.birds) and not self.projectile:
            bird = self.birds[self.bird_index]
            pygame.draw.line(screen, (50, 50, 50), (SLING_X - 35, SLING_Y - 50), (bird.x, bird.y), 4)
            pygame.draw.line(screen, (50, 50, 50), (SLING_X + 35, SLING_Y - 50), (bird.x, bird.y), 4)
    
    def draw_trajectory(self):
        if self.drag_start and self.bird_index < len(self.birds):
            bird = self.birds[self.bird_index]
            dx = SLING_X - bird.x
            dy = SLING_Y - bird.y
            
            vx = dx * DRAG_POWER
            vy = dy * DRAG_POWER
            
            x, y = bird.x, bird.y
            for i in range(30):
                vy += GRAVITY
                x += vx
                y += vy
                
                if y > GROUND_Y or x < 0 or x > WIDTH:
                    break
                
                if i % 3 == 0:
                    pygame.draw.circle(screen, (50, 50, 50), (int(x), int(y)), 3)
    
    def draw_menu(self):
        self.draw_background()
        
        # Başlık - daha yukarıda ve büyük
        title_shadow = FONT_XL.render("ANGRY BIRDS", True, BLACK)
        title = FONT_XL.render("ANGRY BIRDS", True, RED)
        screen.blit(title_shadow, (WIDTH // 2 - title.get_width() // 2 + 4, 44))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 40))
        
        # Level kutucukları - 5 sütun, ilk versiyonun küçültülmüş hali
        total_levels = len(self.levels)
        cols = 5
        rows = (total_levels + cols - 1) // cols
        
        # Kutucuk boyutları (ilk versiyonun küçültülmüş hali)
        box_width = 85  # Küçültüldü
        box_height = 85  # Küçültüldü
        spacing = 18  # Küçültüldü
        
        # Toplam alan genişliği
        total_width = cols * box_width + (cols - 1) * spacing
        total_height = rows * box_height + (rows - 1) * spacing
        
        # Başlangıç pozisyonu (başlıktan sonra)
        start_x = WIDTH // 2 - total_width // 2
        start_y = 140  # Başlıktan sonra başla
        
        # ANA MENÜDE COİN GÖSTERGESİ KALDIRILDI
        
        for i in range(total_levels):
            row = i // cols
            col = i % cols
            
            x = start_x + col * (box_width + spacing)
            y = start_y + row * (box_height + spacing)
            
            # Level renk grupları
            if i < 5:
                box_color = (100, 200, 255)    # 1-5: Açık mavi
            elif i < 10:
                box_color = (255, 200, 100)    # 6-10: Turuncu
            elif i < 15:
                box_color = (255, 100, 100)    # 11-15: Kırmızı
            elif i < 20:
                box_color = (150, 50, 150)     # 16-20: Mor
            else:
                box_color = (200, 50, 100)     # 21-25: Kırmızı-Mor (YENİ RENK)
            
            # Kutucuk
            pygame.draw.rect(screen, box_color, (x, y, box_width, box_height), border_radius=12)
            pygame.draw.rect(screen, BLACK, (x, y, box_width, box_height), 4, border_radius=12)
            
            # Level Numarası
            num_text = FONT_MED.render(str(i + 1), True, WHITE)
            num_shadow = FONT_MED.render(str(i + 1), True, BLACK)
            
            # Numara ortada
            screen.blit(num_shadow, (x + box_width // 2 - num_text.get_width() // 2 + 2, 
                                   y + box_height // 2 - num_text.get_height() // 2 + 2))
            screen.blit(num_text, (x + box_width // 2 - num_text.get_width() // 2,
                                 y + box_height // 2 - num_text.get_height() // 2))
            
            # Köşe ikonları (ilk versiyon gibi)
            icon_size = 10  # Küçültüldü
            
            # Sol üst köşe - Kuş
            bird_colors = [RED, YELLOW, BLUE, BLACK]
            bird_color = bird_colors[i % 4]
            pygame.draw.circle(screen, bird_color, (x + icon_size, y + icon_size), 5)
            pygame.draw.circle(screen, BLACK, (x + icon_size, y + icon_size), 5, 1)
            
            # Sağ üst köşe - Domuz
            pygame.draw.circle(screen, (100, 200, 100), (x + box_width - icon_size, y + icon_size), 5)
            pygame.draw.circle(screen, BLACK, (x + box_width - icon_size, y + icon_size), 5, 1)
            
            # Sol alt köşe - Tahta
            pygame.draw.rect(screen, WOOD_BROWN, (x + icon_size - 4, y + box_height - icon_size - 4, 8, 6))
            pygame.draw.rect(screen, BLACK, (x + icon_size - 4, y + box_height - icon_size - 4, 8, 6), 1)
            
            # Sağ alt köşe - Taş
            pygame.draw.rect(screen, STONE_GRAY, (x + box_width - icon_size - 4, y + box_height - icon_size - 4, 8, 6))
            pygame.draw.rect(screen, BLACK, (x + box_width - icon_size - 4, y + box_height - icon_size - 4, 8, 6), 1)
    
    def draw_game(self):
        self.draw_background()
        
        # Yapılar
        for struct in self.structures:
            struct.draw(screen)
        
        # Domuzlar
        for pig in self.pigs:
            pig.draw(screen)
        
        # Sapan
        self.draw_slingshot()
        
        # Bekleme sırasındaki kuşlar (kuyruk)
        for i in range(self.bird_index, len(self.birds)):
            if i != self.bird_index:  # Aktif kuşu çizme
                self.birds[i].draw(screen)
        
        # Aktif kuş
        if self.bird_index < len(self.birds):
            self.birds[self.bird_index].draw(screen)
        
        # Yörünge çizgisi
        self.draw_trajectory()
        
        # Fırlatılan kuş
        if self.projectile:
            self.projectile.draw(screen)
        
        # UI - Coin bilgisi butonların altına taşındı
        score_text = FONT_SMALL.render(f"SKOR: {self.score}", True, WHITE)
        score_shadow = FONT_SMALL.render(f"SKOR: {self.score}", True, BLACK)
        screen.blit(score_shadow, (22, 22))
        screen.blit(score_text, (20, 20))
        
        level_text = FONT_MED.render(f"LEVEL {self.levels[self.current_level]['name']}", True, WHITE)
        level_shadow = FONT_MED.render(f"LEVEL {self.levels[self.current_level]['name']}", True, BLACK)
        screen.blit(level_shadow, (WIDTH // 2 - level_text.get_width() // 2 + 2, 22))
        screen.blit(level_text, (WIDTH // 2 - level_text.get_width() // 2, 20))
        
        # Kalan kuş sayısı - level yazısının altında
        birds_left = len(self.birds) - self.bird_index
        if self.projectile:
            birds_left = len(self.birds)
        bird_text = FONT_SMALL.render(f"KUŞ: {birds_left}", True, WHITE)
        bird_shadow = FONT_SMALL.render(f"KUŞ: {birds_left}", True, BLACK)
        screen.blit(bird_shadow, (22, 72))
        screen.blit(bird_text, (20, 70))
        
        # Coin bilgisi - butonların altında
        coin_text = FONT_SMALL.render(f"{self.coins}", True, COIN_GOLD)
        coin_shadow = FONT_SMALL.render(f"{self.coins}", True, BLACK)
        coin_x = WIDTH - 90  # Butonların ortasına hizala
        coin_y = 105  # Butonların altına
        screen.blit(coin_shadow, (coin_x + 2, coin_y + 2))
        screen.blit(coin_text, (coin_x, coin_y))
        
        # Coin ikonu
        pygame.draw.circle(screen, COIN_GOLD, (coin_x - 25, coin_y + 10), 12)
        pygame.draw.circle(screen, BLACK, (coin_x - 25, coin_y + 10), 12, 2)
        pygame.draw.circle(screen, (255, 255, 200), (coin_x - 25, coin_y + 10), 8)
        
        # Butonlar
        self.restart_btn.draw(screen)
        self.menu_btn.draw(screen)
    
    def draw_continue_popup(self):
        # Karanlık arkaplan
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        # Popup kutusu - Daha oyun havasında
        popup_width = 600
        popup_height = 450
        popup_x = WIDTH // 2 - popup_width // 2
        popup_y = HEIGHT // 2 - popup_height // 2
        
        # Tahta dokulu arkaplan
        pygame.draw.rect(screen, (139, 90, 43), (popup_x, popup_y, popup_width, popup_height), border_radius=20)
        pygame.draw.rect(screen, (101, 67, 33), (popup_x + 10, popup_y + 10, popup_width - 20, popup_height - 20), border_radius=15)
        
        # Kenar çerçevesi
        pygame.draw.rect(screen, (210, 180, 140), (popup_x, popup_y, popup_width, popup_height), 8, border_radius=20)
        pygame.draw.rect(screen, BLACK, (popup_x, popup_y, popup_width, popup_height), 4, border_radius=20)
        
        # Başlık - Angry Birds tarzında (yazı boyutu küçültüldü)
        title_bg = pygame.Rect(popup_x + 50, popup_y + 20, popup_width - 100, 60)
        pygame.draw.rect(screen, (200, 50, 50), title_bg, border_radius=10)
        pygame.draw.rect(screen, BLACK, title_bg, 4, border_radius=10)
        
        title = FONT_SMALL.render("DEVAM ETMEK İSTER MİSİN?", True, YELLOW)
        title_shadow = FONT_SMALL.render("DEVAM ETMEK İSTER MİSİN?", True, BLACK)
        screen.blit(title_shadow, (WIDTH // 2 - title.get_width() // 2 + 2, popup_y + 43))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, popup_y + 41))
        
        # Coin bilgisi - Basitleştirilmiş
        coin_bg = pygame.Rect(popup_x + 150, popup_y + 100, 300, 50)
        pygame.draw.rect(screen, (50, 50, 100), coin_bg, border_radius=10)
        pygame.draw.rect(screen, (100, 100, 200), coin_bg, 4, border_radius=10)
        
        # Büyük coin ikonu
        coin_x = popup_x + 170
        coin_y = popup_y + 125
        pygame.draw.circle(screen, COIN_GOLD, (coin_x, coin_y), 18)
        pygame.draw.circle(screen, BLACK, (coin_x, coin_y), 18, 3)
        pygame.draw.circle(screen, (255, 255, 200), (coin_x, coin_y), 10)
        
        coin_text = FONT_SMALL.render(f": {self.coins}", True, WHITE)
        screen.blit(coin_text, (coin_x + 25, coin_y - 12))
        
        # Seçenekler - Angry Birds tarzında
        options = [
            {"birds": 1, "base_cost": 10, "y": popup_y + 170},
            {"birds": 2, "base_cost": 15, "y": popup_y + 240},
            {"birds": 3, "base_cost": 20, "y": popup_y + 310}
        ]
        
        self.continue_options = []
        for i, option in enumerate(options):
            cost = option["base_cost"] * (2 ** self.continue_attempts)
            option_rect = pygame.Rect(popup_x + 100, option["y"], popup_width - 200, 50)
            
            # Buton rengi
            if self.coins >= cost:
                btn_color = (70, 170, 70)
                hover_color = (100, 220, 100)
                border_color = (40, 140, 40)
            else:
                btn_color = (120, 120, 120)
                hover_color = (150, 150, 150)
                border_color = (90, 90, 90)
            
            # Hover kontrolü
            mouse_pos = pygame.mouse.get_pos()
            is_hover = option_rect.collidepoint(mouse_pos)
            
            # Buton gölgesi
            pygame.draw.rect(screen, (40, 40, 40), (option_rect.x + 4, option_rect.y + 4, option_rect.width, option_rect.height), border_radius=10)
            
            # Buton
            pygame.draw.rect(screen, hover_color if is_hover else btn_color, option_rect, border_radius=10)
            pygame.draw.rect(screen, border_color, option_rect, 4, border_radius=10)
            
            # Kuş ikonları (Angry Birds tarzında)
            for j in range(option["birds"]):
                bird_x = option_rect.x + 25 + j * 35
                bird_y = option_rect.centery
                
                # Kuş gövdesi
                pygame.draw.circle(screen, RED, (bird_x, bird_y), 12)
                pygame.draw.circle(screen, BLACK, (bird_x, bird_y), 12, 2)
                
                # Göz
                pygame.draw.circle(screen, WHITE, (bird_x + 5, bird_y - 4), 6)
                pygame.draw.circle(screen, BLACK, (bird_x + 6, bird_y - 4), 3)
                
                # Gaga
                points = [(bird_x + 9, bird_y), 
                         (bird_x + 18, bird_y - 4),
                         (bird_x + 18, bird_y + 4)]
                pygame.draw.polygon(screen, ORANGE, points)
                pygame.draw.polygon(screen, BLACK, points, 1)
            
            # Eşittir işareti
            equals_x = option_rect.x + 25 + option["birds"] * 35 + 10
            equals_y = option_rect.centery
            pygame.draw.rect(screen, WHITE, (equals_x - 10, equals_y - 3, 20, 6))
            pygame.draw.rect(screen, WHITE, (equals_x - 10, equals_y + 3, 20, 6))
            
            # Coin ikonu ve miktarı
            coin_icon_x = equals_x + 25
            coin_icon_y = option_rect.centery
            
            # Büyük coin
            pygame.draw.circle(screen, COIN_GOLD, (coin_icon_x, coin_icon_y), 15)
            pygame.draw.circle(screen, BLACK, (coin_icon_x, coin_icon_y), 15, 2)
            pygame.draw.circle(screen, (255, 255, 200), (coin_icon_x, coin_icon_y), 8)
            
            # Coin miktarı
            cost_text = FONT_SMALL.render(str(cost), True, WHITE)
            screen.blit(cost_text, (coin_icon_x + 20, coin_icon_y - 10))
            
            self.continue_options.append({
                "rect": option_rect,
                "birds": option["birds"],
                "cost": cost,
                "enabled": self.coins >= cost
            })
        
        # İptal butonu - Kırmızı ve gösterişli
        cancel_rect = pygame.Rect(popup_x + popup_width // 2 - 100, popup_y + 380, 200, 50)
        
        # Buton gölgesi
        pygame.draw.rect(screen, (80, 40, 40), (cancel_rect.x + 4, cancel_rect.y + 4, cancel_rect.width, cancel_rect.height), border_radius=10)
        
        # Buton
        mouse_pos = pygame.mouse.get_pos()
        is_hover_cancel = cancel_rect.collidepoint(mouse_pos)
        cancel_color = (220, 80, 80) if is_hover_cancel else (180, 60, 60)
        
        pygame.draw.rect(screen, cancel_color, cancel_rect, border_radius=10)
        pygame.draw.rect(screen, (140, 40, 40), cancel_rect, 4, border_radius=10)
        
        # Çarpı işareti
        cx, cy = cancel_rect.centerx, cancel_rect.centery
        pygame.draw.line(screen, WHITE, (cx - 12, cy - 12), (cx + 12, cy + 12), 5)
        pygame.draw.line(screen, WHITE, (cx + 12, cy - 12), (cx - 12, cy + 12), 5)
        
        self.continue_options.append({
            "rect": cancel_rect,
            "birds": 0,
            "cost": 0,
            "enabled": True,
            "cancel": True
        })
    
    def draw_end_screen(self, won):
        self.draw_background()
        
        if won:
            title = FONT_XL.render("KAZANDIN!", True, YELLOW)
            title_shadow = FONT_XL.render("KAZANDIN!", True, BLACK)
        else:
            title = FONT_XL.render("KAYBETTIN!", True, RED)
            title_shadow = FONT_XL.render("KAYBETTIN!", True, BLACK)
        
        screen.blit(title_shadow, (WIDTH // 2 - title.get_width() // 2 + 4, HEIGHT // 2 - 154))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 150))
        
        score_text = FONT_LARGE.render(f"SKOR: {self.score}", True, WHITE)
        score_shadow = FONT_LARGE.render(f"SKOR: {self.score}", True, BLACK)
        screen.blit(score_shadow, (WIDTH // 2 - score_text.get_width() // 2 + 2, HEIGHT // 2 - 52))
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 50))
        
        # Ortalanmış butonlar
        if won and self.current_level < len(self.levels) - 1:
            # Kazandıysa ve son level değilse: 3 buton
            restart_btn = Button(WIDTH // 2 - 130, HEIGHT // 2 + 30, 80, 80, 'restart')
            menu_btn = Button(WIDTH // 2 - 40, HEIGHT // 2 + 30, 80, 80, 'menu')
            next_btn = Button(WIDTH // 2 + 50, HEIGHT // 2 + 30, 80, 80, 'next')
            
            restart_btn.draw(screen)
            menu_btn.draw(screen)
            next_btn.draw(screen)
            
            return restart_btn, menu_btn, next_btn
        else:
            # Kaybettiysen veya son level'da kazandıysan: 2 buton
            restart_btn = Button(WIDTH // 2 - 90, HEIGHT // 2 + 30, 80, 80, 'restart')
            menu_btn = Button(WIDTH // 2 + 10, HEIGHT // 2 + 30, 80, 80, 'menu')
            
            restart_btn.draw(screen)
            menu_btn.draw(screen)
            
            return restart_btn, menu_btn, None
    
    def move_birds_forward(self):
        """Kuşları sapana doğru kaydır"""
        for i in range(self.bird_index, len(self.birds)):
            if i == self.bird_index:
                # Aktif kuş sapana gelsin
                self.birds[i].x = SLING_X
                self.birds[i].y = SLING_Y
            else:
                # Diğer kuşlar bir sıra ilerlesin
                offset = (i - self.bird_index) * 50
                self.birds[i].x = SLING_X - offset
                self.birds[i].y = SLING_Y + 60
    
    def continue_with_birds(self, num_birds, cost):
        """Belirtilen sayıda kuşla devam et"""
        if self.coins >= cost:
            self.coins -= cost
            self.continue_attempts += 1  # Deneme sayısını artır
            
            # Yeni kuşlar ekle
            for i in range(num_birds):
                new_bird = Bird(SLING_X - (len(self.birds) + i) * 50, SLING_Y + 60,
                              15, RED, 'red', 10)
                self.birds.append(new_bird)
            
            # Oyun durumunu sıfırla
            self.projectile = None
            self.bird_index = len(self.birds) - num_birds
            self.state = 'playing'
            self.show_continue_popup = False
            
            # Kuşları öne kaydır
            self.move_birds_forward()
    
    def run(self):
        running = True
        end_buttons = None
        
        while running:
            mouse_pos = pygame.mouse.get_pos()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                if self.state == 'menu':
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        total_levels = len(self.levels)
                        cols = 5
                        rows = (total_levels + cols - 1) // cols
                        
                        box_width = 85
                        box_height = 85
                        spacing = 18
                        
                        total_width = cols * box_width + (cols - 1) * spacing
                        total_height = rows * box_height + (rows - 1) * spacing
                        
                        start_x = WIDTH // 2 - total_width // 2
                        start_y = 140
                        
                        for i in range(total_levels):
                            row = i // cols
                            col = i % cols
                            
                            x = start_x + col * (box_width + spacing)
                            y = start_y + row * (box_height + spacing)
                            
                            if x < mouse_pos[0] < x + box_width and y < mouse_pos[1] < y + box_height:
                                self.start_level(i)
                                break
                
                elif self.state == 'playing':
                    # Buton kontrolleri
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if self.restart_btn.is_clicked(mouse_pos):
                            self.start_level(self.current_level)
                        elif self.menu_btn.is_clicked(mouse_pos):
                            self.state = 'menu'
                            # Ana menüye dönünce score ve streak sıfırlanır ama coins korunur
                            self.score = 0
                            self.streak = 0
                            self.continue_attempts = 0
                        elif not self.projectile and self.bird_index < len(self.birds):
                            bird = self.birds[self.bird_index]
                            dx = mouse_pos[0] - bird.x
                            dy = mouse_pos[1] - bird.y
                            if math.sqrt(dx**2 + dy**2) < bird.radius + 20:
                                self.drag_start = mouse_pos
                    
                    elif event.type == pygame.MOUSEMOTION:
                        self.restart_btn.check_hover(mouse_pos)
                        self.menu_btn.check_hover(mouse_pos)
                        
                        if self.drag_start and not self.projectile and self.bird_index < len(self.birds):
                            mx, my = mouse_pos
                            dx = SLING_X - mx
                            dy = SLING_Y - my
                            distance = math.sqrt(dx**2 + dy**2)
                            
                            if distance > MAX_DRAG:
                                angle = math.atan2(dy, dx)
                                mx = SLING_X - math.cos(angle) * MAX_DRAG
                                my = SLING_Y - math.sin(angle) * MAX_DRAG
                            
                            self.birds[self.bird_index].x = mx
                            self.birds[self.bird_index].y = my
                    
                    elif event.type == pygame.MOUSEBUTTONUP:
                        if self.drag_start and not self.projectile and self.bird_index < len(self.birds):
                            bird = self.birds[self.bird_index]
                            dx = SLING_X - bird.x
                            dy = SLING_Y - bird.y
                            
                            self.projectile = Bird(bird.x, bird.y, bird.radius, bird.color, bird.bird_type, bird.power)
                            self.projectile.vx = dx * DRAG_POWER
                            self.projectile.vy = dy * DRAG_POWER
                            
                            self.birds.pop(self.bird_index)
                            self.drag_start = None
                
                elif self.state in ['won', 'lost']:
                    if event.type == pygame.MOUSEBUTTONDOWN and end_buttons:
                        if end_buttons[0].is_clicked(mouse_pos):  # Restart
                            self.start_level(self.current_level)
                        elif end_buttons[1].is_clicked(mouse_pos):  # Menu
                            self.state = 'menu'
                            # Ana menüye dönünce score ve streak sıfırlanır ama coins korunur
                            self.score = 0
                            self.streak = 0
                            self.continue_attempts = 0
                        elif end_buttons[2] and end_buttons[2].is_clicked(mouse_pos):  # Next
                            next_level = self.current_level + 1
                            if next_level < len(self.levels):
                                # Level geçişi bonusu (level geçildiğinde)
                                level_bonus = (self.current_level + 1) * 100  # Her level için artan bonus
                                self.score += level_bonus
                                # Level tamamlama coin bonusu
                                self.coins += 1  # Level tamamlayınca 1 coin kazan
                                self.start_level(next_level)
                    
                    elif event.type == pygame.MOUSEMOTION and end_buttons:
                        end_buttons[0].check_hover(mouse_pos)
                        end_buttons[1].check_hover(mouse_pos)
                        if end_buttons[2]:
                            end_buttons[2].check_hover(mouse_pos)
                
                elif self.state == 'continue_popup':
                    if event.type == pygame.MOUSEBUTTONDOWN and self.continue_options:
                        for option in self.continue_options:
                            if option["rect"].collidepoint(mouse_pos):
                                if option.get("cancel", False):
                                    # İptal edildi
                                    self.state = 'lost'
                                    self.show_continue_popup = False
                                    # Kaybetme durumunda streak sıfırlanır
                                    self.streak = 0
                                elif option["enabled"]:
                                    # Devam et seçildi
                                    self.continue_with_birds(option["birds"], option["cost"])
                                break
            
            # Oyun mantığı
            if self.state == 'playing':
                if self.projectile:
                    done = self.projectile.update()
                    
                    # Çarpışma kontrolü - Yapılar
                    for struct in self.structures[:]:
                        destroyed, coin_earned = struct.check_collision(self.projectile)
                        if coin_earned:
                            # Coin kazan - SADECE 1 COIN
                            self.coins += 1
                            self.score += 50  # Coin için bonus puan
                        if destroyed:
                            self.structures.remove(struct)
                            self.score += 100
                            self.streak += 1  # Streak artır
                    
                    # Çarpışma kontrolü - Domuzlar
                    for pig in self.pigs[:]:
                        if pig.check_collision(self.projectile):
                            self.pigs.remove(pig)
                            # Streak bonusu: art arda vurulan her domuz için ek puan
                            streak_bonus = min(self.streak * 50, 500)  # Maksimum 500 bonus
                            self.score += 500 + streak_bonus
                            # Domuz vurulunca 1 coin kazan
                            self.coins += 1
                            self.streak += 1  # Streak artır
                    
                    if done:
                        self.projectile = None
                        if len(self.birds) == 0:
                            if len(self.pigs) == 0:
                                # Tüm domuzlar vuruldu, level kazanıldı
                                # Kalan kuşlar için bonus
                                remaining_birds = len(self.birds) - self.bird_index
                                self.score += remaining_birds * 500
                                
                                # Level tamamlama bonusu
                                level_completion_bonus = (self.current_level + 1) * 200
                                self.score += level_completion_bonus
                                
                                # Level tamamlama coin bonusu
                                self.coins += 1  # Level tamamlayınca 1 coin kazan
                                
                                # Streak'i koru (bir sonraki level'a taşı)
                                self.state = 'won'
                            else:
                                # Kuş kalmadı ama domuzlar var
                                pygame.time.wait(800)
                                # İkinci şans popup'ını göster
                                self.show_continue_popup = True
                                self.state = 'continue_popup'
                                self.streak = 0  # Başarısız denemede streak sıfırlanır
                        else:
                            # Kuşları öne kaydır
                            self.move_birds_forward()
                
                # Kazanma kontrolü (tüm domuzlar vurulduysa)
                if len(self.pigs) == 0 and not self.projectile:
                    # Kalan kuşlar için bonus
                    remaining_birds = len(self.birds) - self.bird_index
                    self.score += remaining_birds * 500
                    
                    # Level tamamlama bonusu
                    level_completion_bonus = (self.current_level + 1) * 200
                    self.score += level_completion_bonus
                    
                    # Level tamamlama coin bonusu
                    self.coins += 1  # Level tamamlayınca 1 coin kazan
                    
                    # Streak'i koru (bir sonraki level'a taşı)
                    self.state = 'won'
            
            # Çizim
            if self.state == 'menu':
                self.draw_menu()
            elif self.state == 'playing':
                self.draw_game()
            elif self.state in ['won', 'lost']:
                end_buttons = self.draw_end_screen(self.state == 'won')
            elif self.state == 'continue_popup':
                self.draw_game()
                self.draw_continue_popup()
            
            pygame.display.flip()
            clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()

    #pyinstaller --onefile --windowed --icon=icon.ico --name="AngryBirds" --clean angrybirds.py