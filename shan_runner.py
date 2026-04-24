import pygame
import sys
import random
import os

# ================= PATH =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_PATH = os.path.join(BASE_DIR, "assets", "images")
SOUND_PATH = os.path.join(BASE_DIR, "assets", "sounds")
HIGHSCORE_FILE = os.path.join(BASE_DIR, "highscore.txt")

# **PERUBAHAN 1: Resolusi diatur menjadi None agar Pygame mengambil resolusi Full Screen**
WIDTH, HEIGHT = None, None 
FPS = 25
BASE_GAME_WIDTH = 800 # Resolusi base untuk perhitungan skala objek
BASE_GAME_HEIGHT = 400

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
ORANGE = (255, 170, 70)
DARK_ORANGE = (200, 120, 40)
GRAY = (180, 180, 180)

# ================= HELPER =================
def load_img(path, size):
    """Memuat dan menskala gambar ke ukuran yang diinginkan."""
    full = os.path.join(ASSETS_PATH, path)
    try:
        img = pygame.image.load(full).convert_alpha()
        return pygame.transform.scale(img, size)
    except pygame.error as e:
        print(f"Error memuat gambar {full}: {e}")
        return pygame.Surface(size, pygame.SRCALPHA) # Kembalikan surface kosong jika error

# ================= OBJECT =================
class Shan:
    def __init__(self, jump_sound, scale_x, scale_y, height_ratio):
        self.size = (int(90 * scale_x), int(140 * scale_y))
        self.run = load_img("shan_run.png", self.size)
        self.jump_img = load_img("jump.png", self.size)
        self.image = self.run

        self.x = int(120 * scale_x)
        # base_y disesuaikan dengan skala dan posisi ground
        self.base_y = int(height_ratio - (160 * scale_y))
        self.y = self.base_y

        self.vel = 0
        self.gravity = 1.2 * scale_y
        self.jump_power = 18 * scale_y
        self.jump_count = 0

        self.jump_sound = jump_sound
        self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def jump(self):
        if self.jump_count < 7:
            self.vel = self.jump_power
            self.jump_count += 1
            self.jump_sound.play()

    def update(self):
        self.y -= self.vel
        self.vel -= self.gravity

        if self.y >= self.base_y:
            self.y = self.base_y
            self.vel = 0
            self.jump_count = 0
            self.image = self.run
        else:
            self.image = self.jump_img

        self.rect.topleft = (self.x, self.y)

    def draw(self, win):
        win.blit(self.image, (self.x, self.y))

class Coin:
    def __init__(self, scale_x, scale_y, width_ratio, height_ratio):
        self.size = (int(40 * scale_x), int(40 * scale_y))
        self.image = load_img("koin/1.png", self.size)
        
        self.x = width_ratio
        # Posisi y di random, disesuaikan dengan skala
        self.y = int(height_ratio - (200 * scale_y) - random.randint(0, int(80 * scale_y)))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def update(self, speed):
        self.x -= speed
        self.rect.topleft = (self.x, self.y)

    def draw(self, win):
        win.blit(self.image, (self.x, self.y))

class Obstacle:
    def __init__(self, scale_x, scale_y, width_ratio, height_ratio):
        self.size = (int(90 * scale_x), int(45 * scale_y))
        self.image = load_img("jurang.png", self.size)
        
        self.x = width_ratio
        # Posisi y disesuaikan dengan skala dan posisi ground
        self.y = int(height_ratio - (40 * scale_y))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def update(self, speed):
        self.x -= speed
        self.rect.topleft = (self.x, self.y)

    def draw(self, win):
        win.blit(self.image, (self.x, self.y))

