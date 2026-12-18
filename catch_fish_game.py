import math
import random
import sys
import pygame
import os
# =========================================================================
# KOMPONEN 01: INIT (Menyiapkan modul Pygame yang dibutuhkan)
# =========================================================================
os.chdir(os.path.dirname(os.path.abspath(__file__)))
pygame.init()

# =========================================================================
# KOMPONEN 02: DISPLAY (Membuat window / area gambar 4:3)
# =========================================================================
LEBAR_LAYAR = 800
TINGGI_LAYAR = 600
layar = pygame.display.set_mode((LEBAR_LAYAR, TINGGI_LAYAR))
pygame.display.set_caption("Feed the Fish - by Devin Pratama Bijanto")
clock = pygame.time.Clock()

# PALET WARNA PROFESIONAL
WARNA_TEKS = (255, 255, 255)
WARNA_EMAS = (255, 215, 0)


# =========================================================================
# FUNGSI PEMBUATAN ASET PNG OTOMATIS (Gaya Visual Profesional)
# =========================================================================
def buat_aset_otomatis():
    """Membuat file sprite PNG dengan detail tinggi secara otomatis"""
    import os

    # 1. Background Akuarium (Nuansa Biru Air Laut/Kolam dengan Efek Gradasi & Blur Halus)
    # 1. Background Akuarium (Nuansa Biru Gelap dengan Efek Blur Halus & Gradasi Mendalam)
    if not os.path.exists("bg_akuarium.png"):
        bg_surf = pygame.Surface((LEBAR_LAYAR, TINGGI_LAYAR))
        for y in range(TINGGI_LAYAR):
            # Gradasi warna air yang lebih dalam dan lembut
            r = int(10 + (y / TINGGI_LAYAR) * 8)
            g = int(40 + (y / TINGGI_LAYAR) * 30)
            b = int(80 + (y / TINGGI_LAYAR) * 40)
            pygame.draw.line(bg_surf, (r, g, b), (0, y), (LEBAR_LAYAR, y))
            
        # Efek layer transparan untuk memberikan kesan blur / depth of field
        blur_overlay = pygame.Surface((LEBAR_LAYAR, TINGGI_LAYAR), pygame.SRCALPHA)
        blur_overlay.fill((10, 30, 60, 90))
        bg_surf.blit(blur_overlay, (0, 0))
        
        # Efek cahaya permukaan air lembut
        for x in range(50, LEBAR_LAYAR, 120):
            ray_surf = pygame.Surface((80, TINGGI_LAYAR), pygame.SRCALPHA)
            pygame.draw.polygon(ray_surf, (255, 255, 255, 8), [(20, 0), (60, 0), (40, TINGGI_LAYAR), (0, TINGGI_LAYAR)])
            bg_surf.blit(ray_surf, (x, 0))

        pygame.image.save(bg_surf, "bg_akuarium.png")

    # 2. Sprite Ikan 1 (Kohaku Koi - Menghadap Kanan secara Default)
    if not os.path.exists("ikan_1.png"):
        surf = pygame.Surface((130, 80), pygame.SRCALPHA)
        # Badan utama
        pygame.draw.ellipse(surf, (250, 250, 250), (15, 15, 95, 50))
        # Corak merah khas Koi
        pygame.draw.ellipse(surf, (220, 30, 50), (40, 20, 45, 40))
        # Ekor ikan
        pygame.draw.polygon(surf, (240, 240, 240), [(110, 40), (130, 15), (125, 40), (130, 65)])
        # Sirip punggung dan dada
        pygame.draw.polygon(surf, (240, 240, 240), [(60, 15), (75, 2), (85, 15)])
        # Mata ikan
        pygame.draw.circle(surf, (255, 255, 255), (35, 32), 7)
        pygame.draw.circle(surf, (10, 10, 10), (35, 32), 3)
        pygame.image.save(surf, "ikan_1.png")

    # 3. Sprite Ikan 2 (Goldfish Koki - Menghadap Kanan)
    if not os.path.exists("ikan_2.png"):
        surf = pygame.Surface((130, 80), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (255, 160, 20), (20, 12, 80, 56))
        pygame.draw.circle(surf, (255, 210, 50), (60, 40), 30)
        # Ekor lebar khas koki
        pygame.draw.polygon(surf, (255, 140, 0), [(95, 40), (128, 10), (115, 40), (128, 70)])
        pygame.draw.circle(surf, (255, 255, 255), (40, 30), 7)
        pygame.draw.circle(surf, (10, 10, 10), (40, 30), 3)
        pygame.image.save(surf, "ikan_2.png")

    # 4. Sprite Ikan 3 (Neon Blue - Menghadap Kanan)
    if not os.path.exists("ikan_3.png"):
        surf = pygame.Surface((130, 80), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (0, 210, 255), (10, 20, 100, 40))
        pygame.draw.ellipse(surf, (120, 40, 240), (25, 25, 65, 30))
        pygame.draw.polygon(surf, (0, 180, 240), [(105, 40), (130, 18), (130, 62)])
        pygame.draw.circle(surf, (255, 255, 255), (30, 32), 6)
        pygame.draw.circle(surf, (0, 0, 0), (30, 32), 2)
        pygame.image.save(surf, "ikan_3.png")

