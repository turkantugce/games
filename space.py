import pygame
import random
import sys
import json
import os

# Pygame'i başlat
pygame.init()

# Sabitler
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Renkler
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
DARK_GREEN = (0, 180, 0)

# Ekran oluştur
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Space Invaders")
clock = pygame.time.Clock()

# Font
try:
    font = pygame.font.SysFont('couriernew', 36)
    small_font = pygame.font.SysFont('couriernew', 24)
    large_font = pygame.font.SysFont('couriernew', 72)
except:
    font = pygame.font.Font(None, 36)
    small_font = pygame.font.Font(None, 24)
    large_font = pygame.font.Font(None, 72)

# High score dosyası
HIGHSCORE_FILE = "highscore.json"

def load_highscore():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, 'r') as f:
                data = json.load(f)
                return data.get('highscore', 0)
        except:
            return 0
    return 0

def save_highscore(score):
    with open(HIGHSCORE_FILE, 'w') as f:
        json.dump({'highscore': score}, f)

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        
    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        
        text_surface = font.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
        
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

class Player:
    def __init__(self):
        self.width = 40
        self.height = 30
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - 70
        self.speed = 5
        self.shoot_cooldown = 0
        self.hit_animation = 0
        
    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed
            
    def draw(self, screen):
        color = RED if self.hit_animation > 0 else GREEN
        pygame.draw.rect(screen, color, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, color, (self.x + 15, self.y - 10, 10, 10))
        
        if self.hit_animation > 0:
            self.hit_animation -= 1
        
    def can_shoot(self):
        return self.shoot_cooldown == 0
        
    def update_cooldown(self):
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
            
    def hit(self):
        self.hit_animation = 30

class Alien:
    def __init__(self, x, y, row, col):
        self.width = 32
        self.height = 24
        self.x = x
        self.y = y
        self.row = row
        self.col = col
        self.alive = True
        
    def draw(self, screen, frame):
        if not self.alive:
            return
            
        if frame % 2 == 0:
            pygame.draw.rect(screen, GREEN, (self.x + 8, self.y, 16, 8))
            pygame.draw.rect(screen, GREEN, (self.x + 4, self.y + 8, 24, 8))
            pygame.draw.rect(screen, GREEN, (self.x, self.y + 16, 32, 8))
            pygame.draw.rect(screen, GREEN, (self.x, self.y + 24, 8, 4))
            pygame.draw.rect(screen, GREEN, (self.x + 24, self.y + 24, 8, 4))
        else:
            pygame.draw.rect(screen, GREEN, (self.x + 8, self.y, 16, 8))
            pygame.draw.rect(screen, GREEN, (self.x + 4, self.y + 8, 24, 8))
            pygame.draw.rect(screen, GREEN, (self.x, self.y + 16, 32, 8))
            pygame.draw.rect(screen, GREEN, (self.x + 4, self.y + 24, 4, 4))
            pygame.draw.rect(screen, GREEN, (self.x + 24, self.y + 24, 4, 4))

class Bullet:
    def __init__(self, x, y, speed):
        self.x = x
        self.y = y
        self.width = 3
        self.height = 12
        self.speed = speed
        
    def move(self):
        self.y += self.speed
        
    def draw(self, screen):
        pygame.draw.rect(screen, WHITE, (self.x, self.y, self.width, self.height))
        
    def is_off_screen(self):
        return self.y < 0 or self.y > SCREEN_HEIGHT

