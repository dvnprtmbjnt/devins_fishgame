"""
FEED THE FISH  -  v2 (UI overhaul)
by Devin Pratama Bijanto

Arcade / casual catcher: swim left and right, eat the falling pellets and keep
the aquarium's HP above zero.  The core rules are the same as the original
version (catch_fish_game.py); this file adds a completely redesigned UI,
persistent high score, swim bubbles and three power-ups.

Controls
    LEFT / RIGHT  or  A / D   move the fish
    ENTER / SPACE             start / play again
    ESC or P                  pause (in game)   |   ESC / M = main menu (game over)
    Mouse                     click buttons and character cards

Fonts (SIL Open Font License) live in ./fonts  - if they are missing the game
falls back to system fonts.
"""
import json
import math
import os
import random
import sys

import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

# =========================================================================
# CONFIG
# =========================================================================
W, H = 800, 600
FPS = 60

# --- gameplay (identical to the original game) ---------------------------
PLAYER_SPEED = 6.5
PLAYER_W, PLAYER_H = 120, 75
PLAYER_START_Y = 470
BASE_FALL_SPEED = 2.8
LEVEL_SPEED_STEP = 1.1
POINTS_PER_PELLET = 10
HP_GAIN = 8
HP_LOSS = 10
NUM_PELLETS = 4
PELLET_R = 11
MISS_LINE = H - 45

# --- power-ups -----------------------------------------------------------
POWERUP_R = 18
MAGNET_FRAMES = 6 * FPS          # how long the magnet stays active
MAGNET_RADIUS = 240              # pellets inside this radius get pulled in
MAGNET_PULL = 11                 # pixels / frame
SPEED_FRAMES = 5 * FPS           # lightning boost duration (~5 s)
SPEED_MULT = 1.6                 # fish speed multiplier while boosted
HEAL_AMOUNT = 30                 # +30% HP (max HP is 100)
POWERUP_SPAWN_RANGE = (9 * FPS, 16 * FPS)

HIGHSCORE_FILE = os.path.join(BASE_DIR, "highscore.json")

# --- palette ---------------------------------------------------------------
C_WHITE = (255, 255, 255)
C_TEXT = (236, 247, 255)
C_MUTED = (146, 186, 212)
C_AQUA = (64, 224, 230)
C_GOLD = (255, 208, 90)
C_CORAL = (255, 107, 107)
C_GREEN = (72, 222, 128)
C_NAVY = (7, 20, 42)

CHARACTERS = [
    {
        "name": "Threadfin Butterflyfish",
        "file": "ikan_1.png",
        "desc": "A bright, eye-catching fish in cheerful white and yellow.",
    },
    {
        "name": "Emperor Angelfish",
        "file": "ikan_2.png",
        "desc": "A playful fish in orange and purple with white stripes.",
    },
    {
        "name": "Royal Angelfish",
        "file": "ikan_3.png",
        "desc": "A calm, elegant fish in white, blue and yellow.",
    },
]

POWERUPS = {
    "magnet": {"label": "MAGNET", "tint": (196, 128, 255), "desc": "Pulls nearby pellets"},
    "speed": {"label": "SPEED", "tint": (255, 214, 70), "desc": "Swim faster for 5 s"},
    "heal": {"label": "HEAL", "tint": (92, 236, 150), "desc": "Restores 30% HP"},
}

# =========================================================================
# PYGAME INIT
# =========================================================================
pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Feed the Fish - by Devin Pratama Bijanto")
clock = pygame.time.Clock()


def asset(name):
    return os.path.join(BASE_DIR, name)


# =========================================================================
# ASSETS  (same sprites as the original game - generated if missing)
# =========================================================================
def create_assets():
    """Creates the same background / fish PNG files as the original game."""
    if not os.path.exists(asset("bg_akuarium.png")):
        bg_surf = pygame.Surface((W, H))
        for y in range(H):
            r = int(10 + (y / H) * 8)
            g = int(40 + (y / H) * 30)
            b = int(80 + (y / H) * 40)
            pygame.draw.line(bg_surf, (r, g, b), (0, y), (W, y))
        blur_overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        blur_overlay.fill((10, 30, 60, 90))
        bg_surf.blit(blur_overlay, (0, 0))
        for x in range(50, W, 120):
            ray_surf = pygame.Surface((80, H), pygame.SRCALPHA)
            pygame.draw.polygon(ray_surf, (255, 255, 255, 8), [(20, 0), (60, 0), (40, H), (0, H)])
            bg_surf.blit(ray_surf, (x, 0))
        pygame.image.save(bg_surf, asset("bg_akuarium.png"))

    if not os.path.exists(asset("ikan_1.png")):
        surf = pygame.Surface((130, 80), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (250, 250, 250), (15, 15, 95, 50))
        pygame.draw.ellipse(surf, (220, 30, 50), (40, 20, 45, 40))
        pygame.draw.polygon(surf, (240, 240, 240), [(110, 40), (130, 15), (125, 40), (130, 65)])
        pygame.draw.polygon(surf, (240, 240, 240), [(60, 15), (75, 2), (85, 15)])
        pygame.draw.circle(surf, (255, 255, 255), (35, 32), 7)
        pygame.draw.circle(surf, (10, 10, 10), (35, 32), 3)
        pygame.image.save(surf, asset("ikan_1.png"))

    if not os.path.exists(asset("ikan_2.png")):
        surf = pygame.Surface((130, 80), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (255, 160, 20), (20, 12, 80, 56))
        pygame.draw.circle(surf, (255, 210, 50), (60, 40), 30)
        pygame.draw.polygon(surf, (255, 140, 0), [(95, 40), (128, 10), (115, 40), (128, 70)])
        pygame.draw.circle(surf, (255, 255, 255), (40, 30), 7)
        pygame.draw.circle(surf, (10, 10, 10), (40, 30), 3)
        pygame.image.save(surf, asset("ikan_2.png"))

    if not os.path.exists(asset("ikan_3.png")):
        surf = pygame.Surface((130, 80), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (0, 210, 255), (10, 20, 100, 40))
        pygame.draw.ellipse(surf, (120, 40, 240), (25, 25, 65, 30))
        pygame.draw.polygon(surf, (0, 180, 240), [(105, 40), (130, 18), (130, 62)])
        pygame.draw.circle(surf, (255, 255, 255), (30, 32), 6)
        pygame.draw.circle(surf, (0, 0, 0), (30, 32), 2)
        pygame.image.save(surf, asset("ikan_3.png"))


create_assets()
BG_IMAGE = pygame.image.load(asset("bg_akuarium.png")).convert()

# =========================================================================
# FONTS
# =========================================================================
def load_font(files, size):
    for f in files:
        p = os.path.join(BASE_DIR, "fonts", f)
        if os.path.exists(p):
            try:
                return pygame.font.Font(p, size)
            except Exception:
                pass
    return pygame.font.SysFont("segoeui,trebuchetms,verdana,arial,helvetica", size, bold=True)


_DISPLAY = ["LilitaOne-Regular.ttf"]
_UI_MED = ["Poppins-Medium.ttf", "Poppins-SemiBold.ttf"]
_UI_SEMI = ["Poppins-SemiBold.ttf", "Poppins-Bold.ttf", "Poppins-Medium.ttf"]

F = {
    "title": load_font(_DISPLAY, 64),
    "h1": load_font(_DISPLAY, 50),
    "h2": load_font(_DISPLAY, 30),
    "num": load_font(_DISPLAY, 34),
    "numL": load_font(_DISPLAY, 70),
    "btn": load_font(_DISPLAY, 25),
    "card": load_font(_DISPLAY, 25),
    "body": load_font(_UI_MED, 14),
    "bodyS": load_font(_UI_MED, 12),
    "semi": load_font(_UI_SEMI, 13),
    "semiL": load_font(_UI_SEMI, 16),
    "label": load_font(_UI_SEMI, 11),
}

# =========================================================================
# SMALL HELPERS
# =========================================================================
def clamp(v, a, b):
    return max(a, min(b, v))


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_col(c1, c2, t):
    t = clamp(t, 0, 1)
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


def ease_out_cubic(t):
    return 1 - (1 - t) ** 3


def ease_out_back(t):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def fmt(n):
    return f"{int(n):,}"


