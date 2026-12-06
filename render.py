#!/usr/bin/env python3
"""Render THE WORLD IN ONE DAY — Saturday, 5 December 2026.
Fresh build for news-image-20261205. 44 stories, 12 regions, 13 scenes,
31 briefs, world map + pins + Europe inset. Deterministic (seeded).
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

random.seed(20261205)

W, H = 1024, 1024
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Palette — newspaper: ink, paper, muted accents (no flat yellow anywhere)
INK = (26, 26, 28)
PAPER = (250, 248, 242)
PAPER_DIM = (244, 241, 233)
RULE = (120, 116, 108)
RED = (168, 32, 26)
NAVY = (24, 42, 68)
GREY = (90, 88, 84)
OCEAN = (196, 214, 224)
LAND = (226, 220, 200)
LAND_DARK = (200, 192, 168)
PIN = (178, 30, 22)


def font(path, size):
    return ImageFont.truetype(path, size)


def vgrad(w, h, top, bottom):
    """Vertical gradient image."""
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return img.resize((w, h))


def hgrad(w, h, left, right):
    img = Image.new("RGB", (w, 1))
    px = img.load()
    for x in range(w):
        t = x / max(1, w - 1)
        px[x, 0] = tuple(int(left[i] + (right[i] - left[i]) * t) for i in range(3))
    return img.resize((w, h))


def add_noise(img, amount=10):
    """Subtle film-grain texture (seeded -> deterministic)."""
    n = Image.effect_noise((img.width, img.height), 28).convert("L")
    return Image.blend(img, Image.merge("RGB", (n, n, n)), amount / 255.0 * 0.35)


def soft_ellipse(base, box, color, blur=8, alpha=140):
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse(box, fill=color + (alpha,))
    ov = ov.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(ov)


def glow(base, cx, cy, r, color, alpha=150):
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (alpha,))
    ov = ov.filter(ImageFilter.GaussianBlur(r // 2 + 4))
    base.alpha_composite(ov)


def clouds(base, y0, y1, n=6, color=(255, 255, 255), alpha=70):
    for _ in range(n):
        cx = random.randint(0, base.width)
        cy = random.randint(y0, y1)
        rx = random.randint(18, 55)
        ry = random.randint(5, 11)
        soft_ellipse(base, [cx - rx, cy - ry, cx + rx, cy + ry], color,
                     blur=6, alpha=alpha)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading=None):
    if leading is None:
        leading = fnt.size + 2
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


# ---------------- World map data (simplified lon/lat outlines) ----------------
NORTH_AMERICA = [(-168, 66), (-162, 60), (-158, 58), (-152, 60), (-147, 61),
    (-141, 60), (-135, 58), (-130, 54), (-127, 50), (-124, 48), (-124, 42),
    (-121, 37), (-117, 33), (-114, 29), (-111, 25), (-108, 23), (-105, 20),
    (-101, 18), (-97, 16), (-94, 17), (-91, 14), (-88, 13), (-85, 11),
    (-83, 9), (-80, 8), (-78, 8), (-80, 10), (-82, 14), (-84, 16),
    (-86, 16), (-88, 18), (-87, 21), (-90, 21), (-91, 19), (-94, 19),
    (-97, 22), (-97, 26), (-93, 30), (-89, 30), (-85, 30), (-82, 28),
    (-81, 26), (-80, 32), (-77, 34), (-75, 37), (-74, 40), (-71, 41),
    (-69, 44), (-66, 45), (-61, 46), (-56, 47), (-54, 48), (-56, 50),
    (-60, 52), (-64, 56), (-68, 58), (-72, 60), (-76, 62), (-80, 64),
    (-85, 66), (-90, 66), (-94, 68), (-100, 69), (-110, 68), (-120, 69),
    (-130, 70), (-140, 70), (-150, 71), (-158, 71), (-165, 68), (-168, 66)]
GREENLAND = [(-58, 64), (-52, 60), (-44, 60), (-40, 64), (-32, 68), (-22, 70),
    (-20, 74), (-25, 76), (-35, 77), (-50, 76), (-58, 74), (-60, 70), (-58, 64)]
SOUTH_AMERICA = [(-80, 8), (-77, 7), (-75, 9), (-72, 11), (-68, 11),
    (-64, 10), (-62, 9), (-60, 8), (-56, 6), (-52, 5), (-50, 0), (-48, -3),
    (-44, -3), (-40, -5), (-37, -6), (-35, -8), (-35, -10), (-37, -13),
    (-39, -16), (-40, -20), (-41, -23), (-46, -24), (-49, -28), (-52, -32),
    (-54, -34), (-58, -38), (-62, -41), (-65, -45), (-67, -49), (-69, -52),
    (-71, -54), (-74, -52), (-74, -48), (-73, -44), (-72, -40), (-72, -35),
    (-71, -30), (-70, -25), (-70, -20), (-71, -17), (-74, -15), (-77, -12),
    (-80, -8), (-81, -5), (-80, -2), (-80, 2), (-78, 6), (-80, 8)]
AFRICA = [(-17.5, 15), (-16, 12), (-13, 8), (-12, 6), (-8, 5), (-4, 5),
    (0, 6), (6, 4), (9, 4), (12, 4), (13, 0), (12, -4), (13, -8), (12, -12),
    (13, -17), (12, -20), (14, -25), (16, -29), (19, -34), (25, -34),
    (28, -33), (32, -29), (35, -24), (38, -18), (40, -12), (41, -8),
    (42, -4), (46, -1), (51, 2), (51, 10), (48, 11), (44, 11), (41, 12),
    (39, 15), (37, 18), (35, 20), (33, 22), (32, 25), (32, 31), (30, 32),
    (28, 32), (25, 32), (22, 33), (19, 33), (15, 32), (11, 34), (10, 37),
    (8, 37), (5, 37), (2, 37), (-1, 35), (-5, 35), (-8, 33), (-10, 31),
    (-13, 28), (-15, 25), (-16, 22), (-17, 19), (-17.5, 15)]
EURASIA = [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (-2, 48), (-4, 49),
    (1, 51), (3, 53), (7, 54), (8, 57), (10, 58), (6, 59), (5, 61), (8, 63),
    (12, 65), (16, 68), (20, 70), (25, 71), (30, 71), (33, 69), (38, 68),
    (44, 68), (50, 69), (56, 69), (62, 69), (68, 70), (73, 72), (78, 72),
    (84, 74), (90, 75), (96, 76), (102, 77), (108, 76), (113, 74),
    (118, 73), (124, 72), (130, 72), (136, 71), (142, 72), (148, 71),
    (154, 70), (160, 69), (166, 67), (172, 66), (178, 65), (178, 62),
    (172, 60), (166, 60), (162, 56), (158, 52), (154, 50), (150, 47),
    (146, 44), (142, 40), (140, 36), (137, 34), (134, 32), (131, 30),
    (127, 28), (125, 25), (122, 23), (120, 20), (118, 18), (115, 15),
    (112, 12), (110, 10), (108, 8), (106, 8), (104, 7), (102, 5), (100, 2),
    (98, 5), (96, 9), (94, 13), (92, 16), (90, 20), (88, 22), (86, 20),
    (84, 18), (82, 16), (80, 14), (78, 11), (77, 8), (75, 9), (73, 13),
    (71, 17), (69, 20), (67, 22), (65, 25), (62, 25), (59, 25), (57, 26),
    (59, 22), (57, 18), (55, 17), (52, 15), (48, 14), (44, 12), (42, 12),
    (40, 13), (38, 18), (36, 17), (35, 15), (37, 14), (40, 13), (43, 12),
    (44, 12), (43, 28), (41, 24), (39, 20), (37, 17), (35, 29), (34, 31),
    (34, 36), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (16, 38),
    (15, 40), (12, 42), (10, 44), (8, 44), (6, 43), (3, 42), (0, 39),
    (-1, 37), (-6, 36), (-9, 37)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
    (-3, 50), (-5, 50)]
AUSTRALIA = [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33),
    (129, -32), (132, -32), (135, -35), (137, -35), (140, -38), (144, -38),
    (147, -39), (150, -37), (153, -32), (153, -27), (150, -23), (146, -19),
    (142, -15), (142, -11), (140, -10), (136, -12), (135, -15), (132, -12),
    (130, -13), (126, -14), (122, -17), (118, -20), (114, -22), (113, -22)]
NEW_GUINEA = [(131, -1), (136, -1.5), (141, -2), (146, -5), (147, -9),
    (143, -8), (138, -8), (134, -4), (131, -1)]
SUMATRA = [(95, 5), (100, 0), (104, -4), (106, -6), (103, -3), (99, 2),
    (95, 5)]
BORNEO = [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -4),
    (110, -3), (109, 1)]
JAVA = [(105, -6), (108, -7), (112, -7), (114, -8), (114, -9), (108, -8),
    (105, -6)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (49, -20), (46, -24),
    (44, -25), (43, -21), (44, -16)]
NEW_ZEALAND = [(167, -45), (170, -43), (174, -41), (177, -38), (175, -37),
    (173, -40), (169, -43), (167, -45)]
CONTINENTS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA, UK,
              AUSTRALIA, NEW_GUINEA, SUMATRA, BORNEO, JAVA, MADAGASCAR,
              NEW_ZEALAND]

PINS = [  # (lon, lat, number, label) — display coords; 1 & 4 nudged ~1.5 deg
    (55.0, 25.0, "1", "HORMUZ"),   # apart so the two Gulf pins do not touch
    (30.5, 50.4, "2", "KYIV"),
    (118, 26, "3", "FUJIAN"),
    (63.5, 30.0, "4", "REKO DIQ"),  # true Reko Diq ~62.2, 29.1
    (34.5, 31.5, "5", "GAZA"),
    (140.7, -2.5, "6", "PAPUA"),
    (-16.6, 13.5, "7", "GAMBIA"),
    (151.2, -33.9, "8", "SYDNEY"),
    (-66.9, 10.5, "9", "CARACAS"),
]


# ---------------- Scenes (13) — drawn, realistic: gradients + glow + grain ----
def scene_hormuz(w, h):
    base = vgrad(w, h, (18, 30, 62), (214, 122, 52)).convert("RGBA")
    glow(base, int(w * 0.62), int(h * 0.58), 46, (255, 170, 80), 170)
    clouds(base, 4, int(h * 0.30), n=5, color=(255, 200, 150), alpha=55)
    d = ImageDraw.Draw(base)
    sea = vgrad(w, int(h * 0.42), (28, 58, 92), (12, 26, 48))
    base.paste(sea, (0, int(h * 0.58)))
    d = ImageDraw.Draw(base)
    for x in range(0, w, 14):
        yy = int(h * 0.58) + 6 + (x * 7) % 22
        d.line([(x, yy), (x + 8, yy)], fill=(150, 180, 205, 130), width=1)
    # distant tanker silhouette
    d.polygon([(18, int(h * 0.66)), (86, int(h * 0.66)), (80, int(h * 0.60)),
               (30, int(h * 0.60))], fill=(10, 16, 28, 255))
    d.rectangle([52, int(h * 0.55), 62, int(h * 0.60)], fill=(10, 16, 28, 255))
    # drone boat + wake
    d.polygon([(int(w * 0.72), int(h * 0.82)), (int(w * 0.80), int(h * 0.82)),
               (int(w * 0.78), int(h * 0.78)), (int(w * 0.74), int(h * 0.78))],
              fill=(16, 22, 34, 255))
    d.line([(int(w * 0.70), int(h * 0.83)), (int(w * 0.62), int(h * 0.86))],
           fill=(200, 220, 235, 160), width=2)
    # banking jet silhouette
    jx, jy = int(w * 0.55), int(h * 0.30)
    d.polygon([(jx - 46, jy + 6), (jx + 40, jy - 8), (jx + 52, jy - 4),
               (jx + 10, jy + 8), (jx - 20, jy + 14)], fill=(8, 10, 18, 255))
    d.polygon([(jx - 6, jy + 2), (jx + 14, jy - 22), (jx + 22, jy - 20),
               (jx + 8, jy + 4)], fill=(8, 10, 18, 255))
    d.polygon([(jx - 44, jy + 4), (jx - 30, jy - 12), (jx - 22, jy - 10),
               (jx - 32, jy + 6)], fill=(8, 10, 18, 255))
    soft_ellipse(base, [jx - 90, jy - 2, jx - 46, jy + 12], (200, 200, 200),
                 blur=5, alpha=60)
    return add_noise(base.convert("RGB"))


def scene_kyiv(w, h):
    base = vgrad(w, h, (8, 12, 30), (30, 48, 84)).convert("RGBA")
    rnd = random.Random(7)
    d = ImageDraw.Draw(base)
    for _ in range(46):
        x, y = rnd.randint(0, w), rnd.randint(0, int(h * 0.45))
        r = rnd.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 225, 240, 200))
    # missile trail arc + flash
    pts = []
    for i in range(21):
        t = i / 20.0
        pts.append((int(w * (0.08 + 0.55 * t)), int(h * (0.72 - 0.55 * t * t))))
    d.line(pts, fill=(255, 210, 130, 230), width=3)
    glow(base, pts[-1][0], pts[-1][1], 26, (255, 190, 90), 190)
    glow(base, int(w * 0.30), int(h * 0.80), 40, (255, 140, 60), 150)
    # smoke columns
    soft_ellipse(base, [int(w * 0.24), int(h * 0.42), int(w * 0.42), int(h * 0.78)],
                 (120, 120, 130), blur=12, alpha=120)
    soft_ellipse(base, [int(w * 0.60), int(h * 0.50), int(w * 0.74), int(h * 0.80)],
                 (110, 110, 120), blur=10, alpha=100)
    # skyline with lit windows
    d = ImageDraw.Draw(base)
    x = 0
    while x < w:
        bw = rnd.randint(16, 34)
        bh = rnd.randint(int(h * 0.28), int(h * 0.52))
        d.rectangle([x, h - bh, x + bw, h], fill=(6, 8, 18, 255))
        for _ in range(bh // 9):
            wx = x + rnd.randint(3, max(4, bw - 5))
            wy = h - rnd.randint(6, max(7, bh - 4))
            if rnd.random() < 0.55:
                d.rectangle([wx, wy, wx + 2, wy + 3],
                            fill=(255, 200, 110, 220))
        x += bw + 2
    # searchlight beams
    d.polygon([(int(w * 0.82), h), (int(w * 0.86), h), (int(w * 0.98), int(h * 0.30))],
              fill=(200, 210, 230, 36))
    return add_noise(base.convert("RGB"))


def scene_fujian(w, h):
    base = vgrad(w, h, (16, 14, 16), (58, 44, 34)).convert("RGBA")
    d = ImageDraw.Draw(base)
    # tunnel walls converging to centre
    d.polygon([(0, 0), (w, 0), (int(w * 0.60), int(h * 0.52)),
               (int(w * 0.40), int(h * 0.52))], fill=(24, 22, 24, 255))
    d.polygon([(0, 0), (0, h), (int(w * 0.40), int(h * 0.52)),
               (int(w * 0.40), int(h * 0.30))], fill=(34, 30, 32, 255))
    d.polygon([(w, 0), (w, h), (int(w * 0.60), int(h * 0.52)),
               (int(w * 0.60), int(h * 0.30))], fill=(30, 27, 29, 255))
    d.polygon([(0, h), (w, h), (int(w * 0.60), int(h * 0.52)),
               (int(w * 0.40), int(h * 0.52))], fill=(12, 11, 12, 255))
    # road lane dashes
    for i in range(5):
        t0 = i / 5.0
        x0 = int(w * (0.5 + (0.02 - 0.5) * (1 - t0)))
        y0 = int(h * (0.52 + 0.48 * t0 * t0))
        d.line([(x0 - 1, y0), (x0 + 1, y0 + 5)], fill=(220, 190, 90, 200),
               width=2)
    # fire at centre — big, bright, layered
    glow(base, w // 2, int(h * 0.50), 72, (255, 120, 30), 230)
    glow(base, w // 2, int(h * 0.50), 40, (255, 200, 90), 240)
    glow(base, w // 2, int(h * 0.50), 18, (255, 244, 210), 250)
    soft_ellipse(base, [w // 2 - 26, int(h * 0.30), w // 2 + 26, int(h * 0.52)],
                 (255, 180, 60), blur=5, alpha=220)
    soft_ellipse(base, [w // 2 - 12, int(h * 0.38), w // 2 + 12, int(h * 0.52)],
                 (255, 236, 160), blur=4, alpha=240)
    # wall panel lines so the tunnel reads
    d = ImageDraw.Draw(base)
    for i in range(1, 4):
        t = i / 4.0
        y = int(h * (0.30 + 0.22 * t))
        d.line([(int(w * 0.06), y), (int(w * 0.38), int(h * 0.52))],
               fill=(90, 80, 70, 120), width=1)
        d.line([(int(w * 0.94), y), (int(w * 0.62), int(h * 0.52))],
               fill=(90, 80, 70, 120), width=1)
    # smoke rising
    soft_ellipse(base, [w // 2 - 34, int(h * 0.16), w // 2 + 30, int(h * 0.38)],
                 (60, 58, 60), blur=10, alpha=150)
    soft_ellipse(base, [w // 2 - 20, int(h * 0.06), w // 2 + 44, int(h * 0.24)],
                 (70, 68, 70), blur=9, alpha=130)
    # headlights
    d = ImageDraw.Draw(base)
    d.ellipse([w // 2 - 26, int(h * 0.52), w // 2 - 20, int(h * 0.52) + 6],
              fill=(255, 240, 200, 255))
    d.ellipse([w // 2 + 20, int(h * 0.52), w // 2 + 26, int(h * 0.52) + 6],
              fill=(255, 240, 200, 255))
    return add_noise(base.convert("RGB"))


def scene_rekodiq(w, h):
    base = vgrad(w, h, (232, 196, 150), (146, 96, 62)).convert("RGBA")
    d = ImageDraw.Draw(base)
    glow(base, int(w * 0.78), int(h * 0.22), 34, (255, 230, 170), 160)
    # layered ridges
    d.polygon([(0, int(h * 0.42)), (int(w * 0.18), int(h * 0.30)),
               (int(w * 0.38), int(h * 0.44)), (int(w * 0.60), int(h * 0.32)),
               (int(w * 0.82), int(h * 0.46)), (w, int(h * 0.38)), (w, h),
               (0, h)], fill=(168, 120, 78, 255))
    d.polygon([(0, int(h * 0.58)), (int(w * 0.22), int(h * 0.46)),
               (int(w * 0.45), int(h * 0.60)), (int(w * 0.70), int(h * 0.48)),
               (w, int(h * 0.60)), (w, h), (0, h)], fill=(134, 92, 58, 255))
    # open-pit terraces
    for i in range(4):
        y0 = int(h * (0.66 + i * 0.08))
        d.polygon([(int(w * 0.30), y0), (int(w * 0.72), y0),
                   (int(w * 0.68), y0 + 12), (int(w * 0.34), y0 + 12)],
                  fill=(96, 66, 42, 255))
        d.line([(int(w * 0.30), y0), (int(w * 0.72), y0)],
               fill=(210, 170, 120, 200), width=1)
    # haul road switchback + trucks
    d.line([(int(w * 0.30), int(h * 0.70)), (int(w * 0.55), int(h * 0.78)),
            (int(w * 0.34), int(h * 0.86)), (int(w * 0.60), int(h * 0.94))],
           fill=(220, 190, 140, 220), width=2)
    for (tx, ty) in [(0.44, 0.74), (0.48, 0.82), (0.52, 0.90)]:
        d.rectangle([int(w * tx), int(h * ty), int(w * tx) + 7, int(h * ty) + 4],
                    fill=(30, 22, 16, 255))
    soft_ellipse(base, [int(w * 0.55), int(h * 0.55), int(w * 0.95), int(h * 0.75)],
                 (230, 200, 160), blur=10, alpha=70)
    return add_noise(base.convert("RGB"))


def scene_gaza(w, h):
    base = vgrad(w, h, (74, 82, 92), (132, 140, 148)).convert("RGBA")
    d = ImageDraw.Draw(base)
    clouds(base, 2, int(h * 0.28), n=6, color=(60, 66, 76), alpha=120)
    # flood water
    wat = vgrad(w, int(h * 0.55), (96, 110, 122), (58, 70, 82))
    base.paste(wat, (0, int(h * 0.45)))
    d = ImageDraw.Draw(base)
    for x in range(0, w, 18):
        yy = int(h * 0.52) + (x * 5) % 26
        d.line([(x, yy), (x + 10, yy)], fill=(200, 210, 218, 120), width=1)
    # half-submerged tents
    for (tx, tw, th) in [(0.06, 0.20, 0.30), (0.34, 0.24, 0.36),
                         (0.64, 0.18, 0.26), (0.86, 0.14, 0.22)]:
        x0 = int(w * tx)
        x1 = int(w * (tx + tw))
        yt = int(h * (0.72 - th))
        d.polygon([(x0, int(h * 0.72)), (x1, int(h * 0.72)),
                   ((x0 + x1) // 2, yt)], fill=(52, 48, 44, 255))
        d.line([(x0, int(h * 0.72)), ((x0 + x1) // 2, yt)],
               fill=(140, 130, 118, 200), width=1)
        d.line([(x1, int(h * 0.72)), ((x0 + x1) // 2, yt)],
               fill=(120, 112, 100, 200), width=1)
    # rain streaks
    for _ in range(60):
        x = random.randint(0, w)
        y = random.randint(0, h)
        d.line([(x, y), (x - 3, y + 9)], fill=(210, 218, 226, 110), width=1)
    # debris dots
    for _ in range(26):
        x = random.randint(0, w)
        y = random.randint(int(h * 0.60), int(h * 0.95))
        d.ellipse([x, y, x + 2, y + 2], fill=(40, 38, 34, 200))
    return add_noise(base.convert("RGB"))


def scene_wallstreet(w, h):
    base = vgrad(w, h, (14, 22, 44), (30, 44, 78)).convert("RGBA")
    d = ImageDraw.Draw(base)
    rnd = random.Random(11)
    # towers
    x = 0
    while x < w:
        bw = rnd.randint(18, 36)
        bh = rnd.randint(int(h * 0.30), int(h * 0.62))
        d.rectangle([x, h - bh, x + bw, h], fill=(10, 14, 30, 255))
        for _ in range(bh // 10):
            wx = x + rnd.randint(3, max(4, bw - 5))
            wy = h - rnd.randint(6, max(7, bh - 4))
            if rnd.random() < 0.4:
                d.rectangle([wx, wy, wx + 2, wy + 3],
                            fill=(255, 210, 120, 200))
        x += bw + 3
    # faint grid
    for gx in range(0, w, 32):
        d.line([(gx, 0), (gx, h)], fill=(120, 140, 180, 28), width=1)
    for gy in range(0, h, 28):
        d.line([(0, gy), (w, gy)], fill=(120, 140, 180, 28), width=1)
    # falling red chart line
    pts = [(int(w * 0.04), int(h * 0.22)), (int(w * 0.20), int(h * 0.30)),
           (int(w * 0.34), int(h * 0.26)), (int(w * 0.50), int(h * 0.44)),
           (int(w * 0.64), int(h * 0.40)), (int(w * 0.78), int(h * 0.60)),
           (int(w * 0.94), int(h * 0.72))]
    d.line(pts, fill=(235, 60, 50, 255), width=4)
    d.line(pts, fill=(255, 150, 140, 180), width=2)
    for (px, py) in pts[1:-1]:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 220, 210, 255))
    # arrow head at the end
    ex, ey = pts[-1]
    d.polygon([(ex, ey), (ex - 12, ey - 2), (ex - 4, ey - 12)],
              fill=(235, 60, 50, 255))
    return add_noise(base.convert("RGB"))


def scene_papua(w, h):
    base = vgrad(w, h, (238, 150, 80), (120, 60, 110)).convert("RGBA")
    d = ImageDraw.Draw(base)
    glow(base, int(w * 0.22), int(h * 0.20), 30, (255, 220, 150), 170)
    # tropical ridges
    d.polygon([(0, int(h * 0.50)), (int(w * 0.25), int(h * 0.38)),
               (int(w * 0.50), int(h * 0.52)), (int(w * 0.75), int(h * 0.40)),
               (w, int(h * 0.52)), (w, h), (0, h)], fill=(52, 84, 56, 255))
    d.polygon([(0, int(h * 0.66)), (int(w * 0.30), int(h * 0.54)),
               (int(w * 0.55), int(h * 0.68)), (int(w * 0.80), int(h * 0.56)),
               (w, int(h * 0.68)), (w, h), (0, h)], fill=(34, 58, 40, 255))
    # village houses
    for (hx, hw) in [(0.10, 0.10), (0.26, 0.08), (0.62, 0.09), (0.78, 0.11)]:
        x0 = int(w * hx)
        d.rectangle([x0, int(h * 0.80), x0 + int(w * hw), int(h * 0.90)],
                    fill=(20, 16, 12, 255))
        d.polygon([(x0 - 2, int(h * 0.80)), (x0 + int(w * hw) + 2, int(h * 0.80)),
                   (x0 + int(w * hw) // 2, int(h * 0.72))], fill=(14, 10, 8, 255))
        d.rectangle([x0 + 3, int(h * 0.83), x0 + 7, int(h * 0.87)],
                    fill=(255, 190, 90, 220))
    # smoke columns
    soft_ellipse(base, [int(w * 0.44), int(h * 0.30), int(w * 0.56), int(h * 0.62)],
                 (110, 108, 112), blur=9, alpha=120)
    soft_ellipse(base, [int(w * 0.68), int(h * 0.38), int(w * 0.78), int(h * 0.64)],
                 (100, 98, 102), blur=8, alpha=100)
    # palm silhouettes
    for (px, ph) in [(0.52, 0.30), (0.90, 0.26)]:
        bx, by = int(w * px), int(h * 0.92)
        d.line([(bx, by), (bx, by - int(h * ph))], fill=(12, 14, 10, 255),
               width=3)
        for ang in (-70, -40, -10, 20, 50):
            ex = bx + int(16 * math.cos(math.radians(ang - 90)))
            ey = by - int(h * ph) + int(12 * math.sin(math.radians(ang - 90)))
            d.line([(bx, by - int(h * ph)), (ex, ey)], fill=(12, 14, 10, 255),
                   width=2)
    return add_noise(base.convert("RGB"))


def scene_sarov(w, h):
    base = vgrad(w, h, (52, 60, 74), (22, 26, 36)).convert("RGBA")
    d = ImageDraw.Draw(base)
    # facility: domes + towers + blocks
    d.rectangle([0, int(h * 0.72), w, h], fill=(10, 12, 18, 255))
    d.ellipse([int(w * 0.10), int(h * 0.48), int(w * 0.34), int(h * 0.74)],
              fill=(14, 16, 22, 255))
    d.rectangle([int(w * 0.40), int(h * 0.52), int(w * 0.52), int(h * 0.74)],
                fill=(12, 14, 20, 255))
    d.rectangle([int(w * 0.58), int(h * 0.40), int(w * 0.62), int(h * 0.74)],
                fill=(12, 14, 20, 255))
    d.rectangle([int(w * 0.66), int(h * 0.58), int(w * 0.86), int(h * 0.74)],
                fill=(14, 16, 22, 255))
    d.polygon([(int(w * 0.66), int(h * 0.58)), (int(w * 0.86), int(h * 0.58)),
               (int(w * 0.76), int(h * 0.48))], fill=(12, 14, 20, 255))
    # warning lights
    for lx in (0.44, 0.60, 0.72):
        d.ellipse([int(w * lx) - 2, int(h * 0.55), int(w * lx) + 2,
                   int(h * 0.55) + 4], fill=(255, 80, 60, 230))
    # explosion flash
    glow(base, int(w * 0.46), int(h * 0.46), 56, (255, 200, 110), 230)
    glow(base, int(w * 0.46), int(h * 0.46), 26, (255, 240, 200), 240)
    soft_ellipse(base, [int(w * 0.38), int(h * 0.30), int(w * 0.54),
                        int(h * 0.48)], (255, 190, 90), blur=6, alpha=210)
    # billowing dark smoke
    soft_ellipse(base, [int(w * 0.34), int(h * 0.10), int(w * 0.62),
                        int(h * 0.34)], (40, 40, 46), blur=12, alpha=170)
    soft_ellipse(base, [int(w * 0.52), int(h * 0.04), int(w * 0.78),
                        int(h * 0.26)], (52, 52, 58), blur=10, alpha=150)
    soft_ellipse(base, [int(w * 0.18), int(h * 0.06), int(w * 0.40),
                        int(h * 0.24)], (46, 46, 52), blur=9, alpha=140)
    return add_noise(base.convert("RGB"))


def scene_gambia(w, h):
    base = vgrad(w, h, (244, 214, 150), (198, 132, 72)).convert("RGBA")
    d = ImageDraw.Draw(base)
    glow(base, int(w * 0.80), int(h * 0.24), 36, (255, 240, 190), 180)
    d.ellipse([int(w * 0.80) - 16, int(h * 0.24) - 16, int(w * 0.80) + 16,
               int(h * 0.24) + 16], fill=(255, 238, 190, 255))
    # savanna ground
    d.polygon([(0, int(h * 0.62)), (w, int(h * 0.58)), (w, h), (0, h)],
              fill=(176, 124, 66, 255))
    d.polygon([(0, int(h * 0.78)), (w, int(h * 0.74)), (w, h), (0, h)],
              fill=(150, 102, 52, 255))
    # baobab
    bx = int(w * 0.24)
    d.polygon([(bx - 9, int(h * 0.82)), (bx + 9, int(h * 0.82)),
               (bx + 5, int(h * 0.48)), (bx - 5, int(h * 0.48))],
              fill=(74, 52, 34, 255))
    for (dx, dy) in [(-26, -22), (-12, -30), (4, -32), (18, -26), (28, -16)]:
        d.line([(bx, int(h * 0.50)), (bx + dx, int(h * 0.50) + dy)],
               fill=(74, 52, 34, 255), width=4)
        d.ellipse([bx + dx - 8, int(h * 0.50) + dy - 5, bx + dx + 8,
                   int(h * 0.50) + dy + 5], fill=(84, 96, 44, 255))
    # flat-top acacia
    ax = int(w * 0.68)
    d.line([(ax, int(h * 0.80)), (ax, int(h * 0.62))], fill=(70, 50, 32, 255),
           width=3)
    d.ellipse([ax - 26, int(h * 0.56), ax + 26, int(h * 0.64)],
              fill=(88, 100, 46, 255))
    # queue of voters + ballot box
    for i in range(6):
        fx = int(w * (0.52 + i * 0.055))
        fy = int(h * 0.84)
        d.ellipse([fx - 3, fy - 16, fx + 3, fy - 10], fill=(28, 20, 14, 255))
        d.rectangle([fx - 3, fy - 10, fx + 3, fy], fill=(28, 20, 14, 255))
    d.rectangle([int(w * 0.88), int(h * 0.80), int(w * 0.94), int(h * 0.88)],
                fill=(40, 30, 20, 255))
    d.rectangle([int(w * 0.885), int(h * 0.78), int(w * 0.935), int(h * 0.80)],
                fill=(40, 30, 20, 255))
    return add_noise(base.convert("RGB"))


def scene_indiaeu(w, h):
    base = vgrad(w, h, (96, 70, 128), (232, 164, 96)).convert("RGBA")
    d = ImageDraw.Draw(base)
    glow(base, int(w * 0.50), int(h * 0.30), 40, (255, 210, 140), 150)
    clouds(base, 2, int(h * 0.22), n=4, color=(255, 210, 180), alpha=60)
    # India Gate arch (left)
    ax0, ax1 = int(w * 0.06), int(w * 0.34)
    ay0, ay1 = int(h * 0.34), int(h * 0.88)
    d.rectangle([ax0, ay0, ax1, ay1], fill=(52, 34, 52, 255))
    d.rectangle([ax0 + 4, ay0 - 8, ax1 - 4, ay0], fill=(52, 34, 52, 255))
    d.polygon([(ax0 + int(w * 0.10), ay1), (ax0 + int(w * 0.10), int(h * 0.62)),
               (ax0 + int(w * 0.18), int(h * 0.62)),
               (ax0 + int(w * 0.18), ay1)], fill=(238, 190, 120, 255))
    d.chord([ax0 + int(w * 0.08), int(h * 0.46), ax0 + int(w * 0.20),
             int(h * 0.66)], 180, 360, fill=(238, 190, 120, 255))
    # European gabled rooftops (right)
    x = int(w * 0.44)
    while x < w - 8:
        bw = 26
        bh = 34 + (x * 7) % 26
        d.rectangle([x, h - bh, x + bw, h], fill=(44, 30, 44, 255))
        d.polygon([(x - 2, h - bh), (x + bw + 2, h - bh),
                   (x + bw // 2, h - bh - 16)], fill=(36, 24, 36, 255))
        for wy in range(h - bh + 6, h - 6, 12):
            d.rectangle([x + 5, wy, x + 9, wy + 6], fill=(255, 200, 110, 210))
        x += bw + 4
    # two small flags on poles
    for (fx, cols) in [(0.40, [(255, 153, 51), (255, 255, 255), (19, 136, 8)]),
                       (0.47, [(0, 51, 153), (255, 204, 0), (0, 51, 153)])]:
        px = int(w * fx)
        d.line([(px, int(h * 0.30)), (px, int(h * 0.62))],
               fill=(240, 240, 230, 255), width=2)
        for i, c in enumerate(cols):
            d.rectangle([px, int(h * 0.30) + i * 5, px + 18,
                         int(h * 0.30) + (i + 1) * 5], fill=c + (255,))
    return add_noise(base.convert("RGB"))


def scene_tech(w, h):
    base = vgrad(w, h, (8, 14, 30), (16, 28, 54)).convert("RGBA")
    d = ImageDraw.Draw(base)
    rnd = random.Random(23)
    # circuit traces
    for _ in range(16):
        x0 = rnd.randint(0, w)
        y0 = rnd.randint(0, h)
        x1 = x0 + rnd.choice([-1, 1]) * rnd.randint(14, 52)
        y1 = y0 + rnd.choice([-1, 0, 1]) * rnd.randint(0, 26)
        d.line([(x0, y0), (x1, y0), (x1, y1)],
               fill=(64, 190, 170, 150), width=2)
        d.ellipse([x1 - 3, y1 - 3, x1 + 3, y1 + 3],
                  outline=(64, 190, 170, 200), width=1)
    # chip
    cx0, cy0 = int(w * 0.30), int(h * 0.24)
    cx1, cy1 = int(w * 0.70), int(h * 0.76)
    chw, chh = cx1 - cx0, cy1 - cy0
    in1 = max(4, min(10, chh // 4))
    in2 = max(4, min(22, chh // 3))
    glow(base, (cx0 + cx1) // 2, (cy0 + cy1) // 2, 44, (80, 200, 190), 120)
    d.rectangle([cx0, cy0, cx1, cy1], fill=(22, 30, 48, 255),
                outline=(150, 170, 200, 255), width=2)
    d.rectangle([cx0 + in1, cy0 + in1, cx1 - in1, cy1 - in1],
                outline=(90, 200, 180, 220), width=1)
    d.rectangle([cx0 + in2, cy0 + in2, cx1 - in2, cy1 - in2],
                fill=(12, 18, 34, 255), outline=(70, 160, 150, 200), width=1)
    # pins around the chip
    pin_len = max(3, min(10, chh // 4))
    for i in range(7):
        px = cx0 + 12 + i * ((cx1 - cx0 - 24) // 6)
        d.line([(px, cy0 - pin_len), (px, cy0)], fill=(180, 190, 205, 255),
               width=2)
        d.line([(px, cy1), (px, cy1 + pin_len)], fill=(180, 190, 205, 255),
               width=2)
    for i in range(5):
        py = cy0 + 12 + i * ((cy1 - cy0 - 24) // 4)
        d.line([(cx0 - pin_len, py), (cx0, py)], fill=(180, 190, 205, 255),
               width=2)
        d.line([(cx1, py), (cx1 + pin_len, py)], fill=(180, 190, 205, 255),
               width=2)
    # die text blocks (abstract)
    for i in range(3):
        yy = cy0 + chh // 3 + i * (chh // 6)
        d.rectangle([cx0 + 30, yy, cx1 - 30, yy + 4],
                    fill=(90, 200, 180, 160))
    return add_noise(base.convert("RGB"))


def scene_sydney(w, h):
    base = vgrad(w, h, (240, 170, 110), (200, 120, 90)).convert("RGBA")
    d = ImageDraw.Draw(base)
    glow(base, int(w * 0.74), int(h * 0.22), 40, (255, 230, 170), 190)
    d.ellipse([int(w * 0.74) - 15, int(h * 0.22) - 15, int(w * 0.74) + 15,
               int(h * 0.22) + 15], fill=(255, 240, 200, 255))
    soft_ellipse(base, [0, int(h * 0.30), w, int(h * 0.52)],
                 (255, 200, 150), blur=12, alpha=80)
    # harbour water
    wat = vgrad(w, int(h * 0.40), (120, 140, 160), (70, 90, 115))
    base.paste(wat, (0, int(h * 0.60)))
    d = ImageDraw.Draw(base)
    for x in range(0, w, 16):
        yy = int(h * 0.64) + (x * 7) % 30
        d.line([(x, yy), (x + 10, yy)], fill=(220, 225, 230, 130), width=1)
    # Harbour Bridge arc
    d.arc([int(w * 0.52), int(h * 0.30), int(w * 1.02), int(h * 0.86)],
          180, 360, fill=(40, 36, 34, 255), width=4)
    d.line([(int(w * 0.52), int(h * 0.62)), (w, int(h * 0.62))],
           fill=(40, 36, 34, 255), width=3)
    # Opera House sails
    sx = int(w * 0.10)
    sy = int(h * 0.60)
    for (ox, ow, oh) in [(0, 34, 34), (26, 44, 46), (62, 36, 30)]:
        d.pieslice([sx + ox, sy - oh, sx + ox + ow, sy], 180, 360,
                   fill=(245, 242, 235, 255), outline=(180, 175, 165, 255))
    d.rectangle([sx - 4, sy, sx + 108, sy + 8], fill=(60, 56, 52, 255))
    # heat shimmer streaks
    for _ in range(8):
        x = random.randint(0, w)
        soft_ellipse(base, [x, int(h * 0.10), x + 40, int(h * 0.16)],
                     (255, 220, 180), blur=6, alpha=50)
    return add_noise(base.convert("RGB"))


def scene_venezuela(w, h):
    base = vgrad(w, h, (236, 150, 110), (140, 80, 110)).convert("RGBA")
    d = ImageDraw.Draw(base)
    glow(base, int(w * 0.30), int(h * 0.22), 34, (255, 215, 140), 170)
    # Avila mountain ridge
    d.polygon([(0, int(h * 0.52)), (int(w * 0.20), int(h * 0.34)),
               (int(w * 0.42), int(h * 0.50)), (int(w * 0.62), int(h * 0.36)),
               (int(w * 0.82), int(h * 0.52)), (w, int(h * 0.44)), (w, h),
               (0, h)], fill=(58, 48, 66, 255))
    # city blocks with lit windows
    rnd = random.Random(31)
    x = 0
    while x < w:
        bw = rnd.randint(16, 30)
        bh = rnd.randint(int(h * 0.14), int(h * 0.30))
        d.rectangle([x, h - bh, x + bw, h], fill=(22, 18, 26, 255))
        for _ in range(bh // 8):
            wx = x + rnd.randint(3, max(4, bw - 5))
            wy = h - rnd.randint(5, max(6, bh - 3))
            if rnd.random() < 0.6:
                d.rectangle([wx, wy, wx + 2, wy + 3],
                            fill=(255, 200, 110, 220))
        x += bw + 2
    # crowd with small tricolour flags
    for i in range(9):
        fx = int(w * (0.08 + i * 0.10))
        fy = int(h * 0.92)
        d.ellipse([fx - 3, fy - 15, fx + 3, fy - 9], fill=(16, 12, 14, 255))
        d.rectangle([fx - 3, fy - 9, fx + 3, fy], fill=(16, 12, 14, 255))
        if i % 2 == 0:
            d.line([(fx + 3, fy - 14), (fx + 3, fy - 30)],
                   fill=(240, 240, 230, 255), width=1)
            for j, c in enumerate([(255, 204, 0), (0, 51, 153), (207, 20, 43)]):
                d.rectangle([fx + 3, fy - 30 + j * 4, fx + 15,
                             fy - 30 + (j + 1) * 4], fill=c + (255,))
    return add_noise(base.convert("RGB"))


# ---------------- World map + Europe inset ----------------
def lonlat_to_xy(lon, lat, box, lon0=-180.0, lon1=180.0, lat0=75.0, lat1=-55.0):
    x0, y0, x1, y1 = box
    x = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
    y = y0 + (lat0 - lat) / (lat0 - lat1) * (y1 - y0)
    return (x, y)


def draw_map(img, box):
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=OCEAN)
    # graticule
    for lon in range(-150, 181, 30):
        x, _ = lonlat_to_xy(lon, 0, box)
        d.line([(x, box[1]), (x, box[3])], fill=(255, 255, 255, 90), width=1)
    for lat in range(-60, 76, 30):
        _, y = lonlat_to_xy(0, lat, box)
        d.line([(box[0], y), (box[2], y)], fill=(255, 255, 255, 90), width=1)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, box) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_DARK)
    # pin label offsets (dx, dy, anchor side)
    offs = {"1": (10, -18), "2": (-4, -20), "3": (10, -6), "4": (10, 8),
            "5": (-52, -6), "6": (10, 8), "7": (-58, -6), "8": (-56, -6),
            "9": (-8, -20)}
    fnum = font(SANS_B, 10)
    flab = font(SANS_B, 9)
    for (lon, lat, num, label) in PINS:
        x, y = lonlat_to_xy(lon, lat, box)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=PIN,
                  outline=(255, 255, 255), width=2)
        tw = d.textlength(num, font=fnum)
        d.text((x - tw / 2, y - 7), num, font=fnum, fill=(255, 255, 255))
        dx, dy = offs[num]
        d.text((x + dx, y + dy), label, font=flab, fill=INK)
    d.rectangle(box, outline=INK, width=1)


def draw_europe_inset(img, box):
    iw, ih = box[2] - box[0], box[3] - box[1]
    inset = Image.new("RGB", (iw, ih), (238, 234, 224))
    d = ImageDraw.Draw(inset)
    sub = (0, 0, iw, ih)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, sub, lon0=-12.0, lon1=35.0,
                            lat0=60.0, lat1=36.0) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_DARK)
    fnum = font(SANS_B, 9)
    flab = font(SANS_B, 8)
    for (lon, lat, num, label) in [(30.5, 50.4, "2", "KYIV"),
                                   (12.5, 41.9, "R", "ROME")]:
        x, y = lonlat_to_xy(lon, lat, sub, lon0=-12.0, lon1=35.0,
                            lat0=60.0, lat1=36.0)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=PIN,
                  outline=(255, 255, 255), width=2)
        tw = d.textlength(num, font=fnum)
        d.text((x - tw / 2, y - 6), num, font=fnum, fill=(255, 255, 255))
        lx = x + 9 if x < iw - 50 else x - 38
        d.text((lx, y - 5), label, font=flab, fill=INK)
    d.text((6, 4), "EUROPE", font=font(SANS_B, 9), fill=INK)
    img.paste(inset, (box[0], box[1]))
    dd = ImageDraw.Draw(img)
    dd.rectangle(box, outline=INK, width=1)


# ---------------- Content ----------------
LEADS = [
    ("1 · STRAIT OF HORMUZ", "F-16 down over Hormuz; pilot rescued",
     "Pentagon suspects an Iranian missile brought the jet down. A drone "
     "boat pulled the pilot from the sea as the nine-month war grinds on.",
     scene_hormuz),
    ("2 · KYIV & KANIV", "Kyiv hit again as missiles rain down",
     "Four killed as Russia fires 25 cruise missiles and 123 drones; "
     "ballistic missiles strike the capital and the Kaniv dam.",
     scene_kyiv),
    ("3 · FUJIAN, CHINA", "26 dead in highway tunnel fire",
     "A truck catches fire around midnight in a Fujian tunnel. State media "
     "put the toll at 26 in the day's deadliest disaster.",
     scene_fujian),
]

FEATURES = [
    ("PAKISTAN", "30 hostages at copper mine", scene_rekodiq),
    ("GAZA", "Floods swamp tent camps", scene_gaza),
    ("NEW YORK", "Jobs fall, stocks slide", scene_wallstreet),
    ("INDONESIA", "62 dead in Papua unrest", scene_papua),
    ("RUSSIA", "Blast at nuclear centre", scene_sarov),
    ("GAMBIA", "Barrow seeks third term", scene_gambia),
    ("BRUSSELS", "A deal for 2 billion people", scene_indiaeu),
    ("SILICON VALLEY", "Huang in the dock", scene_tech),
    ("AUSTRALIA", "40°C and fire bans", scene_sydney),
    ("CARACAS", "González comes home", scene_venezuela),
]

BRIEFS = [
    "TUNISIA — 23 migrants dead off coast, incl. 4 children.",
    "HONG KONG — 3 get life for Abby Choi murder.",
    "FORT HOOD — First military execution since 1961 set.",
    "CUBA — Plane drops leaflets over Havana; Cuba condemns.",
    "MOSCOW — UK, French envoys summoned over fake transcript.",
    "BEIRUT — Hezbollah protests turn tense.",
    "WASHINGTON — Trump names Mike Waltz press secretary.",
    "BOLTON — Ex-adviser jailed 6 months over documents.",
    "CYBER — China-linked hackers breach CIA, FBI with AI tool.",
    "SPACE — China fires satellite weapon at missile in test.",
    "DEFENCE — Trump seeks $1.5tn budget, cites China buildup.",
    "HEALTH — US measles cases hit 6,943, most since 1991.",
    "INDIA — SpiceJet halts scheduled flights for six days.",
    "DOHA — 24th Doha Forum opens on 'Global Trust'.",
    "KWAZULU-NATAL — Gales and hail batter the coast.",
    "ROME — Meloni keynotes at Atreju rally.",
    "FOOTBALL — 16 UEFA sides play WWC 2027 deciders.",
    "INDIA — Modi, Shah lead police chiefs' summit.",
    "SPACE — SpaceX targets Falcon 9 NROL-132 launch.",
    "CHESS — Gukesh-Sindarov draw; Sindarov leads 5.5–3.5.",
    "MALANG — Pupil's death exposes school bullying.",
    "ICC — Testimony links ex-Philippine chief to death squads.",
    "RIYADH — Saudi coalition intercepts missile.",
    "CONGRESS — Warren presses to cut Iran-war funding.",
    "AI — Gates warns at AI summit; post-quantum panic.",
    "ARGENTINA — OECD cuts 2026 growth forecast to 0.8%.",
    "ISLAMABAD — Pakistan offers to host US-Iran talks.",
    "TEXAS — ICE agent shoots man in San Antonio.",
    "PRINCETON — Judge frees scholar Eva Yi Xie from ICE.",
    "CRICKET — India beat Nepal by 10 wickets, lead 3–0.",
    "CRICKET — Pretorius, 20, youngest with tons in 3 formats.",
]

KPI = ("S&P 500 −1.47%   ·   NASDAQ −2.37%   ·   NIKKEI −2.70%   ·   "
       "BRENT $91.63   ·   GOLD $3,783   ·   BITCOIN <$50,000   ·   "
       "US JOBS −6,000")


def fit_one_line(draw, text, max_w, sizes=(11, 10.5, 10, 9.5)):
    for s in sizes:
        f = font(SANS, s)
        if draw.textlength(text, font=f) <= max_w:
            return f
    return font(SANS, 9.5)


def build():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    # ---- Masthead ----
    d.line([(14, 10), (1010, 10)], fill=INK, width=2)
    d.line([(14, 13), (1010, 13)], fill=INK, width=1)
    title = "THE WORLD IN ONE DAY"
    tf = font(SERIF_B, 46)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 18), title, font=tf, fill=INK)
    df = font(SANS_B, 11)
    d.text((14, 66), "SATURDAY, 5 DECEMBER 2026", font=df, fill=INK)
    right = "44 STORIES · 12 REGIONS · EDITION 05"
    d.text((1010 - d.textlength(right, font=df), 66), right, font=df, fill=INK)
    d.line([(14, 82), (1010, 82)], fill=INK, width=1)

    # ---- KPI strip ----
    d.rectangle([14, 86, 1010, 108], fill=NAVY)
    kf = font(SANS_B, 11)
    kw = d.textlength(KPI, font=kf)
    d.text(((W - kw) / 2, 92), KPI, font=kf, fill=(255, 255, 255))

    # ---- Leads ----
    for i, (kicker, head, deck, fn) in enumerate(LEADS):
        x = 14 + i * 332
        img = fn(322, 168)
        page.paste(img, (x, 114))
        d.rectangle([x, 114, x + 322, 114 + 168], outline=INK, width=1)
        d.text((x, 288), kicker, font=font(SANS_B, 10), fill=RED)
        hf = font(SERIF_B, 20)
        y = 302
        for ln in wrap(d, head, hf, 322):
            d.text((x, y), ln, font=hf, fill=INK)
            y += 24
        y += 2
        df2 = font(SANS, 12)
        for ln in wrap(d, deck, df2, 322)[:3]:
            d.text((x, y), ln, font=df2, fill=(40, 40, 40))
            y += 15

    d.line([(14, 398), (1010, 398)], fill=RULE, width=1)

    # ---- Feature grid (5 x 2) ----
    for j, (kicker, head, fn) in enumerate(FEATURES):
        col, row = j % 5, j // 5
        x = 14 + col * 201
        y = 404 + row * 120
        img = fn(192, 72)
        page.paste(img, (x, y))
        d.rectangle([x, y, x + 192, y + 72], outline=INK, width=1)
        d.text((x, y + 76), kicker, font=font(SANS_B, 9), fill=RED)
        hf = font(SANS_B, 12)
        yy = y + 89
        for ln in wrap(d, head, hf, 192)[:2]:
            d.text((x, yy), ln, font=hf, fill=INK)
            yy += 14

    d.line([(14, 642), (1010, 642)], fill=RULE, width=1)

    # ---- Map ----
    d.text((14, 648), "WHERE TODAY HAPPENED", font=font(SANS_B, 10), fill=INK)
    d.text((1010 - d.textlength("9 STORIES ON THE MAP", font=font(SANS_B, 10)),
            648), "9 STORIES ON THE MAP", font=font(SANS_B, 10), fill=GREY)
    draw_map(page, (14, 664, 1010, 828))
    draw_europe_inset(page, (20, 670, 224, 770))

    # ---- Briefs ----
    d.line([(14, 836), (1010, 836)], fill=INK, width=1)
    d.text((14, 842), "IN BRIEF", font=font(SANS_B, 11), fill=RED)
    cols = [BRIEFS[0:11], BRIEFS[11:21], BRIEFS[21:31]]
    for ci, col in enumerate(cols):
        x = 14 + ci * 332
        y = 858
        for b in col:
            f = fit_one_line(d, b, 322)
            d.text((x, y), b, font=f, fill=(30, 30, 30))
            y += 13

    # ---- Footer ----
    d.line([(14, 1006), (1010, 1006)], fill=RULE, width=1)
    foot = ("Sources: Reuters · AP · ISW · WSJ · NYT · Euronews · 8to5 — "
            "All stories dated Saturday, 5 December 2026.")
    ff = font(SANS, 9)
    fw = d.textlength(foot, font=ff)
    d.text(((W - fw) / 2, 1011), foot, font=ff, fill=GREY)
    return page


if __name__ == "__main__":
    import os
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = build()
    img.save(out, optimize=True)
    print(out, img.size, os.path.getsize(out), "bytes")