# ================= GAME =================
class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        # **PERUBAHAN 2: Inisialisasi Fullscreen**
        info = pygame.display.Info()
        self.WIDTH = info.current_w
        self.HEIGHT = info.current_h
        
        # Hitung skala untuk adaptasi objek
        self.scale_x = self.WIDTH / BASE_GAME_WIDTH
        self.scale_y = self.HEIGHT / BASE_GAME_HEIGHT

        # Set Mode ke FULLSCREEN
        self.win = pygame.display.set_mode((self.WIDTH, self.HEIGHT), pygame.FULLSCREEN)
        pygame.display.set_caption("Shan Runner")
        self.clock = pygame.time.Clock()

        # Sound
        self.snd_jump = pygame.mixer.Sound(os.path.join(SOUND_PATH, "jump.wav"))
        self.snd_coin = pygame.mixer.Sound(os.path.join(SOUND_PATH, "coin.wav"))
        self.snd_over = pygame.mixer.Sound(os.path.join(SOUND_PATH, "gameover.wav"))

        # Font (Ukuran font juga diskalakan)
        self.title_font = pygame.font.SysFont("Verdana", int(64 * self.scale_y), bold=True)
        self.menu_font = pygame.font.SysFont("Verdana", int(32 * self.scale_y), bold=True)
        self.game_font = pygame.font.SysFont("Verdana", int(24 * self.scale_y), bold=True)

        # Background disesuaikan dengan resolusi Full Screen
        self.bg = load_img("background.jpeg", (self.WIDTH, self.HEIGHT))
        self.opening = load_img("opening.png", (self.WIDTH, self.HEIGHT))

        self.menu()

    # ================= MENU =================
    def draw_button(self, text, y, mouse):
        # Posisi dan ukuran tombol disesuaikan dengan skala
        width = int(250 * self.scale_x)
        height = int(60 * self.scale_y)
        x = self.WIDTH // 2 - width // 2
        y = int(y * self.scale_y)
        
        rect = pygame.Rect(x, y, width, height)
        
        color = ORANGE if rect.collidepoint(mouse) else DARK_ORANGE
        pygame.draw.rect(self.win, color, rect, border_radius=int(12 * self.scale_y))
        pygame.draw.rect(self.win, WHITE, rect, int(3 * self.scale_y), border_radius=int(12 * self.scale_y))

        txt = self.menu_font.render(text, True, WHITE)
        self.win.blit(txt, txt.get_rect(center=rect.center))
        return rect

    def menu(self):
        while True:
            mouse = pygame.mouse.get_pos()
            self.win.blit(self.opening, (0, 0))

            # Posisi y tombol disesuaikan: 220 dan 290 dari resolusi base
            play = self.draw_button("PLAY", 220, mouse)
            exitb = self.draw_button("EXIT", 300, mouse) # Sedikit digeser agar tidak terlalu mepet

            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                
                # **Fitur: Keluar Full Screen dengan ESCAPE di Menu**
                if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit() 
                    
                if e.type == pygame.MOUSEBUTTONDOWN:
                    if play.collidepoint(mouse):
                        self.run()
                    if exitb.collidepoint(mouse):
                        pygame.quit(); sys.exit()

            pygame.display.update()
            self.clock.tick(FPS)

    # ================= GAME OVER =================
    def game_over_screen(self, score):
        while True:
            self.win.fill(BLACK)

            over = self.title_font.render("GAME OVER", True, ORANGE)
            scr = self.menu_font.render(f"COIN : {score}", True, WHITE)
            info = self.game_font.render("Press ENTER to Menu / ESC to Exit", True, GRAY)

            self.win.blit(over, over.get_rect(center=(self.WIDTH//2, int(150 * self.scale_y))))
            self.win.blit(scr, scr.get_rect(center=(self.WIDTH//2, int(220 * self.scale_y))))
            self.win.blit(info, info.get_rect(center=(self.WIDTH//2, int(270 * self.scale_y))))

            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_RETURN:
                        return
                    if e.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()

            pygame.display.update()
            self.clock.tick(FPS)

    # ================= GAME LOOP =================
    def run(self):
        # Inisialisasi objek dengan faktor skala
        shan = Shan(self.snd_jump, self.scale_x, self.scale_y, self.HEIGHT)
        objects = []
        coins = 0
        speed = 6 * self.scale_x # Kecepatan juga diskalakan
        paused = False

        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()

                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_SPACE and not paused:
                        shan.jump()
                    if e.key == pygame.K_p:
                        paused = not paused
                    
                    # **Fitur: Keluar Full Screen dengan ESCAPE saat Gameplay**
                    if e.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit() 


            if not paused:
                # Perhitungan random object spawn (didasarkan pada base width)
                if random.randint(0, 100) < 10:
                    if random.random() < 0.7:
                        objects.append(Coin(self.scale_x, self.scale_y, self.WIDTH, self.HEIGHT))
                    else:
                        objects.append(Obstacle(self.scale_x, self.scale_y, self.WIDTH, self.HEIGHT))

                shan.update()

                for obj in objects[:]:
                    obj.update(speed)

                    # Hapus objek jika sudah melewati batas kiri layar
                    if obj.x < -150 * self.scale_x:
                        objects.remove(obj)

                    # Collision Coin
                    if isinstance(obj, Coin) and shan.rect.colliderect(obj.rect):
                        coins += 1
                        self.snd_coin.play()
                        objects.remove(obj)

                    # Collision Obstacle (Game Over)
                    if isinstance(obj, Obstacle) and shan.rect.colliderect(obj.rect):
                        self.snd_over.play()
                        self.game_over_screen(coins)
                        return

            # --- DRAWING ---
            self.win.blit(self.bg, (0, 0))
            shan.draw(self.win)

            for obj in objects:
                obj.draw(self.win)

            score_txt = self.game_font.render(f"COIN : {coins}", True, WHITE)
            self.win.blit(score_txt, (int(20 * self.scale_x), int(20 * self.scale_y)))

            if paused:
                pause_txt = self.title_font.render("PAUSED", True, WHITE)
                self.win.blit(pause_txt, pause_txt.get_rect(center=(self.WIDTH//2, self.HEIGHT//2)))

            pygame.display.update()
            self.clock.tick(FPS)

# ================= RUN =================
if __name__ == "__main__":
    Game()