class Game:
    def __init__(self, current_highscore=None):
        self.player = Player()
        self.aliens = []
        self.bullets = []
        self.alien_bullets = []
        self.score = 0
        self.lives = 3
        if current_highscore is not None:
            self.highscore = current_highscore
        else:
            self.highscore = load_highscore()
        self.alien_speed = 0.5
        self.alien_direction = 1
        self.move_counter = 0
        self.move_interval = 30
        self.frame_count = 0
        self.game_over = False
        self.level_complete = False
        self.paused = False
        self.combo = 0
        self.max_combo = 0
        self.last_shot_hit = False
        self.restart_button = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 100, 200, 50, "RESTART", DARK_GREEN, GREEN)
        self.next_level_button = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 100, 200, 50, "NEXT LEVEL", DARK_GREEN, GREEN)
        self.pause_button = Button(SCREEN_WIDTH // 2 - 60, 10, 120, 40, "PAUSE", DARK_GREEN, GREEN)
        self.resume_button = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 50, 200, 50, "RESUME", DARK_GREEN, GREEN)
        self.create_aliens()
        
    def create_aliens(self):
        self.aliens = []
        rows = 4
        cols = 11
        for row in range(rows):
            for col in range(cols):
                x = col * 42 + 60
                y = row * 39 + 100  # Yukarıdan biraz boşluk bırak
                self.aliens.append(Alien(x, y, row, col))
                
    def get_bottom_alien_in_column(self, col):
        bottom_alien = None
        max_row = -1
        for alien in self.aliens:
            if alien.col == col and alien.alive and alien.row > max_row:
                bottom_alien = alien
                max_row = alien.row
        return bottom_alien
        
    def check_collision(self, rect1_x, rect1_y, rect1_w, rect1_h, rect2_x, rect2_y, rect2_w, rect2_h):
        return (rect1_x < rect2_x + rect2_w and
                rect1_x + rect1_w > rect2_x and
                rect1_y < rect2_y + rect2_h and
                rect1_y + rect1_h > rect2_y)
                
    def update(self):
        if self.game_over or self.level_complete or self.paused:
            return
            
        self.frame_count += 1
        keys = pygame.key.get_pressed()
        
        self.player.move(keys)
        self.player.update_cooldown()
        
        if keys[pygame.K_SPACE] and self.player.can_shoot() and len(self.bullets) < 1:
            bullet = Bullet(self.player.x + self.player.width // 2 - 1, self.player.y, -8)
            self.bullets.append(bullet)
            self.player.shoot_cooldown = 15
            if not self.last_shot_hit:
                self.combo = 0
            
        for bullet in self.bullets[:]:
            bullet.move()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
                self.combo = 0
                self.last_shot_hit = False
                
        for bullet in self.alien_bullets[:]:
            bullet.move()
            if bullet.is_off_screen():
                self.alien_bullets.remove(bullet)
                continue
                
            if self.check_collision(bullet.x, bullet.y, bullet.width, bullet.height,
                                   self.player.x, self.player.y, self.player.width, self.player.height):
                self.alien_bullets.remove(bullet)
                self.player.hit()
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                    if self.score > self.highscore:
                        self.highscore = self.score
                        save_highscore(self.highscore)
                    
        self.move_counter += 1
        if self.move_counter >= self.move_interval:
            self.move_counter = 0
            
            alive_aliens = [a for a in self.aliens if a.alive]
            
            if not alive_aliens:
                return
            
            hit_edge = False
            if self.alien_direction == 1:
                for alien in alive_aliens:
                    if alien.x + alien.width >= SCREEN_WIDTH - 10:
                        hit_edge = True
                        break
            else:
                for alien in alive_aliens:
                    if alien.x <= 10:
                        hit_edge = True
                        break
                    
            if hit_edge:
                for alien in self.aliens:
                    if alien.alive:
                        alien.y += 40
                self.alien_direction *= -1
            else:
                for alien in self.aliens:
                    if alien.alive:
                        alien.x += 8 * self.alien_direction
                        
        if self.frame_count % 60 == 0:
            for col in range(11):
                bottom_alien = self.get_bottom_alien_in_column(col)
                if bottom_alien and random.random() < 0.3:
                    bullet = Bullet(bottom_alien.x + bottom_alien.width // 2 - 1,
                                  bottom_alien.y + bottom_alien.height, 4)
                    self.alien_bullets.append(bullet)
                    
        self.last_shot_hit = False
        for bullet in self.bullets[:]:
            hit = False
            for alien in self.aliens:
                if not alien.alive:
                    continue
                if self.check_collision(bullet.x, bullet.y, bullet.width, bullet.height,
                                      alien.x, alien.y, alien.width, alien.height):
                    alien.alive = False
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    
                    self.combo += 1
                    if self.combo > self.max_combo:
                        self.max_combo = self.combo
                    
                    base_points = 10
                    combo_bonus = (self.combo - 1) * 5
                    points = base_points + combo_bonus
                    self.score += points
                    
                    if self.score > self.highscore:
                        self.highscore = self.score
                    
                    self.last_shot_hit = True
                    hit = True
                    break
            if hit:
                break
                    
        alive_count = sum(1 for alien in self.aliens if alien.alive)
        if alive_count == 0:
            self.level_complete = True
            if self.score > self.highscore:
                self.highscore = self.score
                save_highscore(self.highscore)
            
        for alien in self.aliens:
            if alien.alive and alien.y + alien.height >= self.player.y:
                self.game_over = True
                if self.score > self.highscore:
                    self.highscore = self.score
                    save_highscore(self.highscore)
                    
    def next_level(self):
        self.alien_speed += 0.3
        self.move_interval = max(10, self.move_interval - 3)
        self.level_complete = False
        self.bullets = []
        self.alien_bullets = []
        self.combo = 0
        self.last_shot_hit = False
        self.player.x = SCREEN_WIDTH // 2 - self.player.width // 2
        self.create_aliens()
        
    def draw(self):
        screen.fill(BLACK)
        
        for i in range(50):
            x = (i * 137) % SCREEN_WIDTH
            y = (i * 193) % SCREEN_HEIGHT
            pygame.draw.rect(screen, WHITE, (x, y, 1, 1))
        
        # Pause butonu (en üstte)
        if not self.game_over and not self.level_complete:
            self.pause_button.draw(screen)
            
        # Skor ve bilgiler
        score_text = font.render(f"SCORE: {self.score}", True, WHITE)
        screen.blit(score_text, (20, 60))
        
        if self.combo > 1:
            combo_text = small_font.render(f"COMBO x{self.combo}!", True, GREEN)
            screen.blit(combo_text, (20, 100))
        
        highscore_text = small_font.render(f"HIGH: {self.highscore}", True, GREEN)
        screen.blit(highscore_text, (SCREEN_WIDTH - 150, 65))
        
        lives_text = small_font.render("LIVES:", True, WHITE)
        screen.blit(lives_text, (SCREEN_WIDTH - 150, 20))
        for i in range(self.lives):
            x = SCREEN_WIDTH - 60 + i * 20
            y = 20
            pygame.draw.rect(screen, GREEN, (x + 3, y, 4, 4))
            pygame.draw.rect(screen, GREEN, (x + 1, y + 4, 8, 4))
            pygame.draw.rect(screen, GREEN, (x, y + 8, 10, 2))
            
        self.player.draw(screen)
        
        anim_frame = self.frame_count // 30
        for alien in self.aliens:
            alien.draw(screen, anim_frame)
            
        for bullet in self.bullets:
            bullet.draw(screen)
        for bullet in self.alien_bullets:
            bullet.draw(screen)
            
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = large_font.render("GAME OVER", True, RED)
            game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
            screen.blit(game_over_text, game_over_rect)
            
            score_text = font.render(f"FINAL SCORE: {self.score}", True, WHITE)
            score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10))
            screen.blit(score_text, score_rect)
            
            if self.max_combo > 1:
                combo_text = small_font.render(f"MAX COMBO: x{self.max_combo}", True, GREEN)
                combo_rect = combo_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
                screen.blit(combo_text, combo_rect)
            
            if self.score == self.highscore and self.score > 0:
                new_record = font.render("NEW HIGH SCORE!", True, GREEN)
                record_rect = new_record.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120))
                screen.blit(new_record, record_rect)
            
            self.restart_button.draw(screen)
            
        if self.level_complete:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            congrats_text = large_font.render("LEVEL CLEAR!", True, GREEN)
            congrats_rect = congrats_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
            screen.blit(congrats_text, congrats_rect)
            
            score_text = font.render(f"SCORE: {self.score}", True, WHITE)
            score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10))
            screen.blit(score_text, score_rect)
            
            if self.max_combo > 1:
                combo_text = small_font.render(f"MAX COMBO: x{self.max_combo}", True, GREEN)
                combo_rect = combo_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
                screen.blit(combo_text, combo_rect)
            
            if self.score == self.highscore and self.score > 0:
                new_record = font.render("NEW HIGH SCORE!", True, GREEN)
                record_rect = new_record.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120))
                screen.blit(new_record, record_rect)
            
            self.next_level_button.draw(screen)
            
        if self.paused:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            paused_text = large_font.render("PAUSED", True, WHITE)
            paused_rect = paused_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            screen.blit(paused_text, paused_rect)
            
            self.resume_button.draw(screen)

def main():
    game = Game()
    running = True
    current_highscore = game.highscore
    
    while running:
        clock.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p and not game.game_over and not game.level_complete:
                    game.paused = not game.paused
            if event.type == pygame.MOUSEBUTTONDOWN:
                if game.game_over and game.restart_button.is_clicked(mouse_pos):
                    if game.score > current_highscore:
                        current_highscore = game.score
                    game = Game(current_highscore=current_highscore)
                elif game.level_complete and game.next_level_button.is_clicked(mouse_pos):
                    game.next_level()
                elif game.paused and game.resume_button.is_clicked(mouse_pos):
                    game.paused = False
                elif not game.game_over and not game.level_complete and not game.paused:
                    if game.pause_button.is_clicked(mouse_pos):
                        game.paused = True
            if event.type == pygame.MOUSEMOTION:
                if game.game_over:
                    game.restart_button.check_hover(mouse_pos)
                elif game.level_complete:
                    game.next_level_button.check_hover(mouse_pos)
                elif game.paused:
                    game.resume_button.check_hover(mouse_pos)
                else:
                    game.pause_button.check_hover(mouse_pos)
                        
        if not game.game_over and not game.level_complete and not game.paused:
            game.update()
        game.draw()
        
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()