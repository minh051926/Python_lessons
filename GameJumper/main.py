import os
import sys
import random
import math
import pygame

from settings import *
import assets
from sprites import Player, Platform, Item, Enemy

class Particle:
    def __init__(self, x, y, vx, vy, color, radius, decay, gravity=0.08):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.radius = radius
        self.decay = decay
        self.gravity = gravity
        self.active = True
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.radius -= self.decay
        if self.radius <= 0.5:
            self.active = False
            
    def draw(self, surface):
        if self.radius > 0:
            # Safe conversion to integer for coordinates and radius
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.radius))


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.font_name = pygame.font.match_font('arial')
        self.load_data()
        
        # Initialize procedural sounds
        assets.init_sounds()
        
        # State machine
        self.state = "START" # "START", "PLAYING", "GAMEOVER"
        
        # Parallax Stars for high altitude
        self.stars = []
        for _ in range(40):
            self.stars.append({
                "x": random.randint(0, SCREEN_WIDTH),
                "y": random.randint(0, SCREEN_HEIGHT),
                "size": random.uniform(1.0, 2.5),
                "speed": random.uniform(0.1, 0.3)
            })
            
        # Particles list
        self.particles = []
        
    def load_data(self):
        self.dir = os.path.dirname(os.path.abspath(__file__))
        try:
            with open(os.path.join(self.dir, HS_FILE), 'r') as f:
                self.highscore = int(f.read())
        except Exception:
            self.highscore = 0
            
    def save_data(self):
        try:
            with open(os.path.join(self.dir, HS_FILE), 'w') as f:
                f.write(str(self.highscore))
        except Exception as e:
            print(f"Error saving highscore: {e}")
            
    def new(self):
        # Reset game variables
        self.score = 0
        self.camera_y = 0
        
        # Sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.particles = []
        
        # Create Player
        self.player = Player(self)
        self.all_sprites.add(self.player)
        
        # Create starting platforms
        # 1. Base platform right under player
        p_base = Platform(SCREEN_WIDTH // 2 - 45, SCREEN_HEIGHT - 60, width=90, height=20, type="normal")
        self.platforms.add(p_base)
        self.all_sprites.add(p_base)
        
        # 2. Fill the rest of the screen with initial random platforms
        for i in range(INITIAL_PLATFORM_COUNT):
            y = SCREEN_HEIGHT - 120 - (i * PLATFORM_SPAWN_INTERVAL)
            self.spawn_platform_at(y)
            
        # Run main loop
        self.state = "PLAYING"
        
    def spawn_platform_at(self, y):
        """Spawns a platform based on current score (height difficulty)."""
        width = 85
        # Decrease platform width as player gets higher (harder)
        if self.score > 20000:
            width = 75
        if self.score > 50000:
            width = 65
            
        # Determine platform type probability
        rand = random.random()
        p_type = "normal"
        
        if self.score > 3000:
            if rand < 0.25:
                p_type = "moving"
            elif rand < 0.35:
                p_type = "breaking"
        elif self.score > 1000:
            if rand < 0.15:
                p_type = "moving"
                
        # Make sure breaking platform doesn't spawn right next to another breaking platform
        x = random.randint(0, SCREEN_WIDTH - width)
        plat = Platform(x, y, width=width, height=18, type=p_type)
        self.platforms.add(plat)
        self.all_sprites.add(plat)
        
        # Spawn items on platforms (but never on breaking platforms)
        if p_type != "breaking":
            item_rand = random.random()
            if self.score > 15000:
                # Less items, more monsters
                coin_chance = 0.08
                spring_chance = 0.04
                rocket_chance = 0.015
            else:
                coin_chance = 0.18
                spring_chance = 0.06
                rocket_chance = 0.03
                
            if item_rand < coin_chance:
                # Coin
                item = Item(plat, type="coin")
                self.items.add(item)
                self.all_sprites.add(item)
            elif item_rand < coin_chance + spring_chance:
                # Spring
                item = Item(plat, type="spring")
                self.items.add(item)
                self.all_sprites.add(item)
            elif item_rand < coin_chance + spring_chance + rocket_chance:
                # Rocket
                item = Item(plat, type="rocket")
                self.items.add(item)
                self.all_sprites.add(item)
                
        # Spawn flying enemies
        # Start spawning after score 800, or on platforms spawned higher up at the start
        if (self.score > 800 or (self.score == 0 and y < SCREEN_HEIGHT - 450)) and random.random() < 0.20:
            # Only spawn enemy if there isn't one nearby
            enemy_close = False
            for e in self.enemies:
                if abs(e.rect.y - y) < 200:
                    enemy_close = True
            if not enemy_close:
                enemy = Enemy(y - 50)
                self.enemies.add(enemy)
                self.all_sprites.add(enemy)

    # ----------------- PARTICLE SPAWN FUNCTIONS -----------------
    def spawn_dust_particles(self, pos):
        for _ in range(8):
            vx = random.uniform(-1.5, 1.5)
            vy = random.uniform(-0.5, 0.5)
            color = (220, 220, 220)
            radius = random.uniform(3, 5)
            decay = 0.1
            self.particles.append(Particle(pos[0], pos[1], vx, vy, color, radius, decay, gravity=0.05))
            
    def spawn_spark_particles(self, pos, count=12):
        for _ in range(count):
            vx = random.uniform(-3, 3)
            vy = random.uniform(-4, -1)
            color = random.choice([GOLD, YELLOW, WHITE])
            radius = random.uniform(2, 4)
            decay = 0.08
            self.particles.append(Particle(pos[0], pos[1], vx, vy, color, radius, decay, gravity=0.08))
            
    def spawn_flame_particles(self, pos):
        for _ in range(3):
            vx = random.uniform(-1, 1)
            vy = random.uniform(2, 5)  # Shoot downwards
            color = random.choice([RED, ORANGE, YELLOW])
            radius = random.uniform(4, 7)
            decay = 0.15
            self.particles.append(Particle(pos[0], pos[1], vx, vy, color, radius, decay, gravity=0.02))
            
    def spawn_coin_particles(self, pos):
        for _ in range(6):
            vx = random.uniform(-2, 2)
            vy = random.uniform(-2, 2)
            color = GOLD
            radius = random.uniform(2.5, 4)
            decay = 0.08
            self.particles.append(Particle(pos[0], pos[1], vx, vy, color, radius, decay, gravity=0))
            
    def spawn_smoke_particles(self, pos):
        for _ in range(12):
            vx = random.uniform(-2, 2)
            vy = random.uniform(-2, 2)
            color = (80, 80, 80)
            radius = random.uniform(5, 9)
            decay = 0.12
            self.particles.append(Particle(pos[0], pos[1], vx, vy, color, radius, decay, gravity=-0.02))

    # ----------------- GAME LOOP STATES -----------------
    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.events()
            
            if self.state == "PLAYING":
                self.update()
                self.draw()
            elif self.state == "START":
                self.draw_start_screen()
            elif self.state == "GAMEOVER":
                self.draw_game_over_screen()
                
        pygame.quit()
        sys.exit()
        
    def update(self):
        # Update all active sprites
        self.all_sprites.update()
        
        # Update particles
        for p in self.particles[:]:
            p.update()
            if not p.active:
                self.particles.remove(p)
                
        # Update parallax stars drift (downward scrolling feeling)
        for star in self.stars:
            star["y"] += star["speed"]
            if star["y"] > SCREEN_HEIGHT:
                star["y"] = 0
                star["x"] = random.randint(0, SCREEN_WIDTH)
                
        # 1. COLLISION CHECK: Player landing on platforms
        if self.player.vel.y > 0 and not self.player.is_flying:
            # Check collisions between player and platforms
            hits = pygame.sprite.spritecollide(self.player, self.platforms, False)
            if hits:
                # Find the platform that Mario is landing on (must land from above)
                # Ensure player's bottom feet are above the lower half of the platform
                lowest = hits[0]
                for hit in hits:
                    if hit.rect.y > lowest.rect.y:
                        lowest = hit
                        
                if self.player.pos.x + 10 > lowest.rect.left and self.player.pos.x - 10 < lowest.rect.right:
                    if self.player.pos.y < lowest.rect.centery + 10:
                        # Collision triggered!
                        if lowest.type == "breaking":
                            # Break the platform, no bounce!
                            if not lowest.broken:
                                lowest.broken = True
                                lowest.vy = -3
                                assets.get_sound("break").play()
                                self.spawn_dust_particles(lowest.rect.center)
                        else:
                            # Bounce normally
                            self.player.pos.y = lowest.rect.top
                            self.player.jump()
                            
        # 2. COLLISION CHECK: Player with items
        item_hits = pygame.sprite.spritecollide(self.player, self.items, False)
        for item in item_hits:
            if item.type == "coin":
                item.kill()
                self.score += 200
                assets.get_sound("coin").play()
                self.spawn_coin_particles(item.rect.center)
            elif item.type == "rocket":
                item.kill()
                self.player.activate_rocket()
            elif item.type == "spring":
                # Check if player lands on the spring from above
                if self.player.vel.y > 0 and self.player.pos.y < item.rect.centery + 12:
                    self.player.pos.y = item.rect.top
                    self.player.spring_jump()
                    item.trigger_spring()
                    
        # 3. COLLISION CHECK: Player with enemies
        enemy_hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
        for enemy in enemy_hits:
            if self.player.is_flying:
                # Rocket destroys enemies!
                enemy.kill()
                self.score += 500
                assets.get_sound("break").play()
                self.spawn_smoke_particles(enemy.rect.center)
            else:
                # Game Over!
                self.game_over()
                return
                
        # 4. CAMERA SCROLLING (Follow player upward)
        if self.player.rect.top <= SCREEN_HEIGHT // 3:
            # How much to scroll
            scroll_amt = SCREEN_HEIGHT // 3 - self.player.rect.top
            self.player.pos.y += scroll_amt
            
            # Scroll stars slightly for 3D parallax effect
            for star in self.stars:
                star["y"] += scroll_amt * 0.15
                if star["y"] > SCREEN_HEIGHT:
                    star["y"] = 0
                    star["x"] = random.randint(0, SCREEN_WIDTH)
                    
            # Move all sprites down
            for sprite in self.all_sprites:
                if sprite != self.player:
                    sprite.rect.y += scroll_amt
                    
            # Move active particles down
            for p in self.particles:
                p.y += scroll_amt
                
            # Increase score by distance climbed
            self.score += int(scroll_amt)
            
        # 5. GARBAGE COLLECTION & SPAWNING NEW PLATFORMS
        # Remove platforms that fall off the bottom of the screen
        for plat in self.platforms:
            if plat.rect.top > SCREEN_HEIGHT:
                plat.kill()
                
        # Spawn new platforms at top of screen to maintain density
        while len(self.platforms) < INITIAL_PLATFORM_COUNT:
            # Find the highest platform
            highest_y = SCREEN_HEIGHT
            for plat in self.platforms:
                if plat.rect.y < highest_y:
                    highest_y = plat.rect.y
            
            # Spawn spacing grows with score
            spacing = random.randint(PLATFORM_SPAWN_INTERVAL - 10, PLATFORM_SPAWN_INTERVAL + 25)
            # Cap maximum spacing to prevent impossible gaps
            spacing = min(170, spacing + int(self.score * 0.0005))
            
            new_y = highest_y - spacing
            self.spawn_platform_at(new_y)
            
        # 6. CHECK GAME OVER (Falls below screen)
        if self.player.rect.top > SCREEN_HEIGHT:
            self.game_over()
            
    def game_over(self):
        assets.get_sound("gameover").play()
        self.state = "GAMEOVER"
        # Save highscore
        if self.score > self.highscore:
            self.highscore = self.score
            self.save_data()
            
    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.KEYDOWN:
                # Global volume controls (- / +)
                if event.key == pygame.K_MINUS or event.key == pygame.K_KP_MINUS:
                    assets.set_master_volume(assets.MASTER_VOLUME - 0.1)
                    assets.get_sound("coin").play()  # Play feedback sound
                elif event.key == pygame.K_EQUALS or event.key == pygame.K_PLUS or event.key == pygame.K_KP_PLUS:
                    assets.set_master_volume(assets.MASTER_VOLUME + 0.1)
                    assets.get_sound("coin").play()  # Play feedback sound
                    
                if self.state == "START":
                    if event.key == pygame.K_SPACE:
                        self.new()
                elif self.state == "GAMEOVER":
                    if event.key == pygame.K_SPACE:
                        self.new()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "START"
                        
    def draw_sky_background(self):
        """Draws the dynamic gradient background representing altitude, plus blinking stars."""
        # Find which gradient band we are in based on score
        color_start = SKY_GRADIENTS[0][1]
        color_end = SKY_GRADIENTS[0][2]
        
        for idx in range(len(SKY_GRADIENTS) - 1):
            band_curr = SKY_GRADIENTS[idx]
            band_next = SKY_GRADIENTS[idx+1]
            if band_curr[0] <= self.score < band_next[0]:
                # Interpolate between these two bands
                t = (self.score - band_curr[0]) / (band_next[0] - band_curr[0])
                # Smooth t parameter
                t = t * t * (3 - 2 * t)
                
                color_start = tuple(int(c1 + (c2 - c1) * t) for c1, c2 in zip(band_curr[1], band_next[1]))
                color_end = tuple(int(c1 + (c2 - c1) * t) for c1, c2 in zip(band_curr[2], band_next[2]))
                break
        else:
            # Past the highest threshold, use deep space colors
            color_start = SKY_GRADIENTS[-1][1]
            color_end = SKY_GRADIENTS[-1][2]
            
        # Draw gradient
        num_steps = 30
        strip_h = SCREEN_HEIGHT // num_steps + 1
        for i in range(num_steps):
            t = i / num_steps
            r = int(color_start[0] + (color_end[0] - color_start[0]) * t)
            g = int(color_start[1] + (color_end[1] - color_start[1]) * t)
            b = int(color_start[2] + (color_end[2] - color_start[2]) * t)
            pygame.draw.rect(self.screen, (r, g, b), (0, i * (SCREEN_HEIGHT // num_steps), SCREEN_WIDTH, strip_h))
            
        # Draw parallax stars (visible in sunset, midnight, space)
        star_visibility = min(1.0, max(0.0, (self.score - 5000) / 15000)) # Fade in stars after score 5000
        if star_visibility > 0:
            for star in self.stars:
                # Add a subtle blink cycle
                blink = (math.sin(pygame.time.get_ticks() * 0.005 + star["x"]) + 1) / 2
                brightness = int(255 * star_visibility * (0.3 + 0.7 * blink))
                star_color = (brightness, brightness, brightness)
                pygame.draw.circle(self.screen, star_color, (int(star["x"]), int(star["y"])), int(star["size"]))
                
    def draw(self):
        # 1. Background
        self.draw_sky_background()
        
        # 2. Sprites
        self.all_sprites.draw(self.screen)
        
        # 3. Particles
        for p in self.particles:
            p.draw(self.screen)
            
        # 4. HUD (Score & Volume)
        self.draw_text(f"SCORE: {self.score}", 24, WHITE, 20, 15, align="left")
        
        # Volume level indicator in top-right
        vol_pct = int(assets.MASTER_VOLUME * 100)
        self.draw_text(f"AM LƯỢNG: {vol_pct}%", 14, WHITE, SCREEN_WIDTH - 20, 15, align="right")
        
        # Rocket indicator (shifted down so it does not overlap volume)
        if self.player.is_flying:
            gauge_w = 100
            gauge_h = 10
            pct = self.player.rocket_timer / ROCKET_FLY_DURATION
            # Draw frame
            pygame.draw.rect(self.screen, WHITE, (SCREEN_WIDTH - 120, 45, gauge_w, gauge_h), 2)
            # Draw bar
            pygame.draw.rect(self.screen, ORANGE, (SCREEN_WIDTH - 120, 45, int(gauge_w * pct), gauge_h))
            self.draw_text("ROCKET BOOST", 12, ORANGE, SCREEN_WIDTH - 70, 60, align="center")
            
        pygame.display.flip()
        
    def draw_text(self, text, size, color, x, y, align="center"):
        try:
            # Using standard system fonts that support Vietnamese accents on Windows
            font = pygame.font.SysFont(['segoeui', 'arial', 'tahoma', 'sans-serif'], size)
        except Exception:
            font = pygame.font.Font(None, size)
            
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        if align == "center":
            text_rect.midtop = (x, y)
        elif align == "left":
            text_rect.topleft = (x, y)
        elif align == "right":
            text_rect.topright = (x, y)
        self.screen.blit(text_surface, text_rect)
        
    def draw_start_screen(self):
        self.screen.fill(DARK_SKY)
        
        # Title "SUPER MARIO JUMPER" with nintendo colorful style
        self.draw_text("SUPER", 45, RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 - 50)
        self.draw_text("MARIO", 55, YELLOW, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + 5)
        self.draw_text("JUMPER", 45, GREEN, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + 65)
        
        # Draw bouncing Mario decoration
        anim_y = SCREEN_HEIGHT // 2 + int(math.sin(pygame.time.get_ticks() * 0.008) * 20)
        mario_idle, _ = assets.get_mario_sprites()
        self.screen.blit(mario_idle, (SCREEN_WIDTH // 2 - 24, anim_y))
        
        # Drawing platform under Mario decoration
        p_surf = pygame.Surface((90, 16), pygame.SRCALPHA)
        pygame.draw.rect(p_surf, (80, 220, 80), (0, 0, 90, 6), border_top_left_radius=6, border_top_right_radius=6)
        pygame.draw.rect(p_surf, (40, 160, 40), (0, 6, 90, 10), border_bottom_left_radius=6, border_bottom_right_radius=6)
        pygame.draw.rect(p_surf, (30, 100, 30), (0, 0, 90, 16), 2, border_radius=6)
        self.screen.blit(p_surf, (SCREEN_WIDTH // 2 - 45, SCREEN_HEIGHT // 2 + 50))
        
        # Instructions
        self.draw_text("CÁCH CHƠI:", 20, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT - 240)
        self.draw_text("Di chuyển: Mũi tên TRÁI / PHẢI hoặc phím A / D", 16, (200, 200, 200), SCREEN_WIDTH // 2, SCREEN_HEIGHT - 210)
        self.draw_text("Mario tự động nhảy khi giẫm vào bậc thang", 16, (200, 200, 200), SCREEN_WIDTH // 2, SCREEN_HEIGHT - 185)
        self.draw_text("Gặp Tên Lửa: Bay vút lên cực nhanh", 16, (255, 140, 0), SCREEN_WIDTH // 2, SCREEN_HEIGHT - 160)
        self.draw_text("Gặp Gai & Quái Vật: Hãy cẩn thận!", 16, RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT - 135)
        self.draw_text("Chỉnh âm lượng: Nhấn phím [-] / [+]", 16, (100, 200, 255), SCREEN_WIDTH // 2, SCREEN_HEIGHT - 110)
        
        # Blink press space prompt
        blink = (math.sin(pygame.time.get_ticks() * 0.01) + 1) / 2
        text_color = tuple(int(255 * blink) for _ in range(3))
        self.draw_text("Nhấn phím SPACE để bắt đầu chơi", 20, text_color, SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60)
        
        # Top High Score
        self.draw_text(f"ĐIỂM KỶ LỤC: {self.highscore}", 18, GOLD, SCREEN_WIDTH // 2, 20)
        
        pygame.display.flip()
        
    def draw_game_over_screen(self):
        # Tint overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((20, 10, 10))
        self.screen.blit(overlay, (0, 0))
        
        self.draw_text("GAME OVER", 48, RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4)
        
        # Scores
        self.draw_text(f"Điểm của bạn: {self.score}", 24, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50)
        
        if self.score >= self.highscore:
            self.draw_text("KỶ LỤC MỚI!", 28, GOLD, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        else:
            self.draw_text(f"Điểm kỷ lục: {self.highscore}", 20, GOLD, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
            
        self.draw_text("Nhấn SPACE để chơi lại", 20, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT - 200)
        self.draw_text("Nhấn ESC để về màn hình chính", 16, (180, 180, 180), SCREEN_WIDTH // 2, SCREEN_HEIGHT - 150)
        
        pygame.display.flip()

if __name__ == "__main__":
    game = Game()
    # Initial menu
    game.state = "START"
    game.run()
