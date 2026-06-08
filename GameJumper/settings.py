# Settings for Mario Jumper

# Screen / Window settings
SCREEN_WIDTH = 480
SCREEN_HEIGHT = 700
FPS = 60
TITLE = "Super Mario Jumper"

# Physics Settings
GRAVITY = 0.7
PLAYER_ACCEL = 1.0       # Horizontal acceleration
PLAYER_FRICTION = -0.15   # Horizontal friction (air resistance)
JUMP_STRENGTH = -17       # Velocity when jumping off a normal platform
SPRING_JUMP_STRENGTH = -28  # Velocity when hitting a spring
ROCKET_FLY_DURATION = 180  # Number of frames (3 seconds at 60fps) Mario flies
ROCKET_SPEED = -14        # Flying upward speed

# Game Balance
PLATFORM_SPAWN_INTERVAL = 80 # Vertical spacing between platforms
INITIAL_PLATFORM_COUNT = 8

# Colors (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
BLUE = (50, 100, 255)
GREEN = (50, 200, 50)
YELLOW = (255, 220, 0)
ORANGE = (255, 120, 0)
PURPLE = (150, 50, 250)
GOLD = (255, 215, 0)
DARK_SKY = (10, 10, 30)

# Sky gradient levels based on altitude (score)
# (score_threshold, start_color, end_color)
SKY_GRADIENTS = [
    (0, (135, 206, 235), (255, 253, 208)),     # Sunny sky to warm cream (0 - 10k)
    (10000, (255, 140, 0), (255, 223, 0)),     # Sunset Orange to Yellow (10k - 25k)
    (25000, (75, 0, 130), (255, 105, 180)),     # Indigo to Pink Sunset (25k - 50k)
    (50000, (25, 25, 112), (75, 0, 130)),       # Midnight Blue to Purple (50k - 80k)
    (80000, (5, 5, 15), (15, 15, 30))           # Deep Space Black with Stars (80k+)
]

# File names
HS_FILE = "highscore.txt"
