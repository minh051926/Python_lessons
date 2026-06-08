import random
import math
import pygame
from settings import *
import assets

class Player(pygame.sprite.Sprite):
    def __init__(self, game):
        super().__init__()
        self.game = game
        
        # Load Mario images
        self.idle_image, self.jump_image = assets.get_mario_sprites()
        self.image = self.idle_image
        self.rect = self.image.get_rect()
        
        # Physics starting parameters
        self.pos = pygame.math.Vector2(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        self.vel = pygame.math.Vector2(0, 0)
        self.acc = pygame.math.Vector2(0, 0)
        
        # State parameters
        self.facing_right = True
        self.is_flying = False
        self.rocket_timer = 0
        
    def jump(self):
        # Jump only if falling down or stationary
        if self.vel.y >= 0:
            self.vel.y = JUMP_STRENGTH
            assets.get_sound("jump").play()
            self.game.spawn_dust_particles(self.rect.midbottom)
            
    def spring_jump(self):
        self.vel.y = SPRING_JUMP_STRENGTH
        assets.get_sound("jump").play()
        # Spawn massive spark particles
        self.game.spawn_spark_particles(self.rect.midbottom, count=15)
            
    def activate_rocket(self):
        self.is_flying = True
        self.rocket_timer = ROCKET_FLY_DURATION
        assets.get_sound("rocket").play()
        self.game.spawn_spark_particles(self.rect.center, count=20)
        
    def update(self):
        # Rocket power-up handling
        if self.is_flying:
            self.vel.y = ROCKET_SPEED
            self.rocket_timer -= 1
            # Spawn rocket smoke/flame particles
            self.game.spawn_flame_particles(self.rect.midbottom)
            if self.rocket_timer <= 0:
                self.is_flying = False
        else:
            # Apply normal gravity
            self.acc = pygame.math.Vector2(0, GRAVITY)
            
        # Keyboard controls (Left/Right movement)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.acc.x = -PLAYER_ACCEL
            self.facing_right = False
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.acc.x = PLAYER_ACCEL
            self.facing_right = True
        else:
            self.acc.x = 0
            
        # Apply friction
        self.acc.x += self.vel.x * PLAYER_FRICTION
        # Equations of motion
        self.vel += self.acc
        self.pos += self.vel + 0.5 * self.acc
        
        # Screen wrap-around (wrap left/right sides)
        if self.pos.x > SCREEN_WIDTH + self.rect.width / 2:
            self.pos.x = -self.rect.width / 2
        elif self.pos.x < -self.rect.width / 2:
            self.pos.x = SCREEN_WIDTH + self.rect.width / 2
            
        # Position the rect based on mid-bottom anchor to handle squash/stretch scaling correctly
        self.rect.midbottom = (self.pos.x, self.pos.y)
        
        # Update animations
        current_img = self.jump_image if self.vel.y < 0 else self.idle_image
        if not self.facing_right:
            current_img = pygame.transform.flip(current_img, True, False)
            
        self.image = current_img
            
        # Re-align rect bottom
        old_centerx = self.rect.centerx
        self.rect = self.image.get_rect()
        self.rect.midbottom = (old_centerx, self.pos.y)


class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width=90, height=20, type="normal"):
        super().__init__()
        self.type = type # "normal", "moving", "breaking"
        self.width = width
        self.height = height
        
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.vx = 0
        self.vy = 0
        self.broken = False
        self.alpha = 255
        
        if self.type == "moving":
            self.vx = random.choice([-2, -1, 1, 2])
            
        self.draw_platform()
        
    def draw_platform(self):
        self.image.fill((0, 0, 0, 0)) # Clear
        
        if self.type == "normal":
            # Grassy green style
            # Top light grass green
            pygame.draw.rect(self.image, (80, 220, 80), (0, 0, self.width, 6), border_top_left_radius=6, border_top_right_radius=6)
            # Bottom dark green/dirt
            pygame.draw.rect(self.image, (40, 160, 40), (0, 6, self.width, self.height - 6), border_bottom_left_radius=6, border_bottom_right_radius=6)
            # Draw highlight borders
            pygame.draw.rect(self.image, (30, 100, 30), (0, 0, self.width, self.height), 2, border_radius=6)
            
        elif self.type == "moving":
            # Metallic blue style
            pygame.draw.rect(self.image, (70, 130, 230), (0, 0, self.width, self.height), border_radius=6)
            # Inner stripes
            for dx in range(10, self.width - 10, 15):
                pygame.draw.line(self.image, (40, 90, 180), (dx, 4), (dx + 5, self.height - 4), 2)
            pygame.draw.rect(self.image, (20, 50, 120), (0, 0, self.width, self.height), 2, border_radius=6)
            
        elif self.type == "breaking":
            # Wooden brown cracked style
            pygame.draw.rect(self.image, (160, 82, 45), (0, 0, self.width, self.height), border_radius=4)
            # Cracks
            pygame.draw.line(self.image, (80, 40, 10), (15, 2), (25, self.height - 3), 2)
            pygame.draw.line(self.image, (80, 40, 10), (self.width - 25, 2), (self.width - 15, self.height - 2), 2)
            pygame.draw.rect(self.image, (90, 50, 15), (0, 0, self.width, self.height), 2, border_radius=4)
            
    def update(self):
        if self.type == "moving":
            self.rect.x += self.vx
            # Bounce off screen edges
            if self.rect.right > SCREEN_WIDTH or self.rect.left < 0:
                self.vx *= -1
                
        elif self.type == "breaking" and self.broken:
            # Fall and fade away
            self.rect.y += self.vy
            self.vy += GRAVITY
            self.alpha = max(0, self.alpha - 15)
            
            # Redraw with alpha
            self.draw_platform()
            # Apply alpha blending
            alpha_surf = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
            alpha_surf.fill((255, 255, 255, self.alpha))
            self.image.blit(alpha_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            
            if self.alpha <= 0 or self.rect.y > SCREEN_HEIGHT:
                self.kill()


class Item(pygame.sprite.Sprite):
    def __init__(self, platform, type="coin"):
        super().__init__()
        self.platform = platform
        self.type = type # "coin", "rocket", "spring"
        
        if self.type == "coin":
            self.frames = assets.get_coin_animation()
            self.frame_index = random.randint(0, 3)
            self.image = self.frames[self.frame_index]
            self.anim_speed = 0.15
        elif self.type == "rocket":
            self.image = assets.get_rocket_sprite(width=30)
        elif self.type == "spring":
            self.comp_image, self.ext_image = assets.get_spring_sprites(width=28)
            self.image = self.comp_image
            self.is_extended = False
            self.extend_timer = 0
            
        self.rect = self.image.get_rect()
        self.update_position()
        
    def update_position(self):
        # Anchor item to the platform top-center
        self.rect.midbottom = self.platform.rect.midtop
        
    def trigger_spring(self):
        if self.type == "spring" and not self.is_extended:
            self.image = self.ext_image
            self.is_extended = True
            self.extend_timer = 20 # Show extended for 20 frames
            # Recenter bottom anchor
            bottom_y = self.rect.bottom
            self.rect = self.image.get_rect()
            self.rect.midbottom = (self.platform.rect.centerx, bottom_y)
            
    def update(self):
        # If parent platform was destroyed, kill the item
        if not self.platform.alive():
            self.kill()
            return
            
        self.update_position()
        
        # Custom item behavior
        if self.type == "coin":
            # Rotate coin animation
            self.frame_index += self.anim_speed
            if self.frame_index >= len(self.frames):
                self.frame_index = 0
            self.image = self.frames[int(self.frame_index)]
        elif self.type == "spring" and self.is_extended:
            self.extend_timer -= 1
            if self.extend_timer <= 0:
                self.image = self.comp_image
                self.is_extended = False
                bottom_y = self.rect.bottom
                self.rect = self.image.get_rect()
                self.rect.midbottom = (self.platform.rect.centerx, bottom_y)


class Enemy(pygame.sprite.Sprite):
    def __init__(self, y):
        super().__init__()
        self.frames = assets.get_monster_sprites(width=36)
        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect()
        
        # Spawn random position on screen horizontally
        self.rect.x = random.randint(50, SCREEN_WIDTH - 100)
        self.rect.y = y
        
        self.vx = random.choice([-2, -1, 1, 2])
        self.anim_timer = 0
        
    def update(self):
        self.rect.x += self.vx
        
        # Float up/down slightly for organic movement
        self.rect.y += math.sin(pygame.time.get_ticks() * 0.005) * 0.5
        
        # Reverse and face the correct direction when hitting edges
        if self.rect.right > SCREEN_WIDTH or self.rect.left < 0:
            self.vx *= -1
            
        # Flip animation depending on movement direction
        self.image = self.frames[0] if self.vx < 0 else self.frames[1]
        
        # If the enemy goes far below screen (camera scrolled), kill it
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
