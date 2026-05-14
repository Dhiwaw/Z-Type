import pygame
import sys
import random
import string
import os

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1280, 660
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Z-Type")

WIDTH, HEIGHT = WIN.get_size()
LIME_BURST = (189, 237, 15)
MILK_GLASS = (250, 248, 240)

scale_x = WIDTH / 1280
scale_y = HEIGHT / 660

FONT = pygame.font.Font("aset/Unispace Bd It.otf", int(22 * scale_y))
BATU_FONT = pygame.font.Font("aset/Kenyan Coffee Rg.otf", int(20 * scale_y))
JUDUL_FONT = pygame.font.Font("aset/Space Crow.otf", int(120 * scale_y))

PLAYER_IMG = pygame.transform.scale(pygame.image.load("aset/pesawat.png"), (int(95 * scale_x), int(95 * scale_y)))
MISSILE_IMG = pygame.transform.scale(pygame.image.load("aset/misil.png"), (int(45 * scale_x), int(60 * scale_y)))
ROCK_IMG = [
    pygame.image.load("aset/batubesar.png"),
    pygame.image.load("aset/batu.png"),
]
BOOM_IMG = pygame.transform.scale(pygame.image.load("aset/ledakan.png"), (int(120 * scale_x), int(120 * scale_y)))
BG_IMG = pygame.transform.scale(pygame.image.load("aset/latar.png"), (WIDTH, HEIGHT))
HATI_IMG = pygame.transform.scale(pygame.image.load("aset/hati.png"), (int(56 * scale_x), int(56 * scale_y)))

pygame.mixer.music.load("aset/background_music.wav")
SHOOT_SOUND = pygame.mixer.Sound("aset/shoot.wav")
EXPLOSION_SOUND = pygame.mixer.Sound("aset/explosion.wav")
HEART_LOST_SOUND = pygame.mixer.Sound("aset/hati hilang.mp3")
GAME_OVER_SOUND = pygame.mixer.Sound("aset/game over.mp3")

pygame.mixer.music.set_volume(0.3)
SHOOT_SOUND.set_volume(0.5)
EXPLOSION_SOUND.set_volume(0.7)
HEART_LOST_SOUND.set_volume(0.8)
GAME_OVER_SOUND.set_volume(0.8)



def reset_game():     # Mengatur ulang semua variabel ke kondisi awal untuk memulai ulang game
    global player_x, player_y, typed_word, score, lives, game_over
    global enemies, explosions, flying_bullets, enemy_timer, target_enemy
    global enemy_delay, frame_count, waiting_start, start_input, high_score

    player_x = WIDTH // 2 - int(32 * scale_x)
    player_y = HEIGHT - int(90 * scale_y)
    typed_word = ""
    score = 0
    lives = 5
    game_over = False
    waiting_start = True
    start_input = ""

    enemies = []
    explosions = []
    flying_bullets = []
    enemy_timer = 0
    target_enemy = None
    enemy_delay = 200
    frame_count = 0

    if os.path.exists("highscore.txt"):         #Nyimpen high score
        with open("highscore.txt", "r") as f:
            try:
                high_score = int(f.read())
            except:
                high_score = 0
    else:
        high_score = 0

    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
    pygame.mixer.music.play(-1)