def blur(surf, factor=6, passes=1):
    """Cheap gaussian-ish blur: down-scale then up-scale (smooth)."""
    w, h = surf.get_size()
    for _ in range(passes):
        small = pygame.transform.smoothscale(surf, (max(1, w // factor), max(1, h // factor)))
        surf = pygame.transform.smoothscale(small, (w, h))
    return surf


def supersample(w, h, draw, scale=4):
    """Draws at scale x resolution and shrinks -> anti-aliased shapes."""
    big = pygame.Surface((w * scale, h * scale), pygame.SRCALPHA)
    draw(big, scale)
    return pygame.transform.smoothscale(big, (w, h))


_glow_cache = {}


def radial_glow(radius, color, alpha=255, power=2.0):
    key = (radius, color, alpha, power)
    s = _glow_cache.get(key)
    if s is None:
        s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 0, -1):
            a = int(alpha * (1 - r / radius) ** power)
            pygame.draw.circle(s, (*color, a), (radius, radius), r)
        _glow_cache[key] = s
    return s


_panel_cache = {}


def panel(w, h, radius=18, fill=(8, 24, 48, 170), border=(120, 210, 240, 100), gloss=36, cache=True):
    """Frosted-glass rounded panel."""
    key = (w, h, radius, fill, border, gloss)
    if cache and key in _panel_cache:
        return _panel_cache[key]
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(s, fill, (0, 0, w, h), border_radius=radius)
    if gloss:
        g = pygame.Surface((w, h), pygame.SRCALPHA)
        gh = max(2, h // 2)
        for y in range(gh):
            pygame.draw.line(g, (255, 255, 255, int(gloss * (1 - y / gh))), (0, y), (w, y))
        m = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(m, (255, 255, 255, 255), (0, 0, w, h), border_radius=radius)
        g.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        s.blit(g, (0, 0))
    if border:
        pygame.draw.rect(s, border, (0, 0, w, h), width=2, border_radius=radius)
    if cache:
        if len(_panel_cache) > 120:
            _panel_cache.clear()
        _panel_cache[key] = s
    return s


# ---- text -----------------------------------------------------------------
_text_cache = {}


def _render(font, txt, color, spacing=0):
    key = (id(font), txt, color, spacing)
    s = _text_cache.get(key)
    if s is None:
        if len(_text_cache) > 500:
            _text_cache.clear()
        if spacing:
            parts = [font.render(c, True, color) for c in txt]
            tw = sum(p.get_width() for p in parts) + spacing * (len(txt) - 1)
            s = pygame.Surface((int(tw), parts[0].get_height()), pygame.SRCALPHA)
            x = 0
            for p in parts:
                s.blit(p, (x, 0))
                x += p.get_width() + spacing
        else:
            s = font.render(txt, True, color)
        _text_cache[key] = s
    return s


def text(dst, txt, font, color, pos, anchor="topleft", shadow=True, alpha=255, spacing=0):
    s = _render(font, txt, color, spacing)
    r = s.get_rect(**{anchor: pos})
    if shadow:
        sh = _render(font, txt, (2, 10, 26), spacing)
        sh.set_alpha(int(alpha * 0.55))
        dst.blit(sh, r.move(1, 2))
    s.set_alpha(alpha)
    dst.blit(s, r)
    return r


def wrap_text(txt, font, maxw):
    lines, cur = [], ""
    for word in txt.split():
        test = (cur + " " + word).strip()
        if font.size(test)[0] <= maxw:
            cur = test
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


_gtext_cache = {}


def glow_text(font, txt, c_top, c_bot, glow_col, glow_strength=1.0, pad=26):
    """Gradient-filled text with a soft coloured glow and a drop shadow."""
    key = (id(font), txt, c_top, c_bot, glow_col, glow_strength)
    if key in _gtext_cache:
        return _gtext_cache[key]
    base = font.render(txt, True, (255, 255, 255))
    w, h = base.get_size()
    grad = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        pygame.draw.line(grad, (*lerp_col(c_top, c_bot, y / max(1, h - 1)), 255), (0, y), (w, y))
    face = base.copy()
    face.blit(grad, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    out = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)
    sil = font.render(txt, True, glow_col)
    g = pygame.Surface(out.get_size(), pygame.SRCALPHA)
    g.blit(sil, (pad, pad))
    g = blur(g, 4, 2)
    for _ in range(2):
        out.blit(g, (0, 0))
    if glow_strength != 1.0:
        out.fill((255, 255, 255, int(255 * clamp(glow_strength, 0, 1))), special_flags=pygame.BLEND_RGBA_MULT)
    shadow = font.render(txt, True, (2, 8, 22))
    shadow.set_alpha(150)
    out.blit(shadow, (pad, pad + 4))
    out.blit(face, (pad, pad))
    if len(_gtext_cache) > 60:
        _gtext_cache.clear()
    _gtext_cache[key] = out
    return out


# ---- icons ------------------------------------------------------------------
def _icon_magnet(surf, cx, cy, S, k=1.0):
    Ro, Ri, top, c0 = 8.6 * k, 4.1 * k, -9.5 * k, 3.0 * k
    pts = [(Ro, top), (Ro, c0)]
    n = 16
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((Ro * math.cos(a), c0 + Ro * math.sin(a)))
    pts += [(-Ro, top), (-Ri, top), (-Ri, c0)]
    for i in range(n + 1):
        a = math.pi - math.pi * i / n
        pts.append((Ri * math.cos(a), c0 + Ri * math.sin(a)))
    pts.append((Ri, top))
    pygame.draw.polygon(surf, (226, 232, 244, 255), [(cx + x * S, cy + y * S) for x, y in pts])
    tip_h = 4.6 * k
    pygame.draw.rect(surf, (236, 72, 84, 255),
                     (cx - Ro * S, cy + top * S, (Ro - Ri) * S, tip_h * S))
    pygame.draw.rect(surf, (74, 132, 255, 255),
                     (cx + Ri * S, cy + top * S, (Ro - Ri) * S, tip_h * S))


def _icon_bolt(surf, cx, cy, S, k=1.0):
    pts = [(2.4, -11.5), (-6.5, 2.0), (-1.2, 2.0), (-3.4, 11.5), (6.6, -3.2), (1.0, -3.2)]
    P = [(cx + x * k * S, cy + y * k * S) for x, y in pts]
    pygame.draw.polygon(surf, (255, 218, 40, 255), P)
    pygame.draw.polygon(surf, (255, 150, 20, 255), P, max(1, int(1.2 * S)))


def _icon_plus(surf, cx, cy, S, k=1.0):
    col = (255, 255, 255, 255)
    r = int(2.4 * S)
    pygame.draw.rect(surf, col, (cx - 3.4 * k * S, cy - 9.2 * k * S, 6.8 * k * S, 18.4 * k * S), border_radius=r)
    pygame.draw.rect(surf, col, (cx - 9.2 * k * S, cy - 3.4 * k * S, 18.4 * k * S, 6.8 * k * S), border_radius=r)
    col2 = (40, 190, 105, 255)
    pygame.draw.rect(surf, col2, (cx - 1.8 * k * S, cy - 7.6 * k * S, 3.6 * k * S, 15.2 * k * S), border_radius=int(1.4 * S))
    pygame.draw.rect(surf, col2, (cx - 7.6 * k * S, cy - 1.8 * k * S, 15.2 * k * S, 3.6 * k * S), border_radius=int(1.4 * S))


_ICONS = {"magnet": _icon_magnet, "speed": _icon_bolt, "heal": _icon_plus}
_pu_cache = {}


def powerup_sprite(kind, size=80):
    """Glass bubble with a glowing icon inside (used for pickups and UI)."""
    key = (kind, size)
    if key in _pu_cache:
        return _pu_cache[key]
    tint = POWERUPS[kind]["tint"]
    base = 80
    r = POWERUP_R + 1

    def draw(surf, S):
        c = base * S // 2
        pygame.draw.circle(surf, (*tint, 62), (c, c), r * S)
        pygame.draw.circle(surf, (*lerp_col(tint, C_WHITE, 0.45), 235), (c, c), r * S, int(2.4 * S))
        pygame.draw.circle(surf, (*tint, 70), (c, c), int((r - 3.5) * S), int(1.0 * S))
        _ICONS[kind](surf, c, c, S, 0.95)
        pygame.draw.ellipse(surf, (255, 255, 255, 205), (c - 12 * S, c - 14 * S, 9 * S, 5 * S))
        pygame.draw.circle(surf, (255, 255, 255, 120), (c + 9 * S, c + 10 * S), int(1.6 * S))

    body = supersample(base, base, draw)
    out = pygame.Surface((base, base), pygame.SRCALPHA)
    out.blit(radial_glow(base // 2, tint, 125, 1.8), (0, 0))
    out.blit(body, (0, 0))
    if size != base:
        out = pygame.transform.smoothscale(out, (size, size))
    _pu_cache[key] = out
    return out


_misc_cache = {}


def heart_sprite(size, color):
    key = ("heart", size, color)
    if key in _misc_cache:
        return _misc_cache[key]

    def draw(surf, S):
        c = size * S // 2
        u = size / 28 * S
        pygame.draw.circle(surf, (*color, 255), (c - 5.6 * u, c - 3.2 * u), int(6.8 * u))
        pygame.draw.circle(surf, (*color, 255), (c + 5.6 * u, c - 3.2 * u), int(6.8 * u))
        pygame.draw.polygon(surf, (*color, 255), [(c - 12.1 * u, c - 1.2 * u), (c + 12.1 * u, c - 1.2 * u), (c, c + 12.6 * u)])
        pygame.draw.ellipse(surf, (255, 255, 255, 170), (c - 9.5 * u, c - 8.4 * u, 5.2 * u, 3.2 * u))

    _misc_cache[key] = supersample(size, size, draw)
    return _misc_cache[key]


def star_sprite(size, color):
    key = ("star", size, color)
    if key in _misc_cache:
        return _misc_cache[key]

    def draw(surf, S):
        c = size * S / 2
        R, r = size * S * 0.48, size * S * 0.2
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rad = R if i % 2 == 0 else r
            pts.append((c + rad * math.cos(a), c + rad * math.sin(a)))
        pygame.draw.polygon(surf, (*color, 255), pts)

    _misc_cache[key] = supersample(size, size, draw)
    return _misc_cache[key]


_bubble_cache = {}


def bubble_sprite(r):
    s = _bubble_cache.get(r)
    if s is None:
        size = r * 2 + 4

        def draw(surf, S):
            c = size * S // 2
            pygame.draw.circle(surf, (150, 220, 255, 30), (c, c), r * S)
            pygame.draw.circle(surf, (200, 238, 255, 175), (c, c), r * S, max(1, int(S * 0.9)))
            ew, eh = max(2, int(r * 0.55 * S)), max(2, int(r * 0.3 * S))
            pygame.draw.ellipse(surf, (255, 255, 255, 210), (c - int(r * 0.55 * S), c - int(r * 0.62 * S), ew, eh))

        s = supersample(size, size, draw)
        _bubble_cache[r] = s
    return s


def make_pellet_sprite():
    size = 34

    def draw(surf, S):
        c = size * S // 2
        pygame.draw.circle(surf, (95, 18, 22, 255), (c, c), 11 * S)
        pygame.draw.circle(surf, (214, 52, 44, 255), (c, c), int(9.2 * S))
        pygame.draw.circle(surf, (255, 128, 70, 255), (c - int(1.2 * S), c - int(1.5 * S)), int(6.2 * S))
        pygame.draw.circle(surf, (255, 206, 160, 255), (c - int(3.2 * S), c - int(3.6 * S)), int(2.6 * S))

    body = supersample(size, size, draw)
    out = pygame.Surface((52, 52), pygame.SRCALPHA)
    out.blit(radial_glow(26, (255, 120, 60), 120, 2.2), (0, 0))
    out.blit(body, (9, 9))
    return out


PELLET_SPRITE = make_pellet_sprite()

# ---- buttons ----------------------------------------------------------------
_btn_cache = {}
BUTTON_STYLES = {
    "primary": ((86, 232, 150), (28, 156, 102), (150, 255, 200)),
    "secondary": ((52, 92, 140), (24, 52, 92), (110, 200, 240)),
    "accent": ((255, 190, 86), (240, 120, 50), (255, 226, 160)),
}


def button_surface(w, h, style, hover):
    key = (w, h, style, hover)
    if key in _btn_cache:
        return _btn_cache[key]
    c_top, c_bot, c_edge = BUTTON_STYLES[style]
    if hover:
        c_top, c_bot = lerp_col(c_top, C_WHITE, 0.18), lerp_col(c_bot, C_WHITE, 0.12)
    pad = 24
    s = pygame.Surface((w + pad * 2, h + pad * 2 + 8), pygame.SRCALPHA)
    rad = h // 2
    if hover:
        g = pygame.Surface(s.get_size(), pygame.SRCALPHA)
        pygame.draw.rect(g, (*c_top, 190), (pad, pad, w, h), border_radius=rad)
        s.blit(blur(g, 4, 2), (0, 0))
    sh = pygame.Surface(s.get_size(), pygame.SRCALPHA)
    pygame.draw.rect(sh, (0, 6, 20, 150), (pad, pad + 6, w, h), border_radius=rad)
    s.blit(blur(sh, 4, 1), (0, 0))

    body = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        pygame.draw.line(body, (*lerp_col(c_top, c_bot, y / max(1, h - 1)), 255), (0, y), (w, y))
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, w, h), border_radius=rad)
    body.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    gl = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h // 2):
        pygame.draw.line(gl, (255, 255, 255, int(70 * (1 - y / (h / 2)))), (0, y), (w, y))
    gl.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    body.blit(gl, (0, 0))
    pygame.draw.rect(body, (*c_edge, 210 if hover else 150), (0, 0, w, h), width=2, border_radius=rad)
    s.blit(body, (pad, pad))
    _btn_cache[key] = s
    return s


def draw_button(dst, rect, label, hover, style="primary", font=None, icon=None):
    font = font or F["btn"]
    s = button_surface(rect.w, rect.h, style, hover)
    lift = -2 if hover else 0
    dst.blit(s, (rect.x - 24, rect.y - 24 + lift))
    text(dst, label, font, C_WHITE, (rect.centerx, rect.centery + lift + 1), "center")


def circle_button(dst, center, r, hover, direction):
    pad = 14
    s = panel(r * 2, r * 2, r, (14, 38, 70, 190 if hover else 140),
              (120, 225, 245, 230 if hover else 120), 44, cache=True)
    if hover:
        dst.blit(radial_glow(r + 18, C_AQUA, 90, 1.6), (center[0] - r - 18, center[1] - r - 18))
    dst.blit(s, (center[0] - r, center[1] - r))
    k = r * 0.32
    cx, cy = center
    d = -1 if direction == "left" else 1
    pts = [(cx - d * k * 0.55, cy - k), (cx + d * k * 0.55, cy), (cx - d * k * 0.55, cy + k)]
    pygame.draw.lines(dst, C_WHITE, False, pts, 4)
    for p in pts:
        pygame.draw.circle(dst, C_WHITE, (int(p[0]), int(p[1])), 2)


# =========================================================================
# FISH VISUALS  (natural soft glow + rim light instead of a hard outline)
# =========================================================================
def sprite_tint(img):
    w, h = img.get_size()
    r = g = b = n = 0
    for x in range(0, w, 2):
        for y in range(0, h, 2):
            c = img.get_at((x, y))
            if c.a > 200:
                r, g, b, n = r + c.r, g + c.g, b + c.b, n + 1
    avg = (r // max(1, n), g // max(1, n), b // max(1, n))
    tint = lerp_col(avg, (120, 230, 255), 0.4)
    k = 215 / max(tint)
    return tuple(min(255, int(c * k)) for c in tint)


def make_fish_glow(sprite, tint):
    w, h = sprite.get_size()
    pad = 36
    mask = pygame.mask.from_surface(sprite, 40)
    sil = mask.to_surface(setcolor=(*tint, 255), unsetcolor=(*tint, 0))
    wide = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)
    for dx, dy in [(0, 0), (-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, 4), (-4, 4), (4, -4)]:
        wide.blit(sil, (pad + dx, pad + dy))
    halo = blur(wide, 6, 2)
    halo.fill((255, 255, 255, 235), special_flags=pygame.BLEND_RGBA_MULT)

    rim_col = lerp_col(tint, C_WHITE, 0.65)
    rim_sil = mask.to_surface(setcolor=(*rim_col, 255), unsetcolor=(*rim_col, 0))
    rim = pygame.Surface(wide.get_size(), pygame.SRCALPHA)
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
        rim.blit(rim_sil, (pad + dx, pad + dy))
    rim = blur(rim, 2, 1)
    rim.fill((255, 255, 255, 150), special_flags=pygame.BLEND_RGBA_MULT)
    halo.blit(rim, (0, 0))
    return halo, pad


class FishVisual:
    """Pre-renders the fish sprite (+ glow) for a character."""

    def __init__(self, data):
        # NOTE: the sprite files natively face LEFT (eye on the left, tail on the right).
        self.native = pygame.image.load(asset(data["file"])).convert_alpha()
        self.tint = sprite_tint(self.native)
        self.cache = {}

    def get(self, size, facing):
        key = (size, facing)
        if key not in self.cache:
            img = pygame.transform.smoothscale(self.native, size)
            if facing == "right":
                img = pygame.transform.flip(img, True, False)
            glow, pad = make_fish_glow(img, self.tint)
            self.cache[key] = (img, glow, pad)
        return self.cache[key]


# =========================================================================
# STATIC LAYERS (built once)
# =========================================================================
def build_rays():
    s = pygame.Surface((W + 160, H), pygame.SRCALPHA)
    for i, x0 in enumerate(range(0, W + 160, 118)):
        wtop = 30 + (i % 3) * 14
        shift = -80 - (i % 2) * 30
        pts = [(x0, 0), (x0 + wtop, 0), (x0 + wtop + shift + 70, H), (x0 + shift, H)]
        pygame.draw.polygon(s, (170, 236, 255, 22 + (i % 3) * 6), pts)
    return blur(s, 4, 2)


def build_vignette():
    sw, sh = 40, 30
    small = pygame.Surface((sw, sh), pygame.SRCALPHA)
    for y in range(sh):
        for x in range(sw):
            dx, dy = (x - sw / 2) / (sw / 2), (y - sh / 2) / (sh / 2)
            d = math.sqrt(dx * dx * 0.8 + dy * dy)
            a = clamp((d - 0.55) / 0.75, 0, 1) ** 1.6 * 175
            small.set_at((x, y), (2, 8, 22, int(a)))
    return pygame.transform.smoothscale(small, (W, H))


def build_sand():
    hh = 64
    base_y = 18
    pts = [(0, hh)]
    wave = []
    for x in range(0, W + 9, 8):
        y = base_y + 4 * math.sin(x * 0.021) + 3 * math.sin(x * 0.069 + 1.3) + 2 * math.sin(x * 0.15)
        wave.append((x, y))
    pts += wave + [(W, hh)]
    mask = pygame.Surface((W, hh), pygame.SRCALPHA)
    pygame.draw.polygon(mask, (255, 255, 255, 255), pts)
    grad = pygame.Surface((W, hh), pygame.SRCALPHA)
    for y in range(hh):
        pygame.draw.line(grad, (*lerp_col((34, 74, 102), (8, 20, 36), y / hh), 255), (0, y), (W, y))
    rnd = random.Random(7)
    for _ in range(46):
        x, y = rnd.randint(0, W), rnd.randint(base_y + 8, hh - 4)
        rr = rnd.randint(2, 5)
        shade = rnd.randint(-10, 14)
        pygame.draw.ellipse(grad, (46 + shade, 88 + shade, 116 + shade, 255), (x, y, rr * 2, rr))
    grad.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.aalines(grad, (140, 205, 225), False, wave)
    return grad


RAYS = build_rays()
VIGNETTE = build_vignette()
SAND = build_sand()
FLASH = pygame.Surface((W, 170), pygame.SRCALPHA)
for _y in range(170):
    pygame.draw.line(FLASH, (255, 60, 70, int(120 * (_y / 170) ** 2)), (0, _y), (W, _y))
MENU_DIM = pygame.Surface((W, H), pygame.SRCALPHA)
for _y in range(H):
    pygame.draw.line(MENU_DIM, (4, 14, 32, int(lerp(120, 170, _y / H))), (0, _y), (W, _y))
FADE_SURF = pygame.Surface((W, H))
FADE_SURF.fill(C_NAVY)


# =========================================================================
# HIGH SCORE
# =========================================================================
def load_high_score():
    try:
        with open(HIGHSCORE_FILE, "r", encoding="utf-8") as f:
            return max(0, int(json.load(f).get("high_score", 0)))
    except Exception:
        return 0


def save_high_score(value):
    try:
        tmp = HIGHSCORE_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"high_score": int(value)}, f)
        os.replace(tmp, HIGHSCORE_FILE)
    except OSError:
        pass  # saving is a nice-to-have; never crash the game because of it


# =========================================================================
# GAME
# =========================================================================
class Game:
    # ---- layout rects (used for both drawing and click detection) ----------
    PLAY_BTN = pygame.Rect(W // 2 - 120, 508, 240, 50)
    ARROW_L = (46, 262)
    ARROW_R = (W - 46, 262)
    CARD_L = pygame.Rect(90, 172, 150, 180)
    CARD_R = pygame.Rect(W - 240, 172, 150, 180)
    GO_PANEL = pygame.Rect(170, 120, 460, 360)
    GO_AGAIN = pygame.Rect(186, 404, 200, 48)
    GO_MENU = pygame.Rect(414, 404, 200, 48)
    PAUSE_PANEL = pygame.Rect(W // 2 - 190, 190, 380, 220)
    PAUSE_RESUME = pygame.Rect(W // 2 - 160, 330, 150, 46)
    PAUSE_MENU = pygame.Rect(W // 2 + 10, 330, 150, 46)

    def __init__(self):
        self.state = "MENU"
        self.sel = 0
        self.carousel = 0.0
        self.frame = 0
        self.mouse = (0, 0)
        self.hand = False
        self.fade = 255
        self.high_score = load_high_score()
        self.visuals = [FishVisual(c) for c in CHARACTERS]
        self.particles = []
        self.popups = []
        self.go_timer = 0
        self.new_record = False
        rnd = random.Random(3)
        self.amb_bubbles = [
            {"x": rnd.uniform(0, W), "y": rnd.uniform(0, H), "r": rnd.randint(3, 9),
             "v": rnd.uniform(0.25, 0.8), "ph": rnd.uniform(0, 6.28), "a": rnd.randint(60, 150)}
            for _ in range(22)
        ]
        self.snow = [
            {"x": rnd.uniform(0, W), "y": rnd.uniform(0, H), "v": rnd.uniform(0.1, 0.4),
             "dx": rnd.uniform(-0.15, 0.15), "b": rnd.randint(70, 150)}
            for _ in range(48)
        ]
        self.weeds = []
        for x, hgt in [(18, 120), (46, 92), (78, 132), (108, 84), (238, 70), (548, 62),
                       (690, 90), (722, 128), (752, 100), (782, 118)]:
            self.weeds.append({"x": x, "h": hgt, "ph": rnd.uniform(0, 6.28), "w": rnd.randint(9, 14),
                               "col": random.choice([(14, 72, 90), (18, 88, 98), (10, 60, 82), (22, 96, 100)])})
        self.bg_fish = [
            {"x": rnd.uniform(0, W), "y": rnd.uniform(120, 400), "v": rnd.uniform(0.35, 0.8) * rnd.choice([-1, 1]),
             "idx": i % 3, "s": rnd.uniform(0.55, 0.8), "ph": rnd.uniform(0, 6.28)}
            for i in range(4)
        ]
        self.reset_run()

    # ------------------------------------------------------------------ state
    def reset_run(self):
        self.px = W / 2 - PLAYER_W / 2
        self.py = PLAYER_START_Y
        self.facing = "right"
        self.pellets = [self.new_pellet() for _ in range(NUM_PELLETS)]
        self.powerups = []
        self.score = 0
        self.hp = 100
        self.level = 1
        self.disp_score = 0.0
        self.disp_hp = 100.0
        self.ghost_hp = 100.0
        self.magnet = 0
        self.boost = 0
        self.pu_timer = random.randint(*POWERUP_SPAWN_RANGE) // 2
        self.banner = 0
        self.flash = 0
        self.hp_shake = 0
        self.bubble_cd = 0
        self.record_popped = False
        self.moving = False
        self.new_record = False

    @staticmethod
    def new_pellet():
        return {"x": random.randint(50, W - 50), "y": random.randint(-180, -30), "r": PELLET_R}

    def set_state(self, s):
        self.state = s
        self.fade = 255

    def start_game(self):
        self.reset_run()
        self.set_state("PLAYING")

    def go_menu(self):
        self.set_state("MENU")

    def finish_run(self):
        self.hp = 0
        self.new_record = self.score > self.high_score and self.score > 0
        if self.new_record:
            self.high_score = self.score
            save_high_score(self.high_score)
        self.go_timer = 0
        self.set_state("GAMEOVER")
        for _ in range(26):
            self.add_bubble(self.px + 60, self.py + 40, spread=40)

    def on_quit(self):
        if self.state == "PLAYING" and self.score > self.high_score:
            self.high_score = self.score
            save_high_score(self.high_score)

    # ---------------------------------------------------------------- events
    def cycle(self, d):
        self.sel = (self.sel + d) % len(CHARACTERS)

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.on_quit()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.state == "MENU":
                if self.PLAY_BTN.collidepoint(pos):
                    self.start_game()
                elif self.CARD_L.collidepoint(pos) or math.dist(pos, self.ARROW_L) < 26:
                    self.cycle(-1)
                elif self.CARD_R.collidepoint(pos) or math.dist(pos, self.ARROW_R) < 26:
                    self.cycle(1)
            elif self.state == "GAMEOVER" and self.go_timer >= 20:
                if self.GO_AGAIN.collidepoint(pos):
                    self.start_game()
                elif self.GO_MENU.collidepoint(pos):
                    self.go_menu()
            elif self.state == "PAUSED":
                if self.PAUSE_RESUME.collidepoint(pos):
                    self.state = "PLAYING"
                elif self.PAUSE_MENU.collidepoint(pos):
                    self.on_quit()
                    self.go_menu()
        elif event.type == pygame.KEYDOWN:
            k = event.key
            if self.state == "MENU":
                if k in (pygame.K_LEFT, pygame.K_a):
                    self.cycle(-1)
                elif k in (pygame.K_RIGHT, pygame.K_d):
                    self.cycle(1)
                elif k in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                    self.start_game()
            elif self.state == "PLAYING":
                if k in (pygame.K_ESCAPE, pygame.K_p):
                    self.state = "PAUSED"
            elif self.state == "PAUSED":
                if k in (pygame.K_ESCAPE, pygame.K_p, pygame.K_RETURN, pygame.K_SPACE):
                    self.state = "PLAYING"
                elif k == pygame.K_m:
                    self.go_menu()
            elif self.state == "GAMEOVER" and self.go_timer >= 20:
                if k in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                    self.start_game()
                elif k in (pygame.K_ESCAPE, pygame.K_m):
                    self.go_menu()

    # --------------------------------------------------------------- effects
    def add_bubble(self, x, y, spread=6, vx=0.0):
        self.particles.append({
            "k": "bubble", "x": x + random.uniform(-spread, spread), "y": y + random.uniform(-spread / 2, spread / 2),
            "vx": vx + random.uniform(-0.35, 0.35), "vy": -random.uniform(0.7, 1.7),
            "r": random.choice([2, 3, 3, 4, 5, 6]), "life": random.randint(55, 120), "max": 120,
            "ph": random.uniform(0, 6.28)})

    def add_sparks(self, x, y, color, n=10, speed=3.2):
        for _ in range(n):
            a = random.uniform(0, math.tau)
            sp = random.uniform(0.6, speed)
            self.particles.append({
                "k": "spark", "x": x, "y": y, "vx": math.cos(a) * sp, "vy": math.sin(a) * sp - 0.6,
                "r": random.uniform(2.5, 5), "life": random.randint(18, 34), "max": 34, "col": color, "ph": 0})

    def add_popup(self, txt, x, y, color, font="semiL", life=44):
        self.popups.append({"t": txt, "x": x, "y": y, "c": color, "f": font, "life": life, "max": life})

    # ---------------------------------------------------------------- update
    def fall_speed(self):
        return BASE_FALL_SPEED + (self.level - 1) * LEVEL_SPEED_STEP

    def update(self, keys):
        self.frame += 1
        self.update_ambient()
        self.update_effects()

        if self.fade > 0:
            self.fade = max(0, self.fade - 16)

        if self.state == "MENU":
            d = ((self.sel - self.carousel + 1.5) % 3) - 1.5
            self.carousel = (self.carousel + d * 0.16) % 3
            if abs(d) < 0.002:
                self.carousel = float(self.sel)
        elif self.state == "GAMEOVER":
            self.go_timer += 1
        elif self.state == "PLAYING":
            self.update_play(keys)

    def update_ambient(self):
        for b in self.amb_bubbles:
            b["y"] -= b["v"]
            b["x"] += math.sin(self.frame * 0.02 + b["ph"]) * 0.25
            if b["y"] < -20:
                b["y"] = H + 10
                b["x"] = random.uniform(0, W)
        for s in self.snow:
            s["y"] += s["v"]
            s["x"] += s["dx"]
            if s["y"] > H:
                s["y"] = -4
                s["x"] = random.uniform(0, W)
        for f in self.bg_fish:
            f["x"] += f["v"]
            if f["v"] > 0 and f["x"] > W + 160:
                f["x"] = -160
            elif f["v"] < 0 and f["x"] < -160:
                f["x"] = W + 160

    def update_effects(self):
        for p in self.particles:
            p["life"] -= 1
            if p["k"] == "bubble":
                p["x"] += p["vx"] + math.sin(self.frame * 0.1 + p["ph"]) * 0.3
                p["y"] += p["vy"]
                p["vy"] *= 1.002
            else:
                p["x"] += p["vx"]
                p["y"] += p["vy"]
                p["vx"] *= 0.93
                p["vy"] = p["vy"] * 0.93 + 0.07
        self.particles = [p for p in self.particles if p["life"] > 0 and -30 < p["y"] < H + 30]
        for q in self.popups:
            q["life"] -= 1
            q["y"] -= 0.8
        self.popups = [q for q in self.popups if q["life"] > 0]
        self.disp_score += (self.score - self.disp_score) * 0.2
        if abs(self.score - self.disp_score) < 0.5:
            self.disp_score = float(self.score)
        self.disp_hp += (self.hp - self.disp_hp) * 0.16
        if self.ghost_hp > self.hp:
            self.ghost_hp = max(self.hp, self.ghost_hp - 0.45)
        else:
            self.ghost_hp = float(self.hp)
        if self.flash > 0:
            self.flash -= 1
        if self.hp_shake > 0:
            self.hp_shake -= 1
        if self.banner > 0:
            self.banner -= 1

    def update_play(self, keys):
        speed = PLAYER_SPEED * (SPEED_MULT if self.boost > 0 else 1.0)
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1
            self.facing = "left"
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1
            self.facing = "right"
        self.px += dx * speed
        self.px = max(25, min(W - PLAYER_W - 25, self.px))
        self.moving = dx != 0

        # swim bubbles (from the mouth) + speed streaks
        self.bubble_cd -= 1
        head_x = self.px + (104 if self.facing == "right" else 16)
        head_y = self.py + 40
        if self.moving and self.bubble_cd <= 0:
            for _ in range(random.choice([1, 1, 2])):
                self.add_bubble(head_x, head_y, spread=3, vx=0.4 * dx)
            self.bubble_cd = 3 if self.boost > 0 else 5
        elif not self.moving and self.bubble_cd <= -90:
            self.add_bubble(head_x, head_y, spread=2)
            self.bubble_cd = 0
        if self.boost > 0 and self.moving and self.frame % 2 == 0:
            tail_x = self.px + (14 if self.facing == "right" else 106)
            self.add_sparks(tail_x, self.py + 38 + random.uniform(-14, 14), (255, 214, 70), 1, 1.2)

        # difficulty (same rule as the original: +1 level every 100 points)
        new_level = self.score // 100 + 1
        if new_level > self.level:
            self.level = new_level
            self.banner = 110
        fall = self.fall_speed()

        rect = pygame.Rect(self.px + 15, self.py + 10, PLAYER_W - 30, PLAYER_H - 20)
        cx, cy = self.px + PLAYER_W / 2, self.py + PLAYER_H / 2

        for food in self.pellets:
            pulled = False
            if self.magnet > 0:
                d = math.hypot(cx - food["x"], cy - food["y"])
                if d < MAGNET_RADIUS and food["y"] > -20:
                    step = min(d, MAGNET_PULL)
                    if d > 0:
                        food["x"] += (cx - food["x"]) / d * step
                        food["y"] += (cy - food["y"]) / d * step
                    pulled = True
            if not pulled:
                food["y"] += fall
            frect = pygame.Rect(food["x"] - food["r"], food["y"] - food["r"], food["r"] * 2, food["r"] * 2)
            if rect.colliderect(frect):
                self.score += POINTS_PER_PELLET
                self.hp = min(100, self.hp + HP_GAIN)
                self.add_sparks(food["x"], food["y"], (255, 170, 90), 9)
                self.add_popup(f"+{POINTS_PER_PELLET}", food["x"], food["y"] - 12, C_GOLD)
                food.update(self.new_pellet())
            elif food["y"] > MISS_LINE:
                self.hp -= HP_LOSS
                self.hp_shake = 16
                self.flash = 18
                for _ in range(5):
                    self.add_bubble(food["x"], MISS_LINE + 6, spread=8)
                self.add_popup(f"-{HP_LOSS}", food["x"], MISS_LINE - 14, C_CORAL)
                food.update(self.new_pellet())

        # power-ups: fall together with the pellets
        self.pu_timer -= 1
        if self.pu_timer <= 0 and len(self.powerups) < 2:
            weights = {"magnet": 1.0, "speed": 1.0,
                       "heal": 0.35 if self.hp >= 90 else (2.0 if self.hp < 50 else 1.0)}
            kind = random.choices(list(weights), list(weights.values()))[0]
            self.powerups.append({"kind": kind, "x": random.randint(60, W - 60), "y": -30,
                                  "ph": random.uniform(0, 6.28)})
            self.pu_timer = random.randint(*POWERUP_SPAWN_RANGE)
        for pu in list(self.powerups):
            pu["y"] += fall
            prect = pygame.Rect(pu["x"] - POWERUP_R, pu["y"] - POWERUP_R, POWERUP_R * 2, POWERUP_R * 2)
            if rect.colliderect(prect):
                self.collect_powerup(pu)
                self.powerups.remove(pu)
            elif pu["y"] > MISS_LINE:
                for _ in range(8):
                    self.add_bubble(pu["x"], MISS_LINE, spread=10)
                self.powerups.remove(pu)

        if self.magnet > 0:
            self.magnet -= 1
        if self.boost > 0:
            self.boost -= 1

        if self.score > self.high_score and self.high_score > 0 and not self.record_popped:
            self.record_popped = True
            self.add_popup("NEW BEST!", W / 2, 140, C_GOLD, "h2", 80)

        if self.hp <= 0:
            self.finish_run()

    def collect_powerup(self, pu):
        kind = pu["kind"]
        tint = POWERUPS[kind]["tint"]
        x, y = pu["x"], pu["y"]
        self.add_sparks(x, y, tint, 16, 4.2)
        for _ in range(6):
            self.add_bubble(x, y, spread=10)
        if kind == "magnet":
            self.magnet = MAGNET_FRAMES
            self.add_popup("MAGNET!", self.px + 60, self.py - 14, tint, "semiL", 60)
        elif kind == "speed":
            self.boost = SPEED_FRAMES
            self.add_popup("SPEED BOOST!", self.px + 60, self.py - 14, tint, "semiL", 60)
        else:
            gained = min(HEAL_AMOUNT, 100 - self.hp)
            self.hp = min(100, self.hp + HEAL_AMOUNT)
            self.add_popup(f"+{HEAL_AMOUNT} HP", self.px + 60, self.py - 14, tint, "semiL", 60)

    # ------------------------------------------------------------------ draw
    def draw(self):
        self.hand = False
        t = self.frame / 60
        self.draw_background(t)
        if self.state != "MENU":
            self.draw_items(t)
        screen.blit(SAND, (0, H - 64))
        if self.state == "MENU":
            self.draw_bg_fish(t)
        else:
            self.draw_player(t)
        self.draw_particles()
        screen.blit(VIGNETTE, (0, 0))
        if self.flash > 0 and self.state in ("PLAYING", "PAUSED"):
            FLASH.set_alpha(int(255 * self.flash / 18))
            screen.blit(FLASH, (0, H - 170))

        if self.state == "MENU":
            self.draw_menu(t)
        elif self.state in ("PLAYING", "PAUSED"):
            self.draw_hud(t)
            if self.state == "PAUSED":
                self.draw_pause(t)
        elif self.state == "GAMEOVER":
            self.draw_gameover(t)

        if self.fade > 0:
            FADE_SURF.set_alpha(self.fade)
            screen.blit(FADE_SURF, (0, 0))

    # ---- world ---------------------------------------------------------------
    def draw_background(self, t):
        screen.blit(BG_IMAGE, (0, 0))
        RAYS.set_alpha(int(170 + 60 * math.sin(t * 0.5)))
        screen.blit(RAYS, (-80 + math.sin(t * 0.25) * 34, 0))
        for s in self.snow:
            c = clamp(s["b"] + int(math.sin(t * 2 + s["x"]) * 25), 40, 170)
            pygame.draw.circle(screen, (c * 0.6, c * 0.85, c), (int(s["x"]), int(s["y"])), 1)
        for b in self.amb_bubbles:
            spr = bubble_sprite(b["r"])
            spr.set_alpha(b["a"])
            screen.blit(spr, spr.get_rect(center=(b["x"], b["y"])))
        # seaweed (dark & soft so it never competes with the gameplay)
        for w in self.weeds:
            self.draw_weed(w, t)

    @staticmethod
    def draw_weed(w, t):
        n = 7
        left, right = [], []
        for i in range(n + 1):
            k = i / n
            sway = math.sin(t * 1.3 + w["ph"] + k * 2.2) * 14 * k
            x = w["x"] + sway
            y = H - 40 - k * w["h"]
            half = w["w"] * (1 - k) ** 0.8 * 0.5 + 0.6
            left.append((x - half, y))
            right.append((x + half, y))
        poly = left + right[::-1]
        pygame.draw.polygon(screen, w["col"], poly)
        pygame.draw.aalines(screen, lerp_col(w["col"], (60, 160, 160), 0.25), False, left)

    def draw_items(self, t):
        for food in self.pellets:
            screen.blit(PELLET_SPRITE, (int(food["x"]) - 26, int(food["y"]) - 26))
        for pu in self.powerups:
            spr = powerup_sprite(pu["kind"])
            bob = math.sin(t * 3 + pu["ph"]) * 3
            sway = math.sin(t * 2 + pu["ph"]) * 2
            screen.blit(spr, (pu["x"] - 40 + sway, pu["y"] - 40 + bob))

    def draw_fish_sprite(self, vis, size, pos, facing, glow_alpha=255, alpha=255, scale=1.0):
        img, glow, pad = vis.get(size, facing)
        if scale != 1.0:
            nw, nh = int(img.get_width() * scale), int(img.get_height() * scale)
            img = pygame.transform.smoothscale(img, (nw, nh))
            gw, gh = int(glow.get_width() * scale), int(glow.get_height() * scale)
            glow = pygame.transform.smoothscale(glow, (gw, gh))
            pad = int(pad * scale)
        x, y = pos
        glow.set_alpha(int(glow_alpha * alpha / 255))
        screen.blit(glow, (x - pad, y - pad))
        img.set_alpha(alpha)
        screen.blit(img, (x, y))
        img.set_alpha(255)
        glow.set_alpha(255)

    def draw_player(self, t):
        vis = self.visuals[self.sel]
        bob = math.sin(self.frame * 0.08) * 3
        cx, cy = self.px + PLAYER_W / 2, self.py + PLAYER_H / 2 + bob
        # power-up aura
        for kind, frames in (("magnet", self.magnet), ("speed", self.boost)):
            if frames > 0:
                tint = POWERUPS[kind]["tint"]
                fade = clamp(frames / 40, 0, 1)
                pulse = 0.75 + 0.25 * math.sin(t * 7)
                g = radial_glow(92, tint, 150, 1.7)
                g.set_alpha(int(255 * fade * pulse))
                screen.blit(g, (cx - 92, cy - 92))
        if self.magnet > 0:
            self.draw_magnet_field(cx, cy, t)
        pulse = 0.88 + 0.12 * math.sin(t * 3)
        self.draw_fish_sprite(vis, (PLAYER_W, PLAYER_H), (self.px, self.py + bob), self.facing,
                              glow_alpha=int(255 * pulse))

    _field = None

    def draw_magnet_field(self, cx, cy, t):
        if Game._field is None:
            R = MAGNET_RADIUS + 12
            s = pygame.Surface((R * 2, R * 2), pygame.SRCALPHA)
            for r in range(R, 0, -1):
                edge = math.exp(-(((r - MAGNET_RADIUS) / 5.0) ** 2)) * 70
                fill = 10 if r < MAGNET_RADIUS else 0
                pygame.draw.circle(s, (210, 150, 255, int(edge + fill)), (R, R), r)
            Game._field = s
        fade = clamp(self.magnet / 30, 0, 1)
        Game._field.set_alpha(int(255 * fade * (0.7 + 0.3 * math.sin(t * 5))))
        R = MAGNET_RADIUS + 12
        screen.blit(Game._field, (cx - R, cy - R))
        spark = radial_glow(9, (230, 190, 255), 255, 1.4)
        for i in range(10):
            a = t * 1.4 + i * math.tau / 10
            screen.blit(spark, (cx + math.cos(a) * MAGNET_RADIUS - 9, cy + math.sin(a) * MAGNET_RADIUS - 9))
        for food in self.pellets:
            d = math.hypot(cx - food["x"], cy - food["y"])
            if d < MAGNET_RADIUS and food["y"] > -20:
                pygame.draw.aaline(screen, (196, 150, 255), (food["x"], food["y"]), (cx, cy))

    def draw_bg_fish(self, t):
        for f in self.bg_fish:
            vis = self.visuals[f["idx"]]
            facing = "right" if f["v"] > 0 else "left"
            size = (PLAYER_W, PLAYER_H)
            y = f["y"] + math.sin(t * 1.4 + f["ph"]) * 8
            self.draw_fish_sprite(vis, size, (f["x"], y), facing, glow_alpha=140, alpha=120, scale=f["s"])

    def draw_particles(self):
        for p in self.particles:
            if p["k"] == "bubble":
                spr = bubble_sprite(p["r"])
                spr.set_alpha(int(235 * min(1, p["life"] / 28)))
                screen.blit(spr, spr.get_rect(center=(p["x"], p["y"])))
            else:
                g = radial_glow(max(3, int(p["r"] * 2.4)), p["col"], 255, 1.3)
                g.set_alpha(int(255 * p["life"] / p["max"]))
                screen.blit(g, g.get_rect(center=(p["x"], p["y"])))
        for q in self.popups:
            a = int(255 * min(1, q["life"] / (q["max"] * 0.45)))
            pop = ease_out_cubic(min(1, (q["max"] - q["life"]) / 10))
            text(screen, q["t"], F[q["f"]], q["c"], (q["x"], q["y"]), "center", alpha=a)

    # ---- HUD -----------------------------------------------------------------
    def draw_hud(self, t):
        # ---- score panel (left)
        screen.blit(panel(238, 66, 22, (6, 22, 46, 175), (110, 205, 240, 110)), (20, 16))
        text(screen, "SCORE", F["label"], C_MUTED, (42, 26), spacing=3)
        text(screen, fmt(round(self.disp_score)), F["num"], C_WHITE, (42, 40))
        # level badge
        bx, by = 222, 49
        pulse = 1 + (0.12 * math.sin(self.banner * 0.5) if self.banner > 60 else 0)
        screen.blit(radial_glow(36, (255, 190, 80), 130, 1.8), (bx - 36, by - 36))
        r = int(23 * pulse)
        pygame.draw.circle(screen, (255, 214, 120), (bx, by), r + 2)
        pygame.draw.circle(screen, (240, 140, 50), (bx, by), r)
        pygame.draw.circle(screen, (255, 176, 80), (bx, by - 2), r - 4)
        text(screen, "LV", F["label"], (120, 52, 10), (bx, by - 11), "center", shadow=False)
        text(screen, str(self.level), F["btn"], C_WHITE, (bx, by + 5), "center")
        # best chip
        best = max(self.high_score, self.score)
        screen.blit(panel(150, 28, 14, (6, 22, 46, 160), (255, 208, 90, 90), 24), (20, 88))
        screen.blit(star_sprite(16, C_GOLD), (32, 94))
        text(screen, f"BEST  {fmt(best)}", F["semi"], C_GOLD, (54, 94))

        # ---- HP panel (right)
        sx = math.sin(self.frame * 2.4) * self.hp_shake * 0.45
        px0, py0 = W - 20 - 248 + sx, 16
        screen.blit(panel(248, 66, 22, (6, 22, 46, 175),
                          (255, 110, 120, 170) if self.hp < 30 and self.frame % 30 < 15 else (110, 205, 240, 110)),
                    (px0, py0))
        hcol = hp_color(self.hp)
        beat = 1 + 0.13 * math.sin(t * (11 if self.hp < 30 else 4.2))
        hs = int(30 * beat)
        heart = heart_sprite(30, lerp_col((255, 96, 112), hcol, 0.0 if self.hp < 30 else 0.0))
        heart = pygame.transform.smoothscale(heart, (hs, hs))
        screen.blit(heart, heart.get_rect(center=(px0 + 30, py0 + 36)))
        text(screen, "VITALITY", F["label"], C_MUTED, (px0 + 64, py0 + 12), spacing=3)
        text(screen, f"{max(0, round(self.hp))}/100", F["semi"], C_WHITE, (px0 + 228, py0 + 9), "topright")
        self.draw_hp_bar(pygame.Rect(int(px0 + 64), py0 + 34, 166, 18))

        # ---- active power-ups
        y = 98
        for kind, frames, total in (("magnet", self.magnet, MAGNET_FRAMES), ("speed", self.boost, SPEED_FRAMES)):
            if frames > 0:
                self.draw_effect_chip(kind, frames, total, (W - 20 - 170, y))
                y += 42

        if self.banner > 0:
            self.draw_level_banner()

    def draw_hp_bar(self, rect):
        w, h = rect.size
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(s, (4, 12, 28, 235), (0, 0, w, h), border_radius=h // 2)
        gw = int(w * clamp(self.ghost_hp, 0, 100) / 100)
        if gw > h // 2:
            pygame.draw.rect(s, (255, 235, 235, 150), (0, 0, gw, h), border_radius=h // 2)
        fw = int(w * clamp(self.disp_hp, 0, 100) / 100)
        if fw > 4:
            col = hp_color(self.disp_hp)
            f = pygame.Surface((fw, h), pygame.SRCALPHA)
            for y in range(h):
                pygame.draw.line(f, (*lerp_col(lerp_col(col, C_WHITE, 0.28), lerp_col(col, (0, 20, 30), 0.25), y / h), 255),
                                 (0, y), (fw, y))
            m = pygame.Surface((fw, h), pygame.SRCALPHA)
            pygame.draw.rect(m, (255, 255, 255, 255), (0, 0, fw, h), border_radius=h // 2)
            f.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            s.blit(f, (0, 0))
            pygame.draw.rect(s, (255, 255, 255, 90), (4, 2, max(0, fw - 8), 4), border_radius=2)
        for q in (25, 50, 75):
            xq = int(w * q / 100)
            pygame.draw.line(s, (255, 255, 255, 40), (xq, 3), (xq, h - 4))
        pygame.draw.rect(s, (255, 255, 255, 120), (0, 0, w, h), width=2, border_radius=h // 2)
        screen.blit(s, rect.topleft)

    def draw_effect_chip(self, kind, frames, total, pos):
        x, y = pos
        tint = POWERUPS[kind]["tint"]
        screen.blit(panel(170, 34, 17, (6, 22, 46, 175), (*tint, 150), 28), (x, y))
        screen.blit(powerup_sprite(kind, 44), (x - 6, y - 5))
        text(screen, POWERUPS[kind]["label"], F["label"], tint, (x + 40, y + 5), spacing=2)
        text(screen, f"{frames / 60:.1f}s", F["label"], C_WHITE, (x + 158, y + 5), "topright")
        bar = pygame.Rect(x + 40, y + 21, 118, 6)
        pygame.draw.rect(screen, (4, 12, 28), bar, border_radius=3)
        fw = int(bar.w * frames / total)
        if fw > 2:
            pygame.draw.rect(screen, tint, (bar.x, bar.y, fw, bar.h), border_radius=3)

    def draw_level_banner(self):
        total = 110
        k = (total - self.banner) / total
        sc = ease_out_back(min(1, k * 7)) if k < 0.14 else 1.0
        a = int(255 * clamp(self.banner / 26, 0, 1))
        surf = glow_text(F["h1"], f"LEVEL {self.level}", (255, 240, 170), (255, 170, 60), (255, 160, 50))
        w, h = surf.get_size()
        surf = pygame.transform.smoothscale(surf, (max(1, int(w * sc)), max(1, int(h * sc))))
        surf.set_alpha(a)
        screen.blit(surf, surf.get_rect(center=(W // 2, 190)))
        text(screen, "Pellets fall faster!", F["semi"], C_TEXT, (W // 2, 232), "center", alpha=int(a * 0.9))

    # ---- menu -----------------------------------------------------------------
    def hover(self, rect_or_circle):
        if isinstance(rect_or_circle, pygame.Rect):
            h = rect_or_circle.collidepoint(self.mouse)
        else:
            (cx, cy), r = rect_or_circle
            h = math.dist(self.mouse, (cx, cy)) <= r
        if h:
            self.hand = True
        return h

    def draw_menu(self, t):
        screen.blit(MENU_DIM, (0, 0))

        # title
        ts = glow_text(F["title"], "FEED THE ", (255, 255, 255), (150, 238, 250), (40, 200, 230), 0.9)
        tf = glow_text(F["title"], "FISH", (255, 236, 150), (255, 150, 50), (255, 150, 50), 0.9)
        tw = ts.get_width() + tf.get_width() - 40
        x0 = (W - tw) // 2
        ty = 50 + math.sin(t * 1.6) * 3
        screen.blit(ts, (x0, ty - ts.get_height() // 2))
        screen.blit(tf, (x0 + ts.get_width() - 40, ty - tf.get_height() // 2))
        text(screen, "CATCH THE PELLETS  -  KEEP THE AQUARIUM ALIVE", F["label"], C_MUTED, (W // 2, 100),
             "center", spacing=3)

        # best chip
        r = screen.blit(panel(150, 34, 17, (6, 22, 46, 175), (255, 208, 90, 120), 28), (W - 170, 16))
        screen.blit(star_sprite(18, C_GOLD), (W - 160, 24))
        text(screen, "BEST", F["label"], C_MUTED, (W - 136, 24), spacing=2)
        text(screen, fmt(self.high_score), F["semi"], C_GOLD, (W - 30, 24), "topright")

        # character carousel
        order = sorted(range(3), key=lambda i: -abs(((i - self.carousel + 1.5) % 3) - 1.5))
        for i in order:
            off = ((i - self.carousel + 1.5) % 3) - 1.5
            self.draw_card(i, off, t)

        circle_button(screen, self.ARROW_L, 24, self.hover((self.ARROW_L, 26)), "left")
        circle_button(screen, self.ARROW_R, 24, self.hover((self.ARROW_R, 26)), "right")
        self.hover(self.CARD_L)
        self.hover(self.CARD_R)

        # page dots
        widths = [26 if i == self.sel else 8 for i in range(3)]
        x = W // 2 - (sum(widths) + 12 * 2) // 2
        for i, w in enumerate(widths):
            pygame.draw.rect(screen, C_AQUA if i == self.sel else (70, 110, 140), (x, 398, w, 8), border_radius=4)
            x += w + 12

        # power-up legend
        text(screen, "POWER-UPS", F["label"], C_MUTED, (W // 2, 428), "center", spacing=4)
        screen.blit(panel(640, 58, 20, (6, 22, 46, 170), (110, 205, 240, 90), 28), (80, 440))
        for n, kind in enumerate(("magnet", "speed", "heal")):
            ix = 80 + 20 + n * 208
            screen.blit(powerup_sprite(kind, 52), (ix - 4, 443))
            text(screen, POWERUPS[kind]["label"], F["semi"], POWERUPS[kind]["tint"], (ix + 54, 452), spacing=2)
            text(screen, POWERUPS[kind]["desc"], F["bodyS"], C_TEXT, (ix + 54, 472), shadow=False)

        # play button
        hv = self.hover(self.PLAY_BTN)
        pulse = int(math.sin(t * 3) * 3)
        r = self.PLAY_BTN.inflate(pulse if not hv else 8, 0)
        draw_button(screen, r, "PLAY", hv, "primary")
        text(screen, "<  >  or  A  D  to choose   -   ENTER to play", F["label"], C_MUTED, (W // 2, 580),
             "center", spacing=1)

    def draw_card(self, i, off, t):
        a = abs(off)
        k = min(a, 1.0)
        cw, ch = int(lerp(272, 150, k)), int(lerp(252, 180, k))
        cx = W // 2 + off * 240
        cy = 262
        selected = a < 0.5
        if k < 0.85:
            g = radial_glow(200, C_AQUA, 80, 1.7)
            g.set_alpha(int(255 * (1 - k)))
            screen.blit(g, (cx - 200, cy - 200))
        fill = (10, 30, 58, int(lerp(205, 120, k)))
        border = (*lerp_col((90, 235, 245), (120, 170, 200), k), int(lerp(230, 90, k)))
        p = panel(cw, ch, 26, fill, border, 40 if k < 0.5 else 22, cache=False)
        screen.blit(p, (cx - cw // 2, cy - ch // 2))

        vis = self.visuals[i]
        base = (180, 112)
        scale = lerp(1.0, 0.56, k)
        bob = math.sin(t * 2 + i) * 4 * (1 - k)
        img, _, pad = vis.get(base, "right")
        fx = cx - img.get_width() * scale / 2
        fy = cy - ch // 2 + (24 if k < 0.5 else 30) + bob if k < 0.5 else cy - 56 * scale + bob
        if k < 0.5:
            fy = cy - ch // 2 + 28 + bob
        self.draw_fish_sprite(vis, base, (fx, fy), "right", glow_alpha=255,
                              alpha=int(lerp(255, 150, k)), scale=scale)
        if k < 0.9:
            ta = int(255 * (1 - k) ** 1.5)
            data = CHARACTERS[i]
            text(screen, data["name"], F["card"], C_WHITE, (cx, cy + 40), "center", alpha=ta)
            for ln, line in enumerate(wrap_text(data["desc"], F["body"], cw - 44)):
                text(screen, line, F["body"], C_TEXT, (cx, cy + 74 + ln * 20), "center", shadow=False, alpha=ta)

    # ---- pause ---------------------------------------------------------------
    def draw_pause(self, t):
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((3, 10, 26, 150))
        screen.blit(dim, (0, 0))
        screen.blit(panel(self.PAUSE_PANEL.w, self.PAUSE_PANEL.h, 28, (8, 26, 52, 215), (110, 210, 245, 140), 40),
                    self.PAUSE_PANEL.topleft)
        title = glow_text(F["h1"], "PAUSED", (255, 255, 255), (150, 238, 250), (40, 200, 230), 0.8)
        screen.blit(title, title.get_rect(center=(W // 2, 250)))
        text(screen, "Take a breath - the fish will wait.", F["body"], C_MUTED, (W // 2, 296), "center")
        draw_button(screen, self.PAUSE_RESUME, "RESUME", self.hover(self.PAUSE_RESUME), "primary", F["semiL"])
        draw_button(screen, self.PAUSE_MENU, "MENU", self.hover(self.PAUSE_MENU), "secondary", F["semiL"])

    # ---- game over --------------------------------------------------------------
    def draw_gameover(self, t):
        k = clamp(self.go_timer / 24, 0, 1)
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((3, 8, 20, int(190 * k)))
        screen.blit(dim, (0, 0))

        P = self.GO_PANEL
        ox, oy = P.x, P.y - 40
        layer = pygame.Surface((P.w, P.h + 80), pygame.SRCALPHA)

        def rel(r):
            return r.move(-ox, -oy)

        layer.blit(panel(P.w, P.h, 30, (8, 22, 46, 232), (255, 110, 100, 150), 36), (0, 40))
        title = glow_text(F["h1"], "GAME OVER", (255, 170, 150), (255, 76, 96), (255, 70, 90), 0.8)
        layer.blit(title, title.get_rect(center=(P.w // 2, 40 + 52)))
        text(layer, "Your aquarium ran out of health!", F["body"], C_MUTED, (P.w // 2, 40 + 100), "center")
        text(layer, "FINAL SCORE", F["label"], C_MUTED, (P.w // 2, 40 + 134), "center", spacing=4)
        shown = int(self.score * ease_out_cubic(clamp(self.go_timer / 50, 0, 1)))
        num = glow_text(F["numL"], fmt(shown), (255, 244, 190), (255, 184, 60), (255, 170, 50), 0.7)
        layer.blit(num, num.get_rect(center=(P.w // 2, 40 + 180)))

        chips = [("LEVEL", str(self.level), C_AQUA), ("BEST", fmt(self.high_score), C_GOLD)]
        for n, (lab, val, col) in enumerate(chips):
            cx = P.w // 2 + (-86 if n == 0 else 86)
            layer.blit(panel(160, 36, 18, (4, 16, 34, 200), (*col, 110), 20), (cx - 80, 40 + 232))
            text(layer, lab, F["label"], C_MUTED, (cx - 66, 40 + 243), spacing=2)
            text(layer, val, F["semiL"], col, (cx + 70, 40 + 239), "topright")

        if self.new_record:
            pulse = 1 + 0.04 * math.sin(t * 6)
            rw, rh = int(250 * pulse), int(38 * pulse)
            rr = pygame.Rect(0, 0, rw, rh)
            rr.center = (P.w // 2, 40)
            layer.blit(radial_glow(130, C_GOLD, 80, 1.6), (rr.centerx - 130, rr.centery - 130))
            layer.blit(button_surface(250, 38, "accent", False), (rr.x - 24 + (rw - 250) // 2, rr.y - 24 + (rh - 38) // 2))
            layer.blit(star_sprite(20, C_WHITE), (rr.x + 18, rr.centery - 10))
            layer.blit(star_sprite(20, C_WHITE), (rr.right - 38, rr.centery - 10))
            text(layer, "NEW HIGH SCORE!", F["semiL"], (110, 50, 10), rr.center, "center", shadow=False)

        active = self.go_timer >= 20
        draw_button(layer, rel(self.GO_AGAIN), "PLAY AGAIN", active and self.hover(self.GO_AGAIN), "primary", F["btn"])
        draw_button(layer, rel(self.GO_MENU), "MAIN MENU", active and self.hover(self.GO_MENU), "secondary", F["btn"])

        sc = ease_out_back(k)
        if sc < 0.999:
            lw, lh = layer.get_size()
            layer = pygame.transform.smoothscale(layer, (max(1, int(lw * sc)), max(1, int(lh * sc))))
            layer.set_alpha(int(255 * k))
            screen.blit(layer, layer.get_rect(center=(ox + P.w // 2, oy + (P.h + 80) // 2)))
        else:
            screen.blit(layer, (ox, oy))
        if active:
            text(screen, "R / ENTER  play again      ESC / M  main menu", F["label"], C_MUTED,
                 (W // 2, P.bottom + 22), "center", spacing=1)


def hp_color(hp):
    if hp >= 60:
        return (70, 220, 125)
    if hp >= 30:
        return lerp_col((255, 190, 60), (70, 220, 125), (hp - 30) / 30)
    return lerp_col((255, 70, 84), (255, 190, 60), hp / 30)


# =========================================================================
# MAIN LOOP
# =========================================================================
def set_window_icon():
    try:
        img = pygame.image.load(asset("ikan_1.png")).convert_alpha()
        pygame.display.set_icon(pygame.transform.smoothscale(pygame.transform.flip(img, True, False), (32, 20)))
    except Exception:
        pass


def main():
    set_window_icon()
    game = Game()
    cursor_hand = False
    running = True
    while running:
        game.mouse = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.handle_event(event)
                running = False
            else:
                game.handle_event(event)
        game.update(pygame.key.get_pressed())
        game.draw()
        if game.hand != cursor_hand:
            cursor_hand = game.hand
            try:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if cursor_hand else pygame.SYSTEM_CURSOR_ARROW)
            except Exception:
                pass
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