# Jalankan pembuat aset otomatis
buat_aset_otomatis()

# MUAT BACKGROUND & SPRITE IKAN PNG
bg_image = pygame.image.load("bg_akuarium.png").convert()

CHARACTER_OPTIONS = [
    {
        "name": "Threadfin Butterflyfish",
        "file": "ikan_1.png",
        "desc": "Ikan dengan warna putih-kuning yang cerah dan eye-catching.",
    },
    {
        "name": "Emperor Angelfish",
        "file": "ikan_2.png",
        "desc": "Ikan berwarna-warni orange, ungu dengan belang putih yang ceria dan menggemaskan.",
    },
    {
        "name": "Royal Angelfish",
        "file": "ikan_3.png",
        "desc": "Ikan dengan warna yang kalem campuran putih,biru dan kuning yang cantik dan elegan.",
    },
]

# FONT SYSTEM
font_small = pygame.font.SysFont("Helvetica", 15, bold=True)
font_ui = pygame.font.SysFont("Helvetica", 18, bold=True)
font_title = pygame.font.SysFont("Helvetica", 36, bold=True)


# =========================================================================
# FUNGSI UTILITAS: EFEK GLOW & TOMBOL PROFESIONAL
# =========================================================================
# Tambahkan fungsi ini untuk merapikan teks deskripsi agar turun ke bawah jika panjang
def draw_wrapped_text(surface, text, font, color, rect):
    words = text.split(' ')
    lines = []
    current_line = ""
    for word in words:
        test_line = current_line + word + " "
        if font.size(test_line)[0] < rect.width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word + " "
    lines.append(current_line)
    
    y = rect.y
    for line in lines:
        txt_surf = font.render(line.strip(), True, color)
        surface.blit(txt_surf, (rect.x, y))
        y += font.get_linesize()


# Ganti fungsi draw_glowing_sprite lama dengan efek Outline Neon
def draw_glowing_sprite(surface, img, pos, scale_size=(120, 75)):
    """Memberikan efek outline neon menyala di sekeliling sprite karakter"""
    x, y = pos
    w, h = scale_size
    scaled_img = pygame.transform.scale(img, (w, h))
    
    # Buat outline neon dengan meng-render mask/siluet warna cyan terang di sekeliling gambar
    mask = pygame.mask.from_surface(scaled_img)
    mask_surf = mask.to_surface(setcolor=(0, 243, 255, 220), unsetcolor=(0, 0, 0, 0))
    
    # Blit mask bergeser ke 4 arah untuk menciptakan efek garis luar (outline) neon
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1)]:
        surface.blit(mask_surf, (x + dx, y + dy))
        
    surface.blit(scaled_img, (x, y))

def draw_button(surface, text, rect, is_hovered, bg_col=(20, 35, 55), accent_col=(255, 140, 0)):
    bg = accent_col if is_hovered else bg_col
    border = (255, 255, 255) if is_hovered else accent_col
    shadow_rect = rect.move(0, 4)
    pygame.draw.rect(surface, (10, 15, 25), shadow_rect, border_radius=14)
    pygame.draw.rect(surface, bg, rect, border_radius=14)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=14)
    txt_surf = font_ui.render(text, True, (255, 255, 255))
    txt_rect = txt_surf.get_rect(center=rect.center)
    surface.blit(txt_surf, txt_rect)


