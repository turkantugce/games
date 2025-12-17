# -*- coding: utf-8 -*-
import math
import random
import sys
import os
import pygame

# ==================== AYARLAR ====================

WIDTH, HEIGHT = 640, 800
FPS = 60

BUBBLE_RADIUS = 20
BUBBLE_DIAMETER = BUBBLE_RADIUS * 2
GRID_COLS = 16
GRID_ROWS = 16

SHOOTER_Y = HEIGHT - 60
SHOOT_SPEED = 10

MATCH_COUNT = 3

# Nişan açısı
CENTER_ANGLE = -math.pi / 2
ANGLE_RANGE = math.radians(80)
MIN_ANGLE = CENTER_ANGLE - ANGLE_RANGE
MAX_ANGLE = CENTER_ANGLE + ANGLE_RANGE
ANGLE_STEP = math.radians(2.5)

# Zorluk: belirli sayıda atıştan sonra satır indirme
SHOTS_PER_DROP = 5

# Satır düşme animasyonu
DROP_ANIM_SPEED = 3

# Coin sistemi
COIN_SPAWN_RATE = 50
COINS_FOR_CONTINUE = 5

# Highscore dosyası
HIGHSCORE_FILE = "highscores.txt"

COLORS = [
    (255, 100, 100),   # Kırmızı
    (100, 255, 100),   # Yeşil
    (100, 100, 255),   # Mavi
    (255, 255, 100),   # Sarı
    (255, 150, 255),   # Pembe
]

COIN_COLOR = (255, 215, 0)

BG_COLOR = (30, 30, 40)
TEXT_COLOR = (240, 240, 240)
SHOOTER_COLOR = (230, 230, 230)


# ==================== Yardımcı Fonksiyonlar ====================

def grid_to_pixel(col, row):
    """Hexagonal grid için piksel konumu"""
    x = col * BUBBLE_DIAMETER + BUBBLE_RADIUS
    x_offset = (row % 2) * BUBBLE_RADIUS
    y = row * (BUBBLE_DIAMETER * 0.866) + BUBBLE_RADIUS + 40
    return x + x_offset, y


def pixel_to_grid(x, y):
    """Piksel konumundan grid koordinatına"""
    y_adjusted = y - 40
    row = int(y_adjusted / (BUBBLE_DIAMETER * 0.866))
    row = max(0, min(GRID_ROWS - 1, row))
    
    x_offset = (row % 2) * BUBBLE_RADIUS
    col = int((x - x_offset) / BUBBLE_DIAMETER)
    col = max(0, min(GRID_COLS - 1, col))
    
    return col, row


def in_bounds(c, r):
    return 0 <= c < GRID_COLS and 0 <= r < GRID_ROWS


def neighbors(col, row):
    """Hexagonal grid için komşular"""
    if row % 2 == 0:
        dirs = [
            (-1, 0), (1, 0),
            (-1, -1), (0, -1),
            (-1, 1), (0, 1),
        ]
    else:
        dirs = [
            (-1, 0), (1, 0),
            (0, -1), (1, -1),
            (0, 1), (1, 1),
        ]
    
    for dc, dr in dirs:
        c2, r2 = col + dc, row + dr
        if in_bounds(c2, r2):
            yield c2, r2


def dist(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)


# ==================== Balon Nesnesi ====================

class Bubble:
    def __init__(self, col=None, row=None, color=None, x=None, y=None, moving=False, vel=None, is_coin=False):
        self.color = color or random.choice(COLORS)
        self.moving = moving
        self.is_coin = is_coin

        if moving:
            self.x, self.y = x, y
            self.vx, self.vy = vel
        else:
            self.col = col
            self.row = row
            self.x, self.y = grid_to_pixel(col, row)
            self.vx = 0
            self.vy = 0

    def draw(self, surface, y_offset=0):
        draw_y = int(self.y + y_offset)
        
        if self.is_coin:
            pygame.draw.circle(surface, COIN_COLOR, (int(self.x), draw_y), BUBBLE_RADIUS)
            pygame.draw.circle(surface, (255, 255, 150), (int(self.x), draw_y), BUBBLE_RADIUS - 4)
            font = pygame.font.Font(None, 24)
            coin_text = font.render("$", True, (200, 150, 0))
            surface.blit(coin_text, (int(self.x) - 6, draw_y - 10))
        else:
            pygame.draw.circle(surface, self.color, (int(self.x), draw_y), BUBBLE_RADIUS)
            highlight_color = tuple(min(255, c + 80) for c in self.color)
            pygame.draw.circle(surface, highlight_color, 
                             (int(self.x) - 5, draw_y - 5), 6)

    def update(self):
        if not self.moving:
            return

        self.x += self.vx
        self.y += self.vy

        if self.x - BUBBLE_RADIUS < 0:
            self.x = BUBBLE_RADIUS
            self.vx = abs(self.vx)
        elif self.x + BUBBLE_RADIUS > WIDTH:
            self.x = WIDTH - BUBBLE_RADIUS
            self.vx = -abs(self.vx)


