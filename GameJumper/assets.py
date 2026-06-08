import math
import array
import pygame

# Initialize sound system flag
SOUNDS_ENABLED = False
_sounds = {}
MASTER_VOLUME = 0.5  # Default master volume (50%)

BASE_VOLUMES = {
    "jump": 0.25,
    "coin": 0.15,
    "rocket": 0.30,
    "gameover": 0.30,
    "break": 0.35
}

def set_master_volume(vol):
    global MASTER_VOLUME
    MASTER_VOLUME = max(0.0, min(1.0, vol))
    for name, sound in _sounds.items():
        base_vol = BASE_VOLUMES.get(name, 0.5)
        sound.set_volume(base_vol * MASTER_VOLUME)

# ----------------- SOUND EFFECTS GENERATION -----------------
# We generate retro synth sounds dynamically to make the project zero-dependency on external audio files!
# If the audio device fails to initialize, we fallback to mock sound objects.

class MockSound:
    def play(self): pass
    def stop(self): pass
    def set_volume(self, vol): pass

def init_sounds():
    global SOUNDS_ENABLED
    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=1)
        SOUNDS_ENABLED = True
    except Exception as e:
        print(f"Warning: Audio device not found or failed to initialize: {e}. Sounds will be disabled.")
        SOUNDS_ENABLED = False

def generate_sine_wave(freq_start, freq_end, duration, volume=0.5, type="sine"):
    """Generates a sound sweep using sine wave or square wave."""
    if not SOUNDS_ENABLED:
        return MockSound()
    
    sample_rate = 22050
    num_samples = int(sample_rate * duration)
    buf = array.array('h', [0] * num_samples)
    
    for i in range(num_samples):
        t = i / sample_rate
        # Linear frequency interpolation (sweep)
        freq = freq_start + (freq_end - freq_start) * (t / duration)
        
        # Phase calculation (integral of frequency)
        # For linear sweep: phase = 2 * pi * (freq_start * t + 0.5 * slope * t^2)
        slope = (freq_end - freq_start) / duration
        phase = 2 * math.pi * (freq_start * t + 0.5 * slope * t * t)
        
        # Waveform type
        if type == "sine":
            sample = math.sin(phase)
        elif type == "square":
            sample = 1.0 if math.sin(phase) >= 0 else -1.0
        else: # triangle
            val = (phase % (2 * math.pi)) / (2 * math.pi)
            sample = 4 * abs(val - 0.5) - 1.0
            
        # Decay volume envelope
        env = 1.0 - (t / duration)
        
        # Combine
        val = int(32767 * volume * env * sample)
        buf[i] = max(-32768, min(32767, val))
        
    try:
        return pygame.mixer.Sound(buffer=buf)
    except Exception as e:
        print(f"Error creating sound buffer: {e}")
        return MockSound()

def get_sound(name):
    global _sounds
    if name in _sounds:
        return _sounds[name]
        
    sound = MockSound()
    if SOUNDS_ENABLED:
        if name == "jump":
            # Retro jump: fast upward sine sweep
            sound = generate_sine_wave(200, 800, 0.18, volume=0.25, type="sine")
        elif name == "coin":
            # Classic coin: two-tone square wave (e.g., B5 followed by E6)
            # We can approximate this by generating the buffer directly
            sample_rate = 22050
            duration = 0.25
            num_samples = int(sample_rate * duration)
            buf = array.array('h', [0] * num_samples)
            for i in range(num_samples):
                t = i / sample_rate
                freq = 987.77 if t < 0.08 else 1318.51  # B5 then E6
                phase = 2 * math.pi * freq * t
                sample = 1.0 if math.sin(phase) >= 0 else -1.0
                # envelope: brief sustain then decay
                env = 1.0 if t < 0.08 else max(0, 1.0 - (t - 0.08) / 0.17)
                val = int(32767 * 0.15 * env * sample)
                buf[i] = val
            try:
                sound = pygame.mixer.Sound(buffer=buf)
            except:
                sound = MockSound()
        elif name == "rocket":
            # Rocket launch: noisy rumble/explosion
            sample_rate = 22050
            duration = 0.5
            num_samples = int(sample_rate * duration)
            buf = array.array('h', [0] * num_samples)
            # Simple noise generator
            import random
            random.seed(42)
            for i in range(num_samples):
                t = i / sample_rate
                # low-frequency noise (by grouping samples)
                sample = random.uniform(-1.0, 1.0)
                # low pass filter approximation
                env = 1.0 - t / duration
                val = int(32767 * 0.3 * env * sample)
                buf[i] = val
            try:
                sound = pygame.mixer.Sound(buffer=buf)
            except:
                sound = MockSound()
        elif name == "gameover":
            # Descending sad square sweep
            sound = generate_sine_wave(600, 100, 0.6, volume=0.3, type="square")
        elif name == "break":
            # Platform break sound (short rumble)
            sound = generate_sine_wave(150, 50, 0.15, volume=0.35, type="triangle")
    if SOUNDS_ENABLED and not isinstance(sound, MockSound):
        base_vol = BASE_VOLUMES.get(name, 0.5)
        sound.set_volume(base_vol * MASTER_VOLUME)
        
    _sounds[name] = sound
    return sound