# =========================================================================
# INISIALISASI / RESET STATE PERMAINAN
# =========================================================================
def reset_game(selected_idx):
    char_data = CHARACTER_OPTIONS[selected_idx]
    char_img_orig = pygame.image.load(char_data["file"]).convert_alpha()
    
    player = {
        "x": LEBAR_LAYAR / 2 - 60,
        "y": 470,
        "w": 120,
        "h": 75,
        "speed": 6.5,
        "img_right": char_img_orig,
        "img_left": pygame.transform.flip(char_img_orig, True, False),
        "facing": "right"
    }

    food_items = [
        {
            "x": random.randint(50, LEBAR_LAYAR - 50),
            "y": random.randint(-180, -30),
            "r": 11,
            "speed": random.uniform(2.8, 4.2),
        }
        for _ in range(4)
    ]

    return player, food_items, 0, 100, 1, 2.8


# State Game: "START", "PLAYING", "GAMEOVER"
game_state = "START"
selected_char_idx = 0

player, food_items, skor, hp, level, base_speed = reset_game(selected_char_idx)

# Tombol-tombol UI
btn_start = pygame.Rect(LEBAR_LAYAR // 2 - 110, TINGGI_LAYAR - 85, 220, 50)
btn_sel_left = pygame.Rect(LEBAR_LAYAR // 2 - 210, 310, 45, 45)
btn_sel_right = pygame.Rect(LEBAR_LAYAR // 2 + 165, 310, 45, 45)

btn_restart = pygame.Rect(LEBAR_LAYAR // 2 - 110, TINGGI_LAYAR // 2 + 25, 220, 48)
btn_home = pygame.Rect(LEBAR_LAYAR // 2 - 110, TINGGI_LAYAR // 2 + 85, 220, 48)


# =========================================================================
# KOMPONEN 03: LOOP (Menjalankan game berulang kali)
# =========================================================================
running = True
while running:
    pos_mouse = pygame.mouse.get_pos()

    # =====================================================================
    # KOMPONEN 04: EVENTS (Membaca tindakan pengguna)
    # =====================================================================
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if game_state == "START":
                if btn_start.collidepoint(pos_mouse):
                    player, food_items, skor, hp, level, base_speed = reset_game(
                        selected_char_idx
                    )
                    game_state = "PLAYING"
                elif btn_sel_left.collidepoint(pos_mouse):
                    selected_char_idx = (selected_char_idx - 1) % len(
                        CHARACTER_OPTIONS
                    )
                elif btn_sel_right.collidepoint(pos_mouse):
                    selected_char_idx = (selected_char_idx + 1) % len(
                        CHARACTER_OPTIONS
                    )

            elif game_state == "GAMEOVER":
                if btn_restart.collidepoint(pos_mouse):
                    player, food_items, skor, hp, level, base_speed = reset_game(
                        selected_char_idx
                    )
                    game_state = "PLAYING"
                elif btn_home.collidepoint(pos_mouse):
                    game_state = "START"

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_state == "GAMEOVER":
                player, food_items, skor, hp, level, base_speed = reset_game(
                    selected_char_idx
                )
                game_state = "PLAYING"

    # =====================================================================
    # PEMROSESAN LOGIKA UPDATE (HANYA SAAT STATE PLAYING)
    # =====================================================================
    if game_state == "PLAYING":
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player["x"] -= player["speed"]
            player["facing"] = "left"
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player["x"] += player["speed"]
            player["facing"] = "right"

        # Batas pergerakan dalam akuarium
        player["x"] = max(25, min(LEBAR_LAYAR - player["w"] - 25, player["x"]))

        # Peningkatan kecepatan berbasis kelipatan skor 100
        current_level = (skor // 100) + 1
        current_speed_mult = base_speed + ((current_level - 1) * 1.1)

        for food in food_items:
            food["y"] += current_speed_mult

            # Deteksi Tabrakan AABB
            player_rect = pygame.Rect(
                player["x"] + 15, player["y"] + 10, player["w"] - 30, player["h"] - 20
            )
            food_rect = pygame.Rect(
                food["x"] - food["r"],
                food["y"] - food["r"],
                food["r"] * 2,
                food["r"] * 2,
            )

            if player_rect.colliderect(food_rect):
                skor += 10
                hp = min(100, hp + 8)  # Pemulihan HP seimbang (+8)
                food["x"] = random.randint(50, LEBAR_LAYAR - 50)
                food["y"] = random.randint(-180, -30)

            elif food["y"] > TINGGI_LAYAR - 45:
                hp -= 10  # Pengurangan HP saat miss lebih adil (-10)
                food["x"] = random.randint(50, LEBAR_LAYAR - 50)
                food["y"] = random.randint(-180, -30)

        if hp <= 0:
            hp = 0
            game_state = "GAMEOVER"

    # =====================================================================
    # KOMPONEN 05: DRAW (Menggambar frame terbaru)
    # =====================================================================
    layar.blit(bg_image, (0, 0))

    if game_state == "PLAYING":
        # 1. Gambar Pelet Makanan Ikan (Bulat Merah Tua dengan Kilau)
        for food in food_items:
            pygame.draw.circle(
                layar, (100, 0, 0), (int(food["x"]), int(food["y"])), food["r"]
            )
            pygame.draw.circle(
                layar, (220, 40, 40), (int(food["x"]), int(food["y"])), food["r"] - 2
            )
            pygame.draw.circle(
                layar, (255, 200, 200), (int(food["x"]) - 3, int(food["y"]) - 3), 3
            )

        # 2. Gambar Karakter Pemain dengan Efek Glowing
        active_img = (
            player["img_right"]
            if player["facing"] == "right"
            else player["img_left"]
        )
        draw_glowing_sprite(
            layar,
            active_img,
            (player["x"], player["y"]),
            scale_size=(player["w"], player["h"]),
        )

        # 3. Tampilan UI & HP Bar ala Game Profesional 
        # Panel HUD Kiri (Skor & Level)
        hud_panel = pygame.Surface((240, 75), pygame.SRCALPHA)
        pygame.draw.rect(
            hud_panel, (15, 30, 50, 220), (0, 0, 240, 75), border_radius=14
        )
        pygame.draw.rect(
            hud_panel, (255, 140, 0, 200), (0, 0, 240, 75), width=2, border_radius=14
        )
        layar.blit(hud_panel, (25, 20))

        txt_score = font_ui.render(f"SKOR : {skor}", True, WARNA_TEKS)
        txt_level = font_small.render(
            f"TINGKAT KESULITAN : {(skor // 100) + 1}", True, WARNA_EMAS
        )
        layar.blit(txt_score, (40, 30))
        layar.blit(txt_level, (40, 58))

        # Panel HP Bar Kanan Atas
        hp_panel = pygame.Surface((220, 65), pygame.SRCALPHA)
        pygame.draw.rect(
            hp_panel, (15, 30, 50, 220), (0, 0, 220, 65), border_radius=14
        )
        pygame.draw.rect(
            hp_panel, (34, 197, 94, 200), (0, 0, 220, 65), width=2, border_radius=14
        )
        layar.blit(hp_panel, (LEBAR_LAYAR - 245, 20))

        hp_bar_bg = pygame.Rect(LEBAR_LAYAR - 230, 32, 190, 18)
        hp_current_w = max(0, int(190 * (hp / 100)))
        hp_bar_fill = pygame.Rect(
            LEBAR_LAYAR - 230, 32, hp_current_w, 18
        )
        pygame.draw.rect(layar, (40, 10, 10), hp_bar_bg, border_radius=6)
        pygame.draw.rect(layar, (34, 197, 94), hp_bar_fill, border_radius=6)
        pygame.draw.rect(
            layar, (255, 255, 255), hp_bar_bg, width=2, border_radius=6
        )

        txt_hp = font_small.render(
            f"VITALITY HP : {max(0, hp)}%", True, WARNA_TEKS
        )
        layar.blit(txt_hp, (LEBAR_LAYAR - 230, 54))

    # 5. OVERLAY UI: Start Screen & Game Over Screen
    if game_state == "START":
        overlay = pygame.Surface((LEBAR_LAYAR, TINGGI_LAYAR), pygame.SRCALPHA)
        overlay.fill((5, 15, 30, 240))
        layar.blit(overlay, (0, 0))

        # Judul dengan efek bayangan elegan
        title_shadow = font_title.render("FEED THE FISH", True, (0, 0, 0))
        title = font_title.render("FEED THE FISH", True, WARNA_EMAS)
        layar.blit(title_shadow, title_shadow.get_rect(center=(LEBAR_LAYAR // 2 + 2, 57)))
        layar.blit(title, title.get_rect(center=(LEBAR_LAYAR // 2, 55)))

        # Panel Pilihan Karakter Ikan yang Dipercantik
        char_data = CHARACTER_OPTIONS[selected_char_idx]
        panel_box = pygame.Rect(LEBAR_LAYAR // 2 - 200, 125, 400, 250)
        pygame.draw.rect(layar, (15, 28, 48), panel_box, border_radius=18)
        pygame.draw.rect(layar, (0, 243, 255), panel_box, width=2, border_radius=18)

        lbl_pilih = font_ui.render("PILIH KARAKTER IKAN ANDA", True, (0, 243, 255))
        lbl_name = font_ui.render(char_data["name"], True, WARNA_EMAS)
        
        layar.blit(lbl_pilih, lbl_pilih.get_rect(center=(LEBAR_LAYAR // 2, 150)))
        layar.blit(lbl_name, lbl_name.get_rect(center=(LEBAR_LAYAR // 2, 185)))

        # Preview Karakter dengan Outline Neon
        prev_img = pygame.image.load(char_data["file"]).convert_alpha()
        draw_glowing_sprite(layar, prev_img, (LEBAR_LAYAR // 2 - 65, 205), scale_size=(130, 80))

        # Teks Deskripsi Rapinya ke Bawah (Multi-line)
        desc_rect = pygame.Rect(LEBAR_LAYAR // 2 - 160, 305, 320, 50)
        draw_wrapped_text(layar, char_data["desc"], font_small, (220, 235, 245), desc_rect)

        # Tombol Navigasi Karakter (< dan >)
        draw_button(layar, "<", btn_sel_left, btn_sel_left.collidepoint(pos_mouse), bg_col=(20, 40, 70), accent_col=(0, 243, 255))
        draw_button(layar, ">", btn_sel_right, btn_sel_right.collidepoint(pos_mouse), bg_col=(20, 40, 70), accent_col=(0, 243, 255))

        # Tombol Start Game
        draw_button(layar, "MULAI BERMAIN", btn_start, btn_start.collidepoint(pos_mouse), accent_col=(34, 197, 94))

    elif game_state == "GAMEOVER":
        overlay = pygame.Surface((LEBAR_LAYAR, TINGGI_LAYAR), pygame.SRCALPHA)
        overlay.fill((10, 10, 20, 245))
        layar.blit(overlay, (0, 0))

        # Panel Game Over yang elegan
        go_box = pygame.Rect(LEBAR_LAYAR // 2 - 220, TINGGI_LAYAR // 2 - 140, 440, 280)
        pygame.draw.rect(layar, (20, 15, 25), go_box, border_radius=20)
        pygame.draw.rect(layar, (255, 69, 0), go_box, width=2, border_radius=20)

        title = font_title.render("GAME OVER", True, (255, 69, 0))
        sub_info = font_ui.render("HP Akuarium Anda Telah Habis!", True, (220, 220, 220))
        score_txt = font_ui.render(f"Skor Akhir : {skor}", True, WARNA_EMAS)

        layar.blit(title, title.get_rect(center=(LEBAR_LAYAR // 2, TINGGI_LAYAR // 2 - 95)))
        layar.blit(sub_info, sub_info.get_rect(center=(LEBAR_LAYAR // 2, TINGGI_LAYAR // 2 - 50)))
        layar.blit(score_txt, score_txt.get_rect(center=(LEBAR_LAYAR // 2, TINGGI_LAYAR // 2 - 15)))

        # Tombol Restart & Home
        draw_button(layar, "RESTART GAME", btn_restart, btn_restart.collidepoint(pos_mouse), accent_col=(255, 140, 0))
        draw_button(layar, "KEMBALI KE HOME", btn_home, btn_home.collidepoint(pos_mouse), accent_col=(70, 130, 180))

    pygame.display.flip()
    clock.tick(60)

# =========================================================================
# KOMPONEN 06: QUIT (Menutup resource dengan rapi)
# =========================================================================
pygame.quit()
sys.exit()