def draw_start_screen():     # Menampilkan tampilan awal sebelum permainan dimulai
    WIN.blit(BG_IMG, (0, 0))
    title = JUDUL_FONT.render("Z-Type", True, MILK_GLASS)
    prompt = FONT.render("Ketik 'mulai' lalu tekan Enter untuk bermain", True, LIME_BURST)
    user_input = FONT.render(f"> {start_input}", True, MILK_GLASS)
    WIN.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - int(150 * scale_y)))
    WIN.blit(prompt, (WIDTH//2 - prompt.get_width()//2, HEIGHT//2 - int(30 * scale_y)))
    WIN.blit(user_input, (WIDTH//2 - user_input.get_width()//2, HEIGHT//2 + int(20 * scale_y)))
    pygame.display.update()


def handle_start_input(event):     # Menangani input keyboard saat berada di layar awal
    global start_input, waiting_start
    if event.key == pygame.K_BACKSPACE:
        start_input = start_input[:-1]
    elif event.key == pygame.K_RETURN and start_input.lower() == "mulai":
        waiting_start = False
    elif event.unicode.isalpha():
        start_input += event.unicode



def handle_typing(event):     # Menangani logika saat pemain mengetik untuk menarget musuh
    global typed_word, target_enemy
    if event.key == pygame.K_BACKSPACE:
        typed_word = ""
        target_enemy = None
    elif event.unicode.isalpha():
        char = event.unicode.lower()
        if not target_enemy:
            for e in enemies:
                if e["word"].startswith(char):
                    target_enemy = e
                    typed_word = char
                    e["progress"] = 1
                    flying_bullets.append({"x": player_x + int(24 * scale_x), "y": player_y, "target": e})
                    if SHOOT_SOUND:
                        SHOOT_SOUND.play()
                    break
        elif target_enemy and target_enemy in enemies:
            if target_enemy["progress"] < len(target_enemy["word"]):
                expected = target_enemy["word"][target_enemy["progress"]]
                if char == expected:
                    typed_word += char
                    target_enemy["progress"] += 1
                    flying_bullets.append({"x": player_x + int(24 * scale_x), "y": player_y, "target": target_enemy})
                    if SHOOT_SOUND:
                        SHOOT_SOUND.play()


def move_player():     # Menggerakkan posisi pemain secara manual atau otomatis mengikuti musuh yang ditarget
    global player_x
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and player_x > 0:
        player_x -= player_speed
    if keys[pygame.K_RIGHT] and player_x < WIDTH - int(64 * scale_x):
        player_x += player_speed
    if target_enemy and target_enemy in enemies:
        target_center = target_enemy["x"] + target_enemy["width"] // 2
        player_center = player_x + int(32 * scale_x)
        if abs(player_center - target_center) > 3:
            if player_center < target_center:
                player_x += min(player_speed, target_center - player_center)
            else:
                player_x -= min(player_speed, player_center - target_center)


def spawn_enemy():     # Menambahkan musuh baru ke dalam permainan secara berkala
    global enemy_timer
    enemy_timer += 1.2
    if enemy_timer >= enemy_delay and len(enemies) < 5:
        enemy_timer = 0
        length = random.randint(4, 5)
        word = ''.join(random.choices(string.ascii_lowercase, k=length))
        raw_img = ROCK_IMG[0] if length == 4 else ROCK_IMG[1]
        orig_w, orig_h = raw_img.get_size()
        desired_width = int(length * 25 * scale_x)
        scale_ratio = desired_width / orig_w
        desired_height = int(orig_h * scale_ratio)
        img = pygame.transform.smoothscale(raw_img, (desired_width, desired_height))
        x = random.randint(0, WIDTH - desired_width)
        enemies.append({
            "x": x,
            "y": -desired_height,
            "word": word,
            "img": img,
            "width": desired_width,
            "height": desired_height,
            "progress": 0,
            "hit_count": 0
        })

def update_enemies():     # Memperbarui posisi musuh dan mengecek jika mereka melewati batas bawah layar
    global lives, game_over
    for e in enemies:
        e["y"] += 0.75 * scale_y
    for e in enemies[:]:
        if e["y"] > HEIGHT:
            enemies.remove(e)
            lives -= 1
            if HEART_LOST_SOUND:
                HEART_LOST_SOUND.play()
            if lives <= 0:
                game_over = True
                if GAME_OVER_SOUND:
                    GAME_OVER_SOUND.play()


def update_bullets():     # Memperbarui posisi peluru dan mendeteksi tabrakan dengan musuh
    global score, typed_word, target_enemy, high_score
    for b in flying_bullets[:]:
        t = b["target"]
        if t not in enemies:
            flying_bullets.remove(b)
            continue
        dx = (t["x"] + t["width"] // 2) - b["x"]
        dy = (t["y"] + t["height"] // 2) - b["y"]
        dist = max((dx**2 + dy**2)**0.5, 1)
        b["x"] += dx / dist * 10 * scale_x
        b["y"] += dy / dist * 10 * scale_y
        if abs(b["x"] - (t["x"] + t["width"] // 2)) < 20 and abs(b["y"] - (t["y"] + t["height"] // 2)) < 20:
            flying_bullets.remove(b)
            t["hit_count"] += 1
            if t["hit_count"] >= len(t["word"]):
                explosions.append({"x": t["x"], "y": t["y"], "timer": 15})
                if EXPLOSION_SOUND:
                    EXPLOSION_SOUND.play()
                enemies.remove(t)
                score += 10
                if score > high_score:
                    high_score = score
                    with open("highscore.txt", "w") as f:
                        f.write(str(high_score))
                typed_word = ""
                target_enemy = None


def update_explosions():     # Memperbarui animasi ledakan agar menghilang setelah waktu tertentu
    for boom in explosions:
        boom["timer"] -= 1
    explosions[:] = [b for b in explosions if b["timer"] > 0]


def draw_game():     # Menggambar semua elemen permainan ke layar
    WIN.blit(BG_IMG, (0, 0))
    WIN.blit(PLAYER_IMG, (player_x, player_y))
    for e in enemies:
        WIN.blit(e["img"], (e["x"], e["y"]))
        txt = BATU_FONT.render(e["word"], True, MILK_GLASS)
        txt_rect = txt.get_rect(center=(e["x"] + e["width"]//2, e["y"] + e["height"]//2))
        WIN.blit(txt, txt_rect)
    for b in flying_bullets:
        WIN.blit(MISSILE_IMG, (b["x"], b["y"]))
    for boom in explosions:
        WIN.blit(BOOM_IMG, (boom["x"], boom["y"]))
    WIN.blit(BATU_FONT.render(f"> {typed_word}", True, LIME_BURST), (10, HEIGHT - int(40 * scale_y)))
    WIN.blit(BATU_FONT.render(f"Score: {score}", True, MILK_GLASS), (10, 10))
    WIN.blit(BATU_FONT.render(f"High Score: {high_score}", True, MILK_GLASS), (10, 35))
    for i in range(lives):
        WIN.blit(HATI_IMG, (WIDTH - int(40 * scale_x) - i * int(35 * scale_x), 20))
    if game_over:
        draw_game_over()
    pygame.display.update()


def draw_game_over():     # Menampilkan layar game over saat pemain kehabisan nyawa
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((0, 0, 0))
    WIN.blit(overlay, (0, 0))
    over_text = JUDUL_FONT.render("GAME OVER", True, (255, 50, 50))
    prompt_text = FONT.render("Tekan [R] untuk bermain lagi", True, MILK_GLASS)
    over_rect = over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - int(60 * scale_y)))
    prompt_rect = prompt_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + int(20 * scale_y)))
    WIN.blit(over_text, over_rect)
    WIN.blit(prompt_text, prompt_rect)



# Start game
reset_game()
player_speed = int(15 * scale_x)
clock = pygame.time.Clock()
running = True

while running:
    clock.tick(60)
    frame_count += 1

    if waiting_start:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                handle_start_input(event)
        draw_start_screen()
        continue

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif not game_over and event.type == pygame.KEYDOWN:
            handle_typing(event)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or (game_over and event.key == pygame.K_q):
                running = False
            elif game_over and event.key == pygame.K_r:
                reset_game()

    if not game_over:
        move_player()
        if frame_count % (60 * 5) == 0 and enemy_delay > 30:
            enemy_delay -= 5
        spawn_enemy()
        update_enemies()
        update_bullets()
        update_explosions()

    draw_game()

pygame.mixer.music.stop()
pygame.quit()
sys.exit()  