# ----------------- PIXEL ART SPRITES GENERATION -----------------

# Pixel color maps
PALETTE = {
    '.': (0, 0, 0, 0),          # Transparent
    'R': (220, 20, 20, 255),     # Mario Red (Hat, Shirt)
    'B': (30, 70, 220, 255),     # Overalls Blue
    'S': (255, 204, 153, 255),   # Skin tone (Peach/yellowish)
    'K': (90, 45, 0, 255),       # Brown (Hair, Mustache, Shoes)
    'Y': (255, 220, 0, 255),     # Yellow (Buttons, Coin light)
    'G': (40, 180, 40, 255),     # Platform Green
    'D': (139, 69, 19, 255),     # Wood Brown (Breaking platform)
    'W': (240, 240, 240, 255),   # Silver/White
    'O': (255, 100, 0, 255),     # Orange (Flame)
    'P': (160, 32, 240, 255),    # Purple (Monster body)
    'r': (255, 0, 0, 255),       # Pure Red
    'g': (120, 120, 120, 255),   # Gray (Spring/Spikes)
}

# 1. Mario Standing Idle (16x16)
MARIO_IDLE_GRID = [
    "....RRRRR.......",
    "....RRRRRRRRR...",
    "....KKKSSKS.....",
    "...KSKSSSSKS....",
    "...KSKSSKSKKK...",
    "...KSSSSSKS.....",
    "....SSSSSSS.....",
    "....RRBRRBR.....",
    "...RRRBRRBRRR...",
    "..RRRRBBBBRRRR..",
    "..SSRBBYBBRSSS..",
    "..SSSBBBBBBSSS..",
    "..SSBBBBBBBBSS..",
    "....BBB..BBB....",
    "...KKK....KKK...",
    "..KKKK....KKKK.."
]

# 2. Mario Jumping (16x16)
MARIO_JUMP_GRID = [
    "....RRRRR.......",
    "....RRRRRRRRR...",
    "....KKKSSKS.....",
    "...KSKSSSSKS....",
    "...KSKSSKSKKK...",
    "...KSSSSSKS.....",
    "....SSSSSSS.....",
    "....RRRRRRRR....",
    "...RRRBRRBRR....",
    "..RRRRBBBBRR....",
    "..SSRBBYBBRSS...",
    "..SSSBBBBBBSS...",
    "..SSBBBBBBBBSS..",
    "....BBB..B......",
    "...KKK...K......",
    "..KKKK.........."
]

# 3. Coin Frame 1 (8x8)
COIN_F1 = [
    "..YYYY..",
    ".YYYYYY.",
    "YYY..YYY",
    "YY.YY.YY",
    "YY.YY.YY",
    "YYY..YYY",
    ".YYYYYY.",
    "..YYYY.."
]

# Coin Frame 2 (Side angle, 8x8)
COIN_F2 = [
    "...YY...",
    "..YYYY..",
    ".YY..YY.",
    ".Y.YY.Y.",
    ".Y.YY.Y.",
    ".YY..YY.",
    "..YYYY..",
    "...YY..."
]

# Coin Frame 3 (Side view, 8x8)
COIN_F3 = [
    "....Y...",
    "...YY...",
    "...YY...",
    "...YY...",
    "...YY...",
    "...YY...",
    "...YY...",
    "....Y..."
]

# 4. Rocket (16x20)
ROCKET_GRID = [
    "......WW......",
    ".....WWWW.....",
    ".....WWWW.....",
    "....WRRRRW....",
    "....WWRRWW....",
    "....WWRRWW....",
    "....WWWWWW....",
    "....WWWWWW....",
    "....WWRRWW....",
    "...WWRRRRWW...",
    "...WWRRRRWW...",
    "..WWWWWWWWWW..",
    "..RRWWWWWWRR..",
    ".RRRWWWWWWrrr.",
    ".RR.WWWWWW.RR.",
    "....OOOOOO....",
    "....OOOOOO....",
    ".....OOOO.....",
    "......OO......",
    "......OO......"
]

# 5. Spring Compressed (16x10)
SPRING_COMPRESSED_GRID = [
    ".gggggggggggggg.",
    "gggggggggggggggg",
    ".gggggggggggggg.",
    "..gggggggggggg..",
    "...gggggggggg...",
    "..gggggggggggg..",
    ".gggggggggggggg.",
    "gggggggggggggggg",
    "gggggggggggggggg",
    "gggggggggggggggg"
]

# Spring Extended (16x16)
SPRING_EXTENDED_GRID = [
    ".gggggggggggggg.",
    "gggggggggggggggg",
    ".gggggggggggggg.",
    "..gggggggggggg..",
    "...gggggggggg...",
    "....gggggggg....",
    ".....gggggg.....",
    "....gggggggg....",
    "...gggggggggg...",
    "..gggggggggggg..",
    ".gggggggggggggg.",
    "gggggggggggggggg",
    ".gggggggggggggg.",
    "..gggggggggggg..",
    "gggggggggggggggg",
    "gggggggggggggggg"
]

