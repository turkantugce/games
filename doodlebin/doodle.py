import pygame
import random
import sys

# Pygame'i başlat
pygame.init()

# Ekran boyutları
BOARD_WIDTH = 360
BOARD_HEIGHT = 576

# Renkler
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# Ekranı oluştur
screen = pygame.display.set_mode((BOARD_WIDTH, BOARD_HEIGHT))
pygame.display.set_caption("Doodle Jump")
clock = pygame.time.Clock()

# Doodler özellikleri
DOODLER_WIDTH = 46
DOODLER_HEIGHT = 46
DOODLER_X = BOARD_WIDTH // 2 - DOODLER_WIDTH // 2
DOODLER_Y = BOARD_HEIGHT * 7 // 8 - DOODLER_HEIGHT

# Fizik
INITIAL_VELOCITY_Y = -8
GRAVITY = 0.4

# Platform özellikleri
PLATFORM_WIDTH = 60
PLATFORM_HEIGHT = 18

# Düşman spawn intervali
ENEMY_SPAWN_SCORE = 2000

class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 10
        self.height = 20
        self.velocity_y = -12
        
        try:
            self.img = pygame.image.load("bullet.png")
            self.img = pygame.transform.scale(self.img, (self.width, self.height))
        except:
            self.img = None
    
    def move(self):
        self.y += self.velocity_y
    
    def draw(self, screen):
        if self.img:
            screen.blit(self.img, (self.x, self.y))
        else:
            pygame.draw.circle(screen, (255, 0, 0), (int(self.x + self.width//2), int(self.y + self.height//2)), 5)
    
    def is_off_screen(self):
        return self.y < -self.height

class Enemy:
    def __init__(self, enemy_type="monster"):
        self.type = enemy_type  # "monster" veya "ship"
        self.width = 121 if enemy_type == "ship" else 204
        self.height = 112 if enemy_type == "ship" else 204
        self.x = random.randint(0, BOARD_WIDTH - self.width)
        self.y = random.randint(-400, -200)  # Daha yüksekten başlasın
        self.velocity_x = random.choice([-2, -1, 1, 2])
        self.alive = True
        self.warning_shown = False
        
        try:
            if enemy_type == "ship":
                self.img = pygame.image.load("doodle-ship.png")
            else:
                self.img = pygame.image.load("doodle-monsta.png")
            self.img = pygame.transform.scale(self.img, (self.width, self.height))
        except:
            self.img = None
    
    def move(self):
        self.x += self.velocity_x
        
        # Ekran kenarlarında geri dön
        if self.x <= 0 or self.x + self.width >= BOARD_WIDTH:
            self.velocity_x *= -1
    
    def draw(self, screen):
        # Uyarı çizgisi - düşman ekrana girmeden önce
        if self.y < 0 and not self.warning_shown:
            # Kırmızı uyarı çizgisi
            line_y = 50
            pygame.draw.line(screen, (255, 0, 0), (self.x + self.width//2, 0), 
                           (self.x + self.width//2, line_y), 3)
            # Uyarı üçgeni
            pygame.draw.polygon(screen, (255, 0, 0), [
                (self.x + self.width//2, line_y),
                (self.x + self.width//2 - 10, line_y + 15),
                (self.x + self.width//2 + 10, line_y + 15)
            ])
        
        # Düşman görünür hale geldiğinde
        if self.y >= 0:
            self.warning_shown = True
            
        if self.img and self.y >= -self.height:
            screen.blit(self.img, (self.x, self.y))
        elif not self.img and self.y >= -self.height:
            color = (150, 150, 150) if self.type == "ship" else (255, 0, 0)
            pygame.draw.rect(screen, color, (self.x, self.y, self.width, self.height))
    
    def update_position(self, scroll_amount):
        self.y -= scroll_amount
    
    def is_off_screen(self):
        return self.y > BOARD_HEIGHT

class Doodler:
    def __init__(self):
        self.x = DOODLER_X
        self.y = DOODLER_Y
        self.width = DOODLER_WIDTH
        self.height = DOODLER_HEIGHT
        self.velocity_x = 0
        self.velocity_y = INITIAL_VELOCITY_Y
        self.facing_right = True
        
        # Resimleri yükle
        try:
            self.img_right = pygame.image.load("doodler-right.png")
            self.img_right = pygame.transform.scale(self.img_right, (DOODLER_WIDTH, DOODLER_HEIGHT))
            self.img_left = pygame.image.load("doodler-left.png")
            self.img_left = pygame.transform.scale(self.img_left, (DOODLER_WIDTH, DOODLER_HEIGHT))
            self.img = self.img_right
        except:
            self.img_right = None
            self.img_left = None
            self.img = None
    
    def move(self):
        # Yatay hareket
        self.x += self.velocity_x
        
        # Ekran kenarlarından geçiş
        if self.x > BOARD_WIDTH:
            self.x = 0
        elif self.x + self.width < 0:
            self.x = BOARD_WIDTH
        
        # Dikey hareket
        self.velocity_y += GRAVITY
        self.y += self.velocity_y
    
    def draw(self, screen):
        if self.img:
            screen.blit(self.img, (self.x, self.y))
        else:
            pygame.draw.rect(screen, (0, 255, 0), (self.x, self.y, self.width, self.height))
    
    def set_direction(self, direction):
        if direction == "right":
            self.velocity_x = 4
            self.facing_right = True
            if self.img_right:
                self.img = self.img_right
        elif direction == "left":
            self.velocity_x = -4
            self.facing_right = False
            if self.img_left:
                self.img = self.img_left
    
    def jump(self):
        self.velocity_y = INITIAL_VELOCITY_Y
    
    def shoot(self):
        # Mermiyi karakterin ortasından fırlat
        bullet_x = self.x + (self.width // 2) - 5
        bullet_y = self.y
        return Bullet(bullet_x, bullet_y)
    
    def reset(self):
        self.x = DOODLER_X
        self.y = DOODLER_Y
        self.width = DOODLER_WIDTH
        self.height = DOODLER_HEIGHT
        self.velocity_x = 0
        self.velocity_y = INITIAL_VELOCITY_Y
        self.facing_right = True
        if self.img_right:
            self.img = self.img_right

class Platform:
    def __init__(self, x, y, platform_type="normal"):
        self.x = x
        self.y = y
        self.width = PLATFORM_WIDTH
        self.height = PLATFORM_HEIGHT
        self.type = platform_type  # "normal", "broken", "brown"
        self.is_broken = False
        self.broken_timer = 0
        
        # Platform resmini yükle
        try:
            if platform_type == "broken":
                self.img = pygame.image.load("platform-broken.png")
                self.img_broked = pygame.image.load("platform-broked.png")
            elif platform_type == "brown":
                self.img = pygame.image.load("platform-brown.png")
            else:
                self.img = pygame.image.load("platform.png")
            
            self.img = pygame.transform.scale(self.img, (self.width, self.height))
            if platform_type == "broken":
                self.img_broked = pygame.transform.scale(self.img_broked, (self.width, self.height))
        except:
            self.img = None
            self.img_broked = None
    
    def draw(self, screen):
        if self.type == "broken" and self.is_broken and self.img_broked:
            screen.blit(self.img_broked, (self.x, self.y))
        elif self.img:
            screen.blit(self.img, (self.x, self.y))
        else:
            color = (139, 69, 19) if self.type == "brown" else (0, 255, 0)
            pygame.draw.rect(screen, color, (self.x, self.y, self.width, self.height))
    
    def break_platform(self):
        if self.type == "broken" and not self.is_broken:
            self.is_broken = True
            return True
        return False

class Game:
    def __init__(self):
        self.doodler = Doodler()
        self.platforms = []
        self.bullets = []
        self.enemies = []
        self.score = 0
        self.max_score = 0
        self.game_over = False
        self.paused = False
        self.font = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        self.last_enemy_score = 0
        
        # Arkaplan resmini yükle
        try:
            self.background = pygame.image.load("doodlejumpbg.png")
            self.background = pygame.transform.scale(self.background, (BOARD_WIDTH, BOARD_HEIGHT))
        except:
            self.background = None
        
        self.place_platforms()
    
    def place_platforms(self):
        self.platforms = []
        
        # Başlangıç platformu (normal)
        platform = Platform(BOARD_WIDTH // 2, BOARD_HEIGHT - 50, "normal")
        self.platforms.append(platform)
        
        # Diğer platformlar
        for i in range(1, 8):
            random_x = random.randint(0, BOARD_WIDTH * 3 // 4)
            
            # Platform türünü belirle
            rand = random.random()
            if rand < 0.1:  # %10 kırılabilir platform
                platform_type = "broken"
            elif rand < 0.25:  # %15 kahverengi platform
                platform_type = "brown"
            else:  # %75 normal platform
                platform_type = "normal"
            
            platform = Platform(random_x, BOARD_HEIGHT - 75 * i - 150, platform_type)
            self.platforms.append(platform)
    
    def new_platform(self):
        random_x = random.randint(0, BOARD_WIDTH * 3 // 4)
        
        # Platform türünü belirle
        rand = random.random()
        if rand < 0.1:  # %10 kırılabilir platform
            platform_type = "broken"
        elif rand < 0.25:  # %15 kahverengi platform
            platform_type = "brown"
        else:  # %75 normal platform
            platform_type = "normal"
        
        platform = Platform(random_x, -PLATFORM_HEIGHT, platform_type)
        self.platforms.append(platform)
    
    def spawn_enemy(self):
        # Her 2000-3000 puanda bir düşman spawn et
        if self.score - self.last_enemy_score >= random.randint(2000, 3000):
            enemy_type = random.choice(["monster", "ship"])
            enemy = Enemy(enemy_type)
            self.enemies.append(enemy)
            self.last_enemy_score = self.score
    
    def detect_collision(self, rect1_x, rect1_y, rect1_w, rect1_h, rect2_x, rect2_y, rect2_w, rect2_h):
        return (rect1_x < rect2_x + rect2_w and
                rect1_x + rect1_w > rect2_x and
                rect1_y < rect2_y + rect2_h and
                rect1_y + rect1_h > rect2_y)
    
    def update_score(self):
        points = random.randint(0, 50)
        if self.doodler.velocity_y < 0:  # Yukarı çıkarken
            self.max_score += points
            if self.score < self.max_score:
                self.score = self.max_score
        elif self.doodler.velocity_y >= 0:  # Aşağı inerken
            self.max_score -= points
    
    def update(self):
        if self.game_over or self.paused:
            return
        
        # Doodler'ı hareket ettir
        self.doodler.move()
        
        # Oyun bitti mi kontrol et
        if self.doodler.y > BOARD_HEIGHT:
            self.game_over = True
        
        # Platformları güncelle
        for platform in self.platforms:
            # Doodler yukarı çıkarken platformları aşağı kaydır
            if self.doodler.velocity_y < 0 and self.doodler.y < BOARD_HEIGHT * 3 // 4:
                platform.y -= INITIAL_VELOCITY_Y
            
            # Çarpışma kontrolü
            if (self.detect_collision(self.doodler.x, self.doodler.y, self.doodler.width, self.doodler.height,
                                     platform.x, platform.y, platform.width, platform.height) 
                and self.doodler.velocity_y >= 0):
                
                # Kırılabilir platform kontrolü
                if platform.type == "broken":
                    if not platform.is_broken:
                        self.doodler.jump()
                        platform.break_platform()
                else:
                    self.doodler.jump()
        
        # Kırılmış platformları sil
        self.platforms = [p for p in self.platforms if not (p.type == "broken" and p.is_broken and p.y > self.doodler.y + 100)]
        
        # Ekranın altından çıkan platformları sil ve yeni platform ekle
        while len(self.platforms) > 0 and self.platforms[0].y >= BOARD_HEIGHT:
            self.platforms.pop(0)
            self.new_platform()
        
        # Mermileri güncelle
        for bullet in self.bullets[:]:
            bullet.move()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
            else:
                # Mermi düşman çarpışması
                for enemy in self.enemies[:]:
                    if self.detect_collision(bullet.x, bullet.y, bullet.width, bullet.height,
                                            enemy.x, enemy.y, enemy.width, enemy.height):
                        if bullet in self.bullets:
                            self.bullets.remove(bullet)
                        if enemy in self.enemies:
                            self.enemies.remove(enemy)
                        self.score += 500  # Düşman yok etme bonusu
                        break
        
        # Düşmanları güncelle
        for enemy in self.enemies[:]:
            enemy.move()
            
            # Doodler yukarı çıkarken düşmanları da kaydır
            if self.doodler.velocity_y < 0 and self.doodler.y < BOARD_HEIGHT * 3 // 4:
                enemy.update_position(INITIAL_VELOCITY_Y)
            
            if enemy.is_off_screen():
                self.enemies.remove(enemy)
            else:
                # Düşman ile çarpışma kontrolü
                if self.detect_collision(self.doodler.x, self.doodler.y, self.doodler.width, self.doodler.height,
                                        enemy.x, enemy.y, enemy.width, enemy.height):
                    self.game_over = True
        
        # Yeni düşman spawn et
        self.spawn_enemy()
        
        # Skoru güncelle
        self.update_score()
    
    def draw(self):
        # Arkaplanı çiz
        if self.background:
            screen.blit(self.background, (0, 0))
        else:
            screen.fill((135, 206, 235))  # Açık mavi
        
        # Platformları çiz
        for platform in self.platforms:
            platform.draw(screen)
        
        # Düşmanları çiz
        for enemy in self.enemies:
            enemy.draw(screen)
        
        # Mermileri çiz
        for bullet in self.bullets:
            bullet.draw(screen)
        
        # Doodler'ı çiz
        self.doodler.draw(screen)
        
        # Skoru çiz
        score_text = self.font.render(str(self.score), True, BLACK)
        screen.blit(score_text, (10, 10))
        
        # Pause butonu (sağ üst köşe)
        pause_text = self.font.render("| |", True, BLACK)
        screen.blit(pause_text, (BOARD_WIDTH - 50, 10))
        
        # Pause ekranı
        if self.paused:
            overlay = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
            
            pause_msg = self.font.render("PAUSED", True, WHITE)
            msg_rect = pause_msg.get_rect(center=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2))
            screen.blit(pause_msg, msg_rect)
        
        # Game Over yazısı
        if self.game_over:
            game_over_text = self.font.render("Game Over", True, BLACK)
            text_rect = game_over_text.get_rect(center=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2 - 20))
            screen.blit(game_over_text, text_rect)
            
            restart_text = self.font_small.render("Press SPACE to Restart", True, BLACK)
            restart_rect = restart_text.get_rect(center=(BOARD_WIDTH // 2, BOARD_HEIGHT // 2 + 20))
            screen.blit(restart_text, restart_rect)
    
    def reset(self):
        self.doodler.reset()
        self.platforms = []
        self.bullets = []
        self.enemies = []
        self.score = 0
        self.max_score = 0
        self.game_over = False
        self.paused = False
        self.last_enemy_score = 0
        self.place_platforms()

# Ana oyun döngüsü
def main():
    game = Game()
    running = True
    keys_pressed = set()
    
    while running:
        clock.tick(60)  # 60 FPS
        
        # Olayları kontrol et
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                keys_pressed.add(event.key)
                
                if event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    game.doodler.set_direction("right")
                elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    game.doodler.set_direction("left")
                elif event.key == pygame.K_SPACE:
                    if game.game_over:
                        game.reset()
                    else:
                        # Ateş et
                        bullet = game.doodler.shoot()
                        game.bullets.append(bullet)
                elif event.key == pygame.K_UP:
                    # Ateş et (UP tuşuyla da ateş edilebilir)
                    if not game.game_over:
                        bullet = game.doodler.shoot()
                        game.bullets.append(bullet)
                elif event.key == pygame.K_p:
                    # Pause/Resume
                    game.paused = not game.paused
            
            if event.type == pygame.KEYUP:
                if event.key in keys_pressed:
                    keys_pressed.remove(event.key)
            
            # Mouse click için pause butonu
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                # Pause butonu alanı
                if BOARD_WIDTH - 50 <= mouse_x <= BOARD_WIDTH and 10 <= mouse_y <= 50:
                    game.paused = not game.paused
        
        # Oyunu güncelle
        game.update()
        
        # Ekranı çiz
        game.draw()
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()