# ==================== Oyun Sınıfı ====================

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()

        self.font = pygame.font.Font(None, 28)
        self.big_font = pygame.font.Font(None, 56)

        self.reset_game_state()

    def reset_game_state(self):
        self.grid = [[None for _ in range(GRID_ROWS)] for _ in range(GRID_COLS)]
        self.score = 0
        self.coins = 0
        self.total_bubbles_created = 0

        self.shooter_x = WIDTH // 2
        self.angle = CENTER_ANGLE

        self.current = None
        self.loaded_color = random.choice(COLORS)

        self.shots_since_drop = 0
        self.shots_per_drop = SHOTS_PER_DROP

        self.drop_anim_active = False
        self.drop_anim_offset = 0

        self.game_over_flag = False

        self.pop_animations = []
        self.fall_animations = []
        self.coin_collect_anims = []
        self.particles = []

        self.fill_start_rows()

    def spawn_grid_bubble(self, col, row, color=None, force_normal=False):
        """Grid balon üretimi - force_normal ile coin engellenir"""
        if force_normal:
            if color is None:
                color = random.choice(COLORS)
            return Bubble(col=col, row=row, color=color, is_coin=False)
        
        self.total_bubbles_created += 1
        is_coin = (self.total_bubbles_created % COIN_SPAWN_RATE == 0)
        
        if is_coin:
            return Bubble(col=col, row=row, color=COIN_COLOR, is_coin=True)
        else:
            if color is None:
                color = random.choice(COLORS)
            return Bubble(col=col, row=row, color=color, is_coin=False)

    def fill_start_rows(self):
        """Başlangıç satırlarını doldur - coin'siz"""
        start_rows = 6
        for r in range(start_rows):
            for c in range(GRID_COLS):
                # Hexagonal grid'de tek satırların son sütunu boş
                if r % 2 == 1 and c == GRID_COLS - 1:
                    continue
                # Başlangıçta coin olmasın
                self.grid[c][r] = self.spawn_grid_bubble(c, r, force_normal=True)

    def shoot(self):
        if self.drop_anim_active:
            return
        if self.current is not None:
            return

        vx = SHOOT_SPEED * math.cos(self.angle)
        vy = SHOOT_SPEED * math.sin(self.angle)

        self.current = Bubble(
            color=self.loaded_color,
            x=self.shooter_x,
            y=SHOOTER_Y,
            moving=True,
            vel=(vx, vy),
        )

        self.loaded_color = random.choice(COLORS)

    def place_current(self):
        """Hareket eden balon grid'e yerleşir - akıllı snap-to-grid"""
        # Önce collision olan balonları ve tavanı kontrol et
        min_dist = float('inf')
        best_pos = None
        
        # Yakındaki dolu hücrelerin komşularını kontrol et
        candidates = set()
        
        # Tavana yakınsa
        if self.current.y - BUBBLE_RADIUS <= 40 + BUBBLE_DIAMETER:
            for c in range(GRID_COLS):
                if self.grid[c][0] is None:
                    candidates.add((c, 0))
        
        # Mevcut balonların komşularını kontrol et
        for c in range(GRID_COLS):
            for r in range(GRID_ROWS):
                if self.grid[c][r] is not None:
                    # Bu balonun yakınında mıyız?
                    px, py = grid_to_pixel(c, r)
                    d = dist(self.current.x, self.current.y, px, py + self.drop_anim_offset)
                    if d < BUBBLE_DIAMETER * 2:
                        # Bu balonun komşularını adaylar listesine ekle
                        for nc, nr in neighbors(c, r):
                            if self.grid[nc][nr] is None:
                                candidates.add((nc, nr))
        
        # Adaylar arasından en yakın olanı bul
        for c, r in candidates:
            px, py = grid_to_pixel(c, r)
            d = dist(self.current.x, self.current.y, px, py + self.drop_anim_offset)
            if d < min_dist:
                min_dist = d
                best_pos = (c, r)
        
        if best_pos is None:
            # Hiç aday bulunamadıysa en yakın boş hücreyi bul (yedek)
            for c in range(GRID_COLS):
                for r in range(GRID_ROWS):
                    if self.grid[c][r] is None:
                        px, py = grid_to_pixel(c, r)
                        d = dist(self.current.x, self.current.y, px, py)
                        if d < min_dist:
                            min_dist = d
                            best_pos = (c, r)
        
        if best_pos is None:
            self.current = None
            return
        
        col, row = best_pos
        
        # Coin kontrolü
        if self.current.is_coin:
            self.coins += 1
            self.coin_collect_anims.append({
                "x": self.current.x,
                "y": self.current.y,
                "target_x": WIDTH - 80,
                "target_y": 10,
                "life": 30,
                "progress": 0,
            })
            self.create_particles(self.current.x, self.current.y, COIN_COLOR, 15)
            self.current = None
            self.check_floating_after_shot()
        else:
            self.grid[col][row] = Bubble(col=col, row=row, color=self.current.color)
            self.current = None
            self.check_match(col, row)

        # Atış sayısını arttır
        self.shots_since_drop += 1
        if self.shots_since_drop >= self.shots_per_drop:
            self.drop_rows()
            self.shots_since_drop = 0

    def check_floating_after_shot(self):
        """Coin balonu vurulduğunda havada kalanları kontrol et"""
        self.remove_floating_bubbles()
        self.shots_since_drop += 1
        if self.shots_since_drop >= self.shots_per_drop:
            self.drop_rows()
            self.shots_since_drop = 0

    def check_match(self, col, row):
        target = self.grid[col][row]
        if target is None or target.is_coin:
            return

        color = target.color
        visited = set()
        stack = [(col, row)]

        while stack:
            c, r = stack.pop()
            if (c, r) in visited:
                continue
            visited.add((c, r))

            for c2, r2 in neighbors(c, r):
                b = self.grid[c2][r2]
                if b is not None and not b.is_coin and b.color == color and (c2, r2) not in visited:
                    stack.append((c2, r2))

        if len(visited) >= MATCH_COUNT:
            for c, r in visited:
                b = self.grid[c][r]
                if b is not None:
                    start_y = b.y + self.drop_anim_offset
                    self.pop_animations.append({
                        "x": b.x,
                        "y": start_y,
                        "color": b.color,
                        "radius": BUBBLE_RADIUS,
                        "max_radius": BUBBLE_RADIUS * 2.5,
                        "life": 20,
                    })
                    self.create_particles(b.x, start_y, b.color, 8)
                    
                self.grid[c][r] = None

            self.score += len(visited) * 10
            self.remove_floating_bubbles()

    def create_particles(self, x, y, color, count):
        """Patlama parçacıkları oluştur"""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            self.particles.append({
                "x": x,
                "y": y,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "color": color,
                "life": random.randint(20, 40),
                "size": random.randint(3, 7),
            })

    def remove_floating_bubbles(self):
        """Üste bağlı olmayan balonları düşür"""
        from collections import deque

        visited = set()
        q = deque()

        # Üst satırdan başla
        for c in range(GRID_COLS):
            if self.grid[c][0] is not None:
                q.append((c, 0))
                visited.add((c, 0))

        while q:
            c, r = q.popleft()
            for c2, r2 in neighbors(c, r):
                if (c2, r2) in visited:
                    continue
                b = self.grid[c2][r2]
                if b is not None:
                    visited.add((c2, r2))
                    q.append((c2, r2))

        # Havada kalanları düşür
        removed = 0
        for c in range(GRID_COLS):
            for r in range(GRID_ROWS):
                if self.grid[c][r] is not None and (c, r) not in visited:
                    b = self.grid[c][r]
                    start_y = b.y + self.drop_anim_offset
                    
                    if b.is_coin:
                        self.coins += 1
                        self.coin_collect_anims.append({
                            "x": b.x,
                            "y": start_y,
                            "target_x": WIDTH - 80,
                            "target_y": 10,
                            "life": 30,
                            "progress": 0,
                        })
                        self.create_particles(b.x, start_y, COIN_COLOR, 12)
                    else:
                        self.fall_animations.append({
                            "x": b.x,
                            "y": start_y,
                            "color": b.color,
                            "vy": random.uniform(1, 3),
                            "vx": random.uniform(-2, 2),
                            "rotation": random.uniform(-0.2, 0.2),
                            "life": 80,
                        })
                        self.create_particles(b.x, start_y, b.color, 5)
                    
                    self.grid[c][r] = None
                    removed += 1

        if removed > 0:
            self.score += removed * 5

    def drop_rows(self):
        """Tüm grid'i bir satır aşağıya kaydır"""
        # Aşağıya kaydır
        for c in range(GRID_COLS):
            for r in range(GRID_ROWS - 1, 0, -1):
                self.grid[c][r] = self.grid[c][r - 1]
                if self.grid[c][r] is not None:
                    self.grid[c][r].col = c
                    self.grid[c][r].row = r
                    self.grid[c][r].x, self.grid[c][r].y = grid_to_pixel(c, r)

            # En üst satıra yeni balon - hexagonal grid kuralına göre
            # Tek satırlarda son sütun boş kalmalı
            if c < GRID_COLS - 1 or (0 % 2 == 0):
                self.grid[c][0] = self.spawn_grid_bubble(c, 0)
            else:
                self.grid[c][0] = None

        # Smooth animasyon
        self.drop_anim_active = True
        self.drop_anim_offset = -(BUBBLE_DIAMETER * 0.866)

    def collision(self):
        """Geliştirilmiş çarpışma tespiti"""
        if self.current is None:
            return False

        # Tavana çarpma - animasyon offset dahil
        effective_ceiling = 40 + (self.drop_anim_offset if self.drop_anim_active else 0)
        if self.current.y - BUBBLE_RADIUS <= effective_ceiling:
            return True

        # Diğer balonlarla çarpışma
        for c in range(GRID_COLS):
            for r in range(GRID_ROWS):
                b = self.grid[c][r]
                if b is not None:
                    d = dist(self.current.x, self.current.y, b.x, b.y + self.drop_anim_offset)
                    if d <= BUBBLE_DIAMETER - 4:
                        return True
        return False

    def game_over(self):
        """Balonlar nişangaha yaklaşırsa oyun biter - animasyon bağımsız"""
        danger_line = SHOOTER_Y - 50
        
        # Gerçek pozisyonları kontrol et (animasyon tamamlandıktan sonra)
        if self.drop_anim_active:
            return False  # Animasyon sırasında kontrol etme
        
        for c in range(GRID_COLS):
            for r in range(GRID_ROWS):
                b = self.grid[c][r]
                if b is not None:
                    if b.y + BUBBLE_RADIUS >= danger_line:
                        return True
        return False

    def load_highscores(self):
        if not os.path.exists(HIGHSCORE_FILE):
            return []
        scores = []
        try:
            with open(HIGHSCORE_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    parts = line.split("|")
                    if len(parts) != 2:
                        continue
                    name, sc = parts
                    try:
                        sc = int(sc)
                        scores.append((name, sc))
                    except ValueError:
                        continue
        except Exception:
            pass
        return scores

    def save_highscore(self, name, score):
        try:
            with open(HIGHSCORE_FILE, "a", encoding="utf-8") as f:
                f.write(f"{name}|{score}\n")
        except Exception:
            pass

    def ask_player_name(self):
        """Oyun sonu isim girişi"""
        name = ""
        entering = True

        while entering:
            self.clock.tick(FPS)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_RETURN:
                        entering = False
                    elif e.key == pygame.K_ESCAPE:
                        return "PLAYER"
                    elif e.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                    else:
                        if len(name) < 12 and e.unicode.isprintable():
                            name += e.unicode

            self.screen.fill(BG_COLOR)
            
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(180)
            self.screen.blit(overlay, (0, 0))

            title = self.big_font.render("GAME OVER", True, (255, 100, 100))
            self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 150))
            
            score_text = self.font.render(f"Final Score: {self.score}", True, (100, 255, 100))
            self.screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 220))

            prompt = self.font.render("Enter Your Name:", True, TEXT_COLOR)
            self.screen.blit(prompt, (WIDTH // 2 - prompt.get_width() // 2, 300))
            
            name_box = pygame.Rect(WIDTH // 2 - 120, 350, 240, 40)
            pygame.draw.rect(self.screen, (60, 60, 80), name_box, border_radius=8)
            pygame.draw.rect(self.screen, (120, 120, 150), name_box, 2, border_radius=8)
            
            name_surf = self.font.render(name + "|", True, TEXT_COLOR)
            self.screen.blit(name_surf, (name_box.x + 10, name_box.y + 8))
            
            info = self.font.render("Press ENTER to continue", True, (180, 180, 180))
            self.screen.blit(info, (WIDTH // 2 - info.get_width() // 2, 450))

            pygame.display.flip()

        return name or "PLAYER"

    def show_highscores(self):
        """En yüksek skorları göster"""
        scores = self.load_highscores()
        scores.sort(key=lambda x: x[1], reverse=True)
        top = scores[:10]

        waiting = True
        while waiting:
            self.clock.tick(FPS)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN or e.type == pygame.MOUSEBUTTONDOWN:
                    waiting = False

            self.screen.fill(BG_COLOR)
            
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(200)
            self.screen.blit(overlay, (0, 0))

            title = self.big_font.render("HIGH SCORES", True, (255, 215, 0))
            self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))

            y = 180
            if top:
                for i, (name, sc) in enumerate(top, start=1):
                    color = (255, 215, 0) if i == 1 else (200, 200, 200) if i <= 3 else TEXT_COLOR
                    line = self.font.render(f"{i}. {name:12} {sc:6}", True, color)
                    self.screen.blit(line, (WIDTH // 2 - line.get_width() // 2, y))
                    y += 40
            else:
                no_score = self.font.render("No scores yet!", True, TEXT_COLOR)
                self.screen.blit(no_score, (WIDTH // 2 - no_score.get_width() // 2, y))

            info = self.font.render("Press any key to continue", True, (150, 150, 150))
            self.screen.blit(info, (WIDTH // 2 - info.get_width() // 2, HEIGHT - 80))

            pygame.display.flip()

    def offer_continue(self):
        """5 coin varsa devam et seçeneği sun"""
        if self.coins < COINS_FOR_CONTINUE:
            return False
        
        waiting = True
        result = False
        
        btn_w, btn_h = 200, 50
        btn_yes = pygame.Rect(WIDTH // 2 - btn_w - 10, HEIGHT // 2 + 80, btn_w, btn_h)
        btn_no = pygame.Rect(WIDTH // 2 + 10, HEIGHT // 2 + 80, btn_w, btn_h)
        
        while waiting:
            self.clock.tick(FPS)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_y:
                        result = True
                        waiting = False
                    elif e.key == pygame.K_n or e.key == pygame.K_ESCAPE:
                        result = False
                        waiting = False
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    mx, my = e.pos
                    if btn_yes.collidepoint(mx, my):
                        result = True
                        waiting = False
                    elif btn_no.collidepoint(mx, my):
                        result = False
                        waiting = False
            
            self.screen.fill(BG_COLOR)
            
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(200)
            self.screen.blit(overlay, (0, 0))
            
            title = self.big_font.render("Continue?", True, (255, 215, 0))
            self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 80))
            
            msg = self.font.render(f"Use {COINS_FOR_CONTINUE} coins to continue?", True, TEXT_COLOR)
            self.screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 20))
            
            coin_text = self.font.render(f"You have: {self.coins} coins", True, COIN_COLOR)
            self.screen.blit(coin_text, (WIDTH // 2 - coin_text.get_width() // 2, HEIGHT // 2 + 20))
            
            def draw_button(rect, text, color):
                pygame.draw.rect(self.screen, color, rect, border_radius=10)
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2, border_radius=10)
                label = self.font.render(text, True, TEXT_COLOR)
                self.screen.blit(label, (rect.centerx - label.get_width() // 2, 
                                        rect.centery - label.get_height() // 2))
            
            draw_button(btn_yes, "YES (Y)", (50, 150, 50))
            draw_button(btn_no, "NO (N)", (150, 50, 50))
            
            pygame.display.flip()
        
        if result:
            self.coins -= COINS_FOR_CONTINUE
            for _ in range(3):
                self.remove_bottom_row()
        
        return result

    def remove_bottom_row(self):
        """Alt satırı sil"""
        for c in range(GRID_COLS):
            for r in range(GRID_ROWS - 1):
                self.grid[c][r] = self.grid[c][r + 1]
                if self.grid[c][r] is not None:
                    self.grid[c][r].col = c
                    self.grid[c][r].row = r
                    self.grid[c][r].x, self.grid[c][r].y = grid_to_pixel(c, r)
            self.grid[c][GRID_ROWS - 1] = None

    def draw(self):
        self.screen.fill(BG_COLOR)

        danger_y = SHOOTER_Y - 50
        pygame.draw.line(self.screen, (150, 50, 50), (0, danger_y), (WIDTH, danger_y), 2)

        y_offset = self.drop_anim_offset if self.drop_anim_active else 0
        for c in range(GRID_COLS):
            for r in range(GRID_ROWS):
                if self.grid[c][r] is not None:
                    self.grid[c][r].draw(self.screen, y_offset=y_offset)

        for anim in self.pop_animations:
            progress = 1 - (anim["life"] / 20)
            current_radius = int(anim["radius"] + (anim["max_radius"] - anim["radius"]) * progress)
            alpha = int(255 * (1 - progress))
            
            circle_surf = pygame.Surface((current_radius * 2, current_radius * 2), pygame.SRCALPHA)
            color_with_alpha = (*anim["color"], alpha)
            pygame.draw.circle(circle_surf, color_with_alpha, 
                             (current_radius, current_radius), current_radius)
            self.screen.blit(circle_surf, 
                           (int(anim["x"]) - current_radius, int(anim["y"]) - current_radius))

        for anim in self.fall_animations:
            pygame.draw.circle(self.screen, anim["color"],
                             (int(anim["x"]), int(anim["y"])), BUBBLE_RADIUS)

        for p in self.particles:
            alpha = int(255 * (p["life"] / 40))
            surf = pygame.Surface((p["size"] * 2, p["size"] * 2), pygame.SRCALPHA)
            color_with_alpha = (*p["color"], alpha)
            pygame.draw.circle(surf, color_with_alpha, (p["size"], p["size"]), p["size"])
            self.screen.blit(surf, (int(p["x"]) - p["size"], int(p["y"]) - p["size"]))

        for anim in self.coin_collect_anims:
            t = anim["progress"]
            x = anim["x"] + (anim["target_x"] - anim["x"]) * t
            y = anim["y"] + (anim["target_y"] - anim["y"]) * t
            size = int(BUBBLE_RADIUS * (1 - t * 0.5))
            pygame.draw.circle(self.screen, COIN_COLOR, (int(x), int(y)), size)

        if self.current is not None:
            self.current.draw(self.screen)
        else:
            pygame.draw.circle(self.screen, self.loaded_color,
                             (self.shooter_x, SHOOTER_Y), BUBBLE_RADIUS)
            highlight = tuple(min(255, c + 80) for c in self.loaded_color)
            pygame.draw.circle(self.screen, highlight,
                             (self.shooter_x - 5, SHOOTER_Y - 5), 6)

        x1, y1 = self.shooter_x, SHOOTER_Y
        x2 = x1 + math.cos(self.angle) * 80
        y2 = y1 + math.sin(self.angle) * 80
        
        segments = 8
        for i in range(segments):
            if i % 2 == 0:
                seg_x1 = x1 + (x2 - x1) * (i / segments)
                seg_y1 = y1 + (y2 - y1) * (i / segments)
                seg_x2 = x1 + (x2 - x1) * ((i + 1) / segments)
                seg_y2 = y1 + (y2 - y1) * ((i + 1) / segments)
                pygame.draw.line(self.screen, SHOOTER_COLOR, 
                               (seg_x1, seg_y1), (seg_x2, seg_y2), 3)
        
        pygame.draw.circle(self.screen, SHOOTER_COLOR, (x1, y1), 12)
        pygame.draw.circle(self.screen, (100, 100, 100), (x1, y1), 8)

        score_surf = self.font.render(f"Score: {self.score}", True, TEXT_COLOR)
        self.screen.blit(score_surf, (10, 8))
        
        pygame.draw.circle(self.screen, COIN_COLOR, (WIDTH - 60, 20), 15)
        coin_count = self.font.render(f"x {self.coins}", True, COIN_COLOR)
        self.screen.blit(coin_count, (WIDTH - 40, 8))

        pygame.display.flip()

    def update_animations(self):
        new_pop = []
        for anim in self.pop_animations:
            anim["life"] -= 1
            if anim["life"] > 0:
                new_pop.append(anim)
        self.pop_animations = new_pop

        new_fall = []
        for anim in self.fall_animations:
            anim["y"] += anim["vy"]
            anim["x"] += anim["vx"]
            anim["vy"] += 0.3
            anim["life"] -= 1
            if anim["life"] > 0 and anim["y"] < HEIGHT + 50:
                new_fall.append(anim)
        self.fall_animations = new_fall

        new_particles = []
        for p in self.particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += 0.2
            p["life"] -= 1
            if p["life"] > 0:
                new_particles.append(p)
        self.particles = new_particles

        new_coin = []
        for anim in self.coin_collect_anims:
            anim["progress"] += 0.05
            anim["life"] -= 1
            if anim["life"] > 0 and anim["progress"] < 1:
                new_coin.append(anim)
        self.coin_collect_anims = new_coin

    def update(self):
        if self.drop_anim_active:
            self.drop_anim_offset += DROP_ANIM_SPEED
            if self.drop_anim_offset >= 0:
                self.drop_anim_offset = 0
                self.drop_anim_active = False

        if self.current is not None:
            self.current.update()
            if self.collision():
                self.current.x -= self.current.vx
                self.current.y -= self.current.vy
                self.place_current()

        self.update_animations()

        if not self.game_over_flag and self.game_over():
            self.game_over_flag = True

    def game_over_menu(self):
        if self.coins >= COINS_FOR_CONTINUE:
            if self.offer_continue():
                self.game_over_flag = False
                return "continue"
        
        name = self.ask_player_name()
        self.save_highscore(name, self.score)
        self.show_highscores()
        
        btn_w, btn_h = 220, 50
        center_x = WIDTH // 2
        btn_restart = pygame.Rect(center_x - btn_w // 2, HEIGHT // 2 + 20, btn_w, btn_h)
        btn_quit = pygame.Rect(center_x - btn_w // 2, HEIGHT // 2 + 90, btn_w, btn_h)

        while True:
            self.clock.tick(FPS)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_r:
                        return "restart"
                    if e.key == pygame.K_q or e.key == pygame.K_ESCAPE:
                        return "quit"
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    mx, my = e.pos
                    if btn_restart.collidepoint(mx, my):
                        return "restart"
                    if btn_quit.collidepoint(mx, my):
                        return "quit"

            self.screen.fill(BG_COLOR)
            
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(180)
            self.screen.blit(overlay, (0, 0))

            title = self.big_font.render("GAME OVER", True, (255, 100, 100))
            self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 100))

            score_text = self.font.render(f"Final Score: {self.score}", True, TEXT_COLOR)
            self.screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 40))

            def draw_button(rect, text, color=(120, 120, 120)):
                pygame.draw.rect(self.screen, color, rect, border_radius=10)
                pygame.draw.rect(self.screen, (200, 200, 200), rect, 2, border_radius=10)
                label = self.font.render(text, True, TEXT_COLOR)
                self.screen.blit(label, (rect.centerx - label.get_width() // 2,
                                        rect.centery - label.get_height() // 2))

            draw_button(btn_restart, "Restart (R)", (50, 120, 50))
            draw_button(btn_quit, "Quit (Q)", (120, 50, 50))

            pygame.display.flip()

    def show_main_menu(self):
        """Oyun başlangıç menüsü"""
        btn_w, btn_h = 250, 60
        center_x = WIDTH // 2
        
        btn_start = pygame.Rect(center_x - btn_w // 2, HEIGHT // 2 - 40, btn_w, btn_h)
        btn_scores = pygame.Rect(center_x - btn_w // 2, HEIGHT // 2 + 40, btn_w, btn_h)
        btn_quit = pygame.Rect(center_x - btn_w // 2, HEIGHT // 2 + 120, btn_w, btn_h)
        
        bubble_float = []
        for _ in range(15):
            bubble_float.append({
                "x": random.randint(50, WIDTH - 50),
                "y": random.randint(-200, HEIGHT),
                "color": random.choice(COLORS),
                "speed": random.uniform(0.5, 2),
                "offset": random.uniform(0, math.pi * 2),
            })

        while True:
            self.clock.tick(FPS)
            
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_RETURN or e.key == pygame.K_SPACE:
                        return "start"
                    if e.key == pygame.K_h:
                        self.show_highscores()
                    if e.key == pygame.K_q or e.key == pygame.K_ESCAPE:
                        return "quit"
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    mx, my = e.pos
                    if btn_start.collidepoint(mx, my):
                        return "start"
                    if btn_scores.collidepoint(mx, my):
                        self.show_highscores()
                    if btn_quit.collidepoint(mx, my):
                        return "quit"
            
            self.screen.fill(BG_COLOR)
            
            for bubble in bubble_float:
                bubble["y"] += bubble["speed"]
                bubble["offset"] += 0.02
                x_wave = bubble["x"] + math.sin(bubble["offset"]) * 20
                
                if bubble["y"] > HEIGHT + 50:
                    bubble["y"] = -50
                    bubble["x"] = random.randint(50, WIDTH - 50)
                
                pygame.draw.circle(self.screen, bubble["color"], 
                                 (int(x_wave), int(bubble["y"])), BUBBLE_RADIUS)
                highlight = tuple(min(255, c + 80) for c in bubble["color"])
                pygame.draw.circle(self.screen, highlight,
                                 (int(x_wave) - 5, int(bubble["y"]) - 5), 6)
            
            title = self.big_font.render("BUBBLE SHOOTER", True, (100, 255, 255))
            title_shadow = self.big_font.render("BUBBLE SHOOTER", True, (50, 100, 100))
            self.screen.blit(title_shadow, (WIDTH // 2 - title.get_width() // 2 + 3, 103))
            self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))
            
            subtitle = self.font.render("Arcade Edition", True, (150, 150, 150))
            self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 170))
            
            def draw_menu_button(rect, text, color, hover_color=(150, 150, 180)):
                mx, my = pygame.mouse.get_pos()
                is_hover = rect.collidepoint(mx, my)
                
                btn_color = hover_color if is_hover else color
                pygame.draw.rect(self.screen, btn_color, rect, border_radius=15)
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 3, border_radius=15)
                
                label = self.font.render(text, True, TEXT_COLOR)
                self.screen.blit(label, (rect.centerx - label.get_width() // 2,
                                        rect.centery - label.get_height() // 2))
            
            draw_menu_button(btn_start, "START GAME", (50, 150, 50), (70, 180, 70))
            draw_menu_button(btn_scores, "HIGH SCORES (H)", (50, 100, 150), (70, 130, 180))
            draw_menu_button(btn_quit, "QUIT (Q)", (150, 50, 50), (180, 70, 70))
            
            controls = [
                "Controls:",
                "← → Arrow Keys - Aim",
                "SPACE - Shoot",
                "Collect coins ($) for continues!",
            ]
            
            y = HEIGHT - 160
            for line in controls:
                text = self.font.render(line, True, (180, 180, 180))
                self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, y))
                y += 30
            
            pygame.display.flip()

    def run(self):
        while True:
            while not self.game_over_flag:
                self.clock.tick(FPS)

                for e in pygame.event.get():
                    if e.type == pygame.QUIT:
                        return "quit"
                    elif e.type == pygame.KEYDOWN:
                        if e.key == pygame.K_SPACE:
                            self.shoot()

                keys = pygame.key.get_pressed()
                if keys[pygame.K_LEFT]:
                    self.angle -= ANGLE_STEP
                if keys[pygame.K_RIGHT]:
                    self.angle += ANGLE_STEP

                self.angle = max(MIN_ANGLE, min(MAX_ANGLE, self.angle))

                self.update()
                self.draw()

            choice = self.game_over_menu()
            if choice == "continue":
                continue
            return choice


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Bubble Shooter - Arcade Edition")

    while True:
        game = Game(screen)
        
        menu_choice = game.show_main_menu()
        
        if menu_choice == "quit":
            break
        elif menu_choice == "start":
            result = game.run()
            if result == "quit":
                break

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()