# 6. Spikes (16x12)
SPIKES_GRID = [
    ".......g........",
    "......ggg.......",
    ".....g.g.g......",
    "....g.ggg.g.....",
    "...g.ggggg.g....",
    "..g.ggggggg.g...",
    ".g.ggggggggg.g..",
    "g.ggggggggggg.g.",
    "gggggggggggggggg",
    "gggggggggggggggg",
    "gggggggggggggggg",
    "gggggggggggggggg"
]

# 7. Monster/Goomba (16x16)
MONSTER_GRID = [
    ".....PPPPPP.....",
    "...PPPPPPPPPP...",
    "..PPPPPPPPPPPP..",
    ".PPPPPPPPPPPPPP.",
    ".PPWWPPPPPPWWPP.",
    "PPWWWWPPPPWWWWPP",
    "PPWKWPPPPPPWKWPP",
    "PPKKKPPPPPPKKKPP",
    "PPPPPPPPPPPPPPPP",
    "PPPPPPPPPPPPPPPP",
    ".PPKPPPPPPKPPP..",
    "..PKKKKKKKKKP...",
    "...KKKKKKKKK....",
    "....KK...KK.....",
    "....KKK..KKK....",
    "....KKK..KKK...."
]


def grid_to_surface(grid, pixel_size=3):
    """Converts a grid of text characters into a Pygame Surface."""
    height = len(grid)
    width = len(grid[0])
    surface = pygame.Surface((width * pixel_size, height * pixel_size), pygame.SRCALPHA)
    
    for y in range(height):
        for x in range(width):
            char = grid[y][x]
            if char in PALETTE:
                color = PALETTE[char]
                # Draw a pixel square
                rect = pygame.Rect(x * pixel_size, y * pixel_size, pixel_size, pixel_size)
                surface.fill(color, rect)
                
    return surface

def get_mario_sprites(size=(48, 48)):
    """Returns idle and jump surfaces scaled to the desired player size."""
    # Base grid is 16x16. 16 * 3 = 48
    idle_surf = grid_to_surface(MARIO_IDLE_GRID, pixel_size=3)
    jump_surf = grid_to_surface(MARIO_JUMP_GRID, pixel_size=3)
    
    # Scale if different size is requested
    if idle_surf.get_size() != size:
        idle_surf = pygame.transform.scale(idle_surf, size)
        jump_surf = pygame.transform.scale(jump_surf, size)
        
    return idle_surf, jump_surf

def get_coin_animation():
    """Returns a list of surfaces for rotating coin animation."""
    # Coin grid is 8x8. Let's make it 24x24 pixels (pixel_size=3)
    f1 = grid_to_surface(COIN_F1, pixel_size=3)
    f2 = grid_to_surface(COIN_F2, pixel_size=3)
    f3 = grid_to_surface(COIN_F3, pixel_size=3)
    f4 = f2.copy() # Frame 4 is same as Frame 2 (rotated back)
    f4 = pygame.transform.flip(f4, True, False) # Flip horizontal
    
    return [f1, f2, f3, f4]

def get_rocket_sprite(width=30):
    # Grid is 14x20. With pixel_size=2, it becomes 28x40.
    rocket_surf = grid_to_surface(ROCKET_GRID, pixel_size=2)
    height = int(rocket_surf.get_height() * (width / rocket_surf.get_width()))
    return pygame.transform.scale(rocket_surf, (width, height))

def get_spring_sprites(width=28):
    # Compressed is 16x10, Extended is 16x16
    comp_surf = grid_to_surface(SPRING_COMPRESSED_GRID, pixel_size=2)
    ext_surf = grid_to_surface(SPRING_EXTENDED_GRID, pixel_size=2)
    
    comp_h = int(comp_surf.get_height() * (width / comp_surf.get_width()))
    ext_h = int(ext_surf.get_height() * (width / ext_surf.get_width()))
    
    return (pygame.transform.scale(comp_surf, (width, comp_h)),
            pygame.transform.scale(ext_surf, (width, ext_h)))

def get_spike_sprite(width=32):
    # Grid is 16x12
    spike_surf = grid_to_surface(SPIKES_GRID, pixel_size=2)
    height = int(spike_surf.get_height() * (width / spike_surf.get_width()))
    return pygame.transform.scale(spike_surf, (width, height))

def get_monster_sprites(width=36):
    # Grid is 16x16. Returns original and flipped for walking/flying back and forth
    monster_surf = grid_to_surface(MONSTER_GRID, pixel_size=2)
    height = int(monster_surf.get_height() * (width / monster_surf.get_width()))
    m1 = pygame.transform.scale(monster_surf, (width, height))
    m2 = pygame.transform.flip(m1, True, False)
    return [m1, m2]
