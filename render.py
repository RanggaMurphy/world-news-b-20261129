"""Render the Sunday 29 November 2026 one-page newspaper.

Canvas 1024x1024. Cream paper, black masthead, 36 dated stories in
three numbered tiers, a real Earth map built from an embedded
lon/lat landmass dataset, a MARKETS strip, THE DAY IN NUMBERS,
THE DAY IN UTC, briefs with country flags, HOW SURE labels and a
DATE CHECK footer naming stories excluded for belonging to another day.

Usage:
    python3 render.py            # writes entry.png next to this file
    python3 render.py --report   # prints the layout audit
"""

import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources.json")

W, H = 1024, 1024
CREAM = (247, 242, 231)
INK = (17, 17, 17)
BLACK = (15, 15, 15)
PAPER_LINE = (201, 186, 158)
RED = (192, 57, 43)
GREY = (90, 86, 76)
LIGHT_GREY = (220, 214, 200)

FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
FONT_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

# ---------------------------------------------------------------------------
# Landmass dataset: coarse continent outlines as (lon, lat) points, written
# from geographic knowledge. Equirectangular projection in draw_map().
# ---------------------------------------------------------------------------

LANDMASS = [
    # North America
    [(-168, 66), (-150, 70), (-130, 71), (-110, 68), (-95, 69), (-85, 66),
     (-75, 62), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-76, 36),
     (-80, 31), (-81, 25), (-87, 21), (-91, 19), (-97, 16), (-94, 17),
     (-87, 13), (-83, 9), (-79, 8), (-81, 9), (-86, 12), (-91, 14),
     (-96, 16), (-100, 18), (-105, 21), (-109, 23), (-114, 29), (-120, 34),
     (-124, 40), (-125, 48), (-131, 56), (-140, 60), (-152, 58),
     (-162, 58), (-168, 66)],
    # Greenland
    [(-58, 64), (-45, 60), (-40, 65), (-30, 68), (-22, 70), (-20, 74),
     (-30, 76), (-45, 76), (-58, 74), (-60, 70), (-58, 64)],
    # South America
    [(-77, 7), (-72, 11), (-62, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-38, -15), (-41, -23), (-48, -28), (-53, -33),
     (-58, -38), (-65, -41), (-68, -50), (-69, -52), (-72, -54),
     (-74, -50), (-73, -40), (-71, -30), (-70, -20), (-77, -12),
     (-81, -6), (-80, 0), (-77, 7)],
    # Africa
    [(-17, 15), (-17, 21), (-10, 30), (-5, 35), (0, 36), (10, 37),
     (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (37, 22),
     (40, 15), (44, 11), (51, 11), (51, 2), (48, -2), (40, -10),
     (40, -18), (35, -25), (32, -29), (28, -33), (20, -35), (17, -32),
     (15, -27), (12, -18), (13, -12), (12, -5), (9, 4), (-7, 5),
     (-13, 8), (-17, 15)],
    # Eurasia (Europe + Asia, one connected landmass)
    [(-10, 36), (-9, 43), (-2, 48), (-4, 49), (0, 50), (3, 53), (8, 57),
     (10, 59), (5, 60), (10, 62), (12, 65), (18, 69), (25, 71), (30, 70),
     (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 70), (170, 67), (178, 65), (170, 60), (162, 56), (158, 52),
     (150, 59), (142, 54), (140, 45), (135, 43), (130, 42), (127, 40),
     (122, 38), (120, 32), (118, 25), (110, 20), (108, 12), (105, 9),
     (100, 8), (98, 12), (94, 16), (91, 22), (88, 22), (85, 19),
     (80, 15), (77, 8), (74, 12), (72, 20), (68, 23), (62, 25),
     (57, 26), (54, 26), (50, 29), (48, 30), (44, 29), (40, 31),
     (36, 36), (33, 36), (30, 36), (26, 38), (23, 36), (19, 40),
     (15, 44), (12, 45), (8, 44), (3, 43), (0, 40), (-2, 37),
     (-6, 36), (-9, 37), (-10, 36)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
     (-1, 51), (-5, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 36), (141, 38),
     (142, 42), (144, 44), (142, 45), (140, 42), (139, 38), (137, 35),
     (133, 33), (130, 31)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (151, -24),
     (146, -19), (142, -15), (142, -11), (136, -12), (132, -11),
     (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (178, -37),
     (176, -40), (174, -42), (171, -44), (167, -45)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (50, -20), (47, -25), (44, -25),
     (43, -21), (44, -16)],
    # Sumatra
    [(95, 5), (100, 0), (104, -3), (106, -6), (103, -6), (100, -2),
     (97, 2), (95, 5)],
    # Borneo
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -4),
     (110, -3), (109, 1)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (147, -9),
     (143, -8), (138, -8), (134, -4), (131, -1)],
]

# Section geometry (y bands, 1024 tall in total).
Y_MASTHEAD = (0, 78)
Y_MARKETS = (78, 116)
Y_REGIONS = (116, 142)
Y_FEATURES = (142, 342)
Y_NUMBERS = (342, 402)
Y_UTC = (402, 428)
Y_GRID = (428, 618)
Y_MAP = (618, 768)
Y_BRIEFS = (768, 958)
Y_HOWSURE = (958, 976)
Y_DATECHECK = (976, 1024)

CERT_COLORS = {
    "CONFIRMED": (30, 132, 73),
    "OFFICIAL": (36, 113, 163),
    "REPORTED": (214, 137, 16),
    "CLAIM": (176, 58, 46),
}

FLAG_COLORS = {
    "Myanmar": [(252, 210, 15), (254, 93, 33), (234, 40, 57)],
    "Taiwan": [(254, 0, 0), (0, 0, 149)],
    "Spain": [(170, 21, 27), (241, 191, 0)],
    "Afghanistan": [(0, 0, 0), (211, 0, 0), (0, 122, 61)],
    "Oman": [(239, 51, 64), (255, 255, 255), (0, 122, 61)],
    "Ukraine": [(0, 91, 187), (255, 213, 0)],
    "United States": [(178, 34, 52), (255, 255, 255), (60, 59, 110)],
    "Saudi Arabia": [(0, 122, 61)],
    "Italy": [(0, 146, 70), (255, 255, 255), (206, 43, 55)],
    "Israel": [(255, 255, 255), (0, 56, 184)],
    "England": [(255, 255, 255), (200, 16, 46)],
    "Palestine": [(0, 0, 0), (238, 42, 36), (255, 255, 255), (0, 122, 61)],
    "India": [(255, 153, 51), (255, 255, 255), (19, 136, 8)],
    "United Kingdom": [(0, 36, 125), (255, 255, 255), (207, 20, 43)],
    "Turkey": [(227, 10, 23), (255, 255, 255)],
    "China": [(222, 41, 16), (255, 222, 0)],
    "Costa Rica": [(0, 43, 127), (255, 255, 255), (206, 17, 38)],
    "Argentina": [(116, 196, 225), (255, 255, 255), (252, 209, 22)],
    "Yemen": [(206, 17, 38), (255, 255, 255), (0, 0, 0)],
    "Iran": [(35, 159, 64), (255, 255, 255), (218, 0, 0)],
    "Peru": [(217, 41, 30), (255, 255, 255)],
    "Switzerland": [(255, 0, 0), (255, 255, 255)],
    "Australia": [(0, 0, 139), (255, 255, 255), (255, 0, 0)],
    "Southeast Asia": [(0, 122, 61), (255, 255, 255)],
    "ESA": [(0, 51, 153), (255, 204, 0)],
    "OPEC+": [(0, 0, 0), (255, 204, 0)],
}


def load_data():
    with open(SRC, encoding="utf-8") as fh:
        return json.load(fh)


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def draw_flag(draw, x, y, w, h, country):
    """Mini flag: horizontal stripes of the country's flag colours."""
    stripes = FLAG_COLORS.get(country, [(200, 200, 200)])
    n = len(stripes)
    for i, col in enumerate(stripes):
        y0 = y + i * h // n
        y1 = y + (i + 1) * h // n
        draw.rectangle([x, y0, x + w, y1], fill=col)
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=1)


def cert_badge(draw, x, y, label, fnt):
    """Small coloured certainty tag; returns its width."""
    col = CERT_COLORS[label]
    pad = 4
    w = int(draw.textlength(label, font=fnt)) + pad * 2
    h = 14
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=col)
    draw.text((x + pad, y + 1), label, font=fnt, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------------------
# Drawn scenes. Every scene carries data inside the picture: a callout
# strip with the story's key number, plus a mini chart or marker.
# ---------------------------------------------------------------------------

def scene_frame(draw, box, bg):
    x, y, w, h = box
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=bg,
                           outline=INK, width=1)


def scene_callout(draw, box, text):
    x, y, w, h = box
    fnt = font(FONT_SANS_B, 13)
    tw = draw.textlength(text, font=fnt)
    bx = x + w - tw - 14
    by = y + h - 24
    draw.rounded_rectangle([bx - 4, by - 3, bx + tw + 8, by + 16],
                           radius=4, fill=(255, 255, 255),
                           outline=INK, width=1)
    draw.text((bx, by), text, font=fnt, fill=INK)


def scene_airstrike(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (232, 220, 200))
    # sky bands
    draw.rectangle([x, y, x + w, y + h // 3], fill=(180, 200, 220))
    # jet silhouette
    cx, cy = x + w // 4, y + h // 4
    draw.polygon([(cx - 30, cy), (cx + 26, cy - 8), (cx + 34, cy),
                  (cx + 26, cy + 8)], fill=(60, 60, 70))
    draw.polygon([(cx - 6, cy - 4), (cx + 2, cy - 18), (cx + 8, cy - 4)],
                 fill=(60, 60, 70))
    # explosion starburst
    ex, ey = x + int(w * 0.72), y + int(h * 0.55)
    pts = []
    import math
    for i in range(16):
        ang = i * math.pi / 8
        r = 30 if i % 2 == 0 else 14
        pts.append((ex + r * math.cos(ang), ey + r * math.sin(ang)))
    draw.polygon(pts, fill=(230, 126, 34))
    draw.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=(241, 196, 15))
    # smoke
    for sx, sy, sr in [(ex - 34, ey - 26, 10), (ex - 22, ey - 34, 13),
                       (ex - 44, ey - 12, 8)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                     fill=(120, 120, 120))
    # ground line
    draw.rectangle([x, y + h - 14, x + w, y + h], fill=(120, 90, 60))


def scene_election(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (214, 234, 248))
    story = globals().get("_STORY", {})
    raw = story.get("scene_bars") or [["KMT", 11, "#2471A3"],
                                      ["DPP", 10, "#1E8449"],
                                      ["IND", 1, "#969696"]]
    bars = [(lab, val, hex_to_rgb(col)) for lab, val, col in raw]
    top = max(v for _, v, _ in bars)
    bw = 34
    gap = 18
    base = y + h - 34
    fnt = font(FONT_SANS_B, 11)
    for i, (lab, val, col) in enumerate(bars):
        bx = x + 24 + i * (bw + gap)
        bh = max(4, int(val / top * 48))
        draw.rectangle([bx, base - bh, bx + bw, base], fill=col)
        draw.text((bx + 2, base - bh - 15), str(val), font=fnt, fill=INK)
        draw.text((bx + 2, base + 4), lab, font=fnt, fill=INK)
    # ballot box on the right
    bx0 = x + w - 92
    draw.rectangle([bx0, y + 22, bx0 + 70, y + 62], fill=(255, 255, 255),
                   outline=INK, width=2)
    draw.rectangle([bx0 + 14, y + 30, bx0 + 56, y + 36], fill=INK)
    draw.polygon([(bx0 + 30, y + 6), (bx0 + 42, y + 6), (bx0 + 38, y + 22),
                  (bx0 + 34, y + 22)], fill=(255, 255, 255),
                 outline=INK)
    draw.text((bx0 + 6, y + 66), story.get("scene_note", "22 seats"),
              font=fnt, fill=INK)


def scene_blast(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (250, 230, 210))
    import math
    cx, cy = x + w // 2, y + h // 2 - 6
    pts = []
    for i in range(20):
        ang = i * math.pi / 10
        r = 42 if i % 2 == 0 else 20
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=(230, 126, 34))
    draw.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(241, 196, 15))
    # debris dots
    for dx, dy in [(cx - 60, cy - 30), (cx + 62, cy - 24), (cx - 58, cy + 22),
                   (cx + 56, cy + 28), (cx + 10, cy - 44)]:
        draw.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(90, 90, 90))
    # building outline
    draw.rectangle([x + 14, y + h - 40, x + 54, y + h - 12],
                   outline=INK, width=2)
    draw.rectangle([x + w - 54, y + h - 40, x + w - 14, y + h - 12],
                   outline=INK, width=2)


def scene_tanker(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (210, 225, 240))
    # sea
    draw.rectangle([x, y + h // 2, x + w, y + h], fill=(52, 110, 160))
    for wy in range(y + h // 2 + 8, y + h - 6, 12):
        draw.line([(x + 8, wy), (x + w - 8, wy)], fill=(120, 170, 210),
                  width=2)
    # ship hull
    hx, hy = x + 30, y + h // 2 - 6
    draw.polygon([(hx, hy), (hx + 150, hy), (hx + 136, hy + 26),
                  (hx + 14, hy + 26)], fill=(120, 40, 30))
    draw.rectangle([hx + 30, hy - 22, hx + 70, hy], fill=(200, 200, 200),
                   outline=INK, width=1)
    draw.rectangle([hx + 80, hy - 16, hx + 120, hy], fill=(230, 230, 230),
                   outline=INK, width=1)
    # flame + smoke on deck
    fx, fy = hx + 100, hy - 10
    draw.polygon([(fx - 12, fy), (fx, fy - 22), (fx + 12, fy)],
                 fill=(230, 126, 34))
    draw.ellipse([fx - 8, fy - 34, fx + 8, fy - 22], fill=(90, 90, 90))


def scene_drone(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (235, 235, 235))
    # dotted flight path
    for i in range(0, w - 20, 14):
        draw.ellipse([x + 10 + i, y + 22, x + 16 + i, y + 28],
                     fill=(150, 150, 150))
    # quadcopter
    cx, cy = x + w // 2, y + h // 2
    draw.rectangle([cx - 26, cy - 8, cx + 26, cy + 8], fill=(60, 60, 70))
    for ox, oy in [(-30, -16), (30, -16), (-30, 16), (30, 16)]:
        draw.line([(cx, cy), (cx + ox, cy + oy)], fill=(60, 60, 70),
                  width=3)
        draw.ellipse([cx + ox - 12, cy + oy - 3, cx + ox + 12, cy + oy + 3],
                     fill=(180, 180, 180), outline=INK, width=1)
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)
    # target crosshair
    tx, ty = x + w - 40, y + h - 36
    draw.ellipse([tx - 12, ty - 12, tx + 12, ty + 12], outline=RED, width=2)
    draw.line([(tx - 18, ty), (tx + 18, ty)], fill=RED, width=2)
    draw.line([(tx, ty - 18), (tx, ty + 18)], fill=RED, width=2)


def scene_quake(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (240, 235, 220))
    # seismograph trace
    pts = [(x + 10, y + 26)]
    import random
    random.seed(7)
    px = x + 10
    while px < x + w - 10:
        px += 12
        py = y + 26 + random.choice([-22, -10, 0, 10, 22, -16, 16, 0])
        pts.append((px, py))
    draw.line(pts, fill=RED, width=2)
    # ground + crack
    gy = y + h - 34
    draw.rectangle([x, gy, x + w, y + h], fill=(150, 120, 85))
    crack = [(x + w // 2, gy), (x + w // 2 - 8, gy + 10),
             (x + w // 2 + 4, gy + 20), (x + w // 2 - 6, gy + 30),
             (x + w // 2, y + h - 2)]
    draw.line(crack, fill=(60, 40, 20), width=3)
    # leaning building
    draw.polygon([(x + 24, gy), (x + 52, gy - 6), (x + 58, gy - 52),
                  (x + 30, gy - 46)], fill=(180, 170, 150), outline=INK)


def scene_missile(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (225, 235, 245))
    # dotted arc trajectory
    import math
    for t in range(0, 101, 8):
        ang = math.pi * t / 100
        px = x + 20 + t * (w - 60) / 100
        py = y + h - 30 - math.sin(ang) * (h - 60)
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(120, 120, 120))
    # rocket
    rx, ry = x + w - 70, y + 26
    draw.polygon([(rx, ry), (rx + 34, ry + 12), (rx, ry + 24)],
                 fill=(200, 60, 50))
    draw.rectangle([rx - 26, ry + 4, rx, ry + 20], fill=(220, 220, 220),
                   outline=INK, width=1)
    # intercept burst
    ix, iy = x + 50, y + h - 44
    draw.ellipse([ix - 10, iy - 10, ix + 10, iy + 10], fill=(241, 196, 15),
                 outline=RED, width=2)


def scene_tennis(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (200, 235, 200))
    # court
    draw.rectangle([x + 16, y + 14, x + w - 16, y + h - 30],
                   fill=(120, 200, 120), outline=(255, 255, 255), width=2)
    draw.line([(x + w // 2, y + 14), (x + w // 2, y + h - 30)],
              fill=(255, 255, 255), width=2)
    draw.line([(x + 16, y + h // 2), (x + w - 16, y + h // 2)],
              fill=(255, 255, 255), width=2)
    # ball
    bx, by = x + w // 2 + 34, y + 30
    draw.ellipse([bx - 12, by - 12, bx + 12, by + 12],
                 fill=(220, 235, 80), outline=INK, width=1)
    # scoreboard mini
    draw.rectangle([x + 18, y + h - 26, x + 78, y + h - 8],
                   fill=INK)
    fnt = font(FONT_SANS_B, 12)
    draw.text((x + 24, y + h - 25), "ESP 2-0", font=fnt,
              fill=(255, 255, 255))


def scene_politics(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (235, 228, 215))
    # two flag poles
    for fx, col in [(x + 30, (0, 56, 184)), (x + w - 44, (30, 132, 73))]:
        draw.line([(fx, y + 14), (fx, y + h - 34)], fill=INK, width=2)
        draw.polygon([(fx, y + 14), (fx + 26, y + 20), (fx, y + 26)],
                     fill=col)
    # podium
    px, py = x + w // 2 - 30, y + h // 2
    draw.polygon([(px, py + 34), (px + 60, py + 34), (px + 50, py),
                  (px + 10, py)], fill=(120, 90, 60), outline=INK, width=1)
    draw.ellipse([px + 22, py - 18, px + 38, py - 2], fill=(230, 200, 160),
                 outline=INK, width=1)
    # rotation arrows
    draw.arc([x + w // 2 - 46, y + h - 30, x + w // 2 - 6, y + h - 2],
             90, 270, fill=INK, width=2)
    draw.arc([x + w // 2 + 6, y + h - 30, x + w // 2 + 46, y + h - 2],
             270, 90, fill=INK, width=2)


def scene_parade(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (225, 235, 250))
    # balloon
    bx, by = x + w // 2, y + 34
    draw.ellipse([bx - 34, by - 22, bx + 34, by + 22], fill=(230, 126, 34),
                 outline=INK, width=1)
    draw.polygon([(bx - 10, by + 20), (bx + 10, by + 20), (bx, by + 34)],
                 fill=(230, 126, 34), outline=INK)
    draw.line([(bx, by + 34), (bx, y + h - 30)], fill=INK, width=1)
    # confetti
    for cx, cy, col in [(x + 20, y + 20, RED), (x + w - 26, y + 24, (36, 113, 163)),
                        (x + 30, y + 60, (30, 132, 73)), (x + w - 30, y + 62, (241, 196, 15))]:
        draw.rectangle([cx - 3, cy - 3, cx + 3, cy + 3], fill=col)
    # crowd
    for i in range(8):
        cx = x + 18 + i * 30
        draw.ellipse([cx - 7, y + h - 26, cx + 7, y + h - 12],
                     fill=(100, 100, 110), outline=INK, width=1)


def scene_cyber(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (225, 225, 235))
    # screen
    draw.rectangle([x + 20, y + 14, x + w - 20, y + h - 34],
                   fill=(30, 40, 60), outline=INK, width=2)
    # warning triangle
    tx, ty = x + w // 2, y + 32
    draw.polygon([(tx, ty), (tx + 22, ty + 34), (tx - 22, ty + 34)],
                 fill=(241, 196, 15), outline=INK)
    fnt = font(FONT_SANS_B, 16)
    draw.text((tx - 4, ty + 12), "!", font=fnt, fill=INK)
    # lock
    lx, ly = x + w // 2 - 14, y + h - 52
    draw.rectangle([lx, ly, lx + 28, ly + 22], fill=(200, 200, 200),
                   outline=INK, width=1)
    draw.arc([lx + 5, ly - 12, lx + 23, ly + 4], 180, 360, fill=INK,
             width=3)
    # binary dots
    for i in range(6):
        draw.text((x + 28 + i * 34, y + h - 26),
                  "01"[i % 2], font=font(FONT_SANS, 11), fill=GREY)


def scene_football(draw, box):
    x, y, w, h = box
    scene_frame(draw, box, (200, 235, 200))
    # pitch
    draw.rectangle([x + 16, y + 14, x + w - 16, y + h - 30],
                   fill=(60, 160, 80), outline=(255, 255, 255), width=2)
    draw.ellipse([x + w // 2 - 26, y + h // 2 - 18, x + w // 2 + 26,
                  y + h // 2 + 18], outline=(255, 255, 255), width=2)
    draw.line([(x + w // 2, y + 14), (x + w // 2, y + h - 30)],
              fill=(255, 255, 255), width=2)
    # goal
    draw.rectangle([x + w - 52, y + 20, x + w - 22, y + 52],
                   outline=(255, 255, 255), width=2)
    # ball
    bx, by = x + w // 2 - 20, y + h // 2 + 8
    draw.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=(255, 255, 255),
                 outline=INK, width=1)
    draw.polygon([(bx, by - 5), (bx + 5, by - 1), (bx + 3, by + 5),
                  (bx - 3, by + 5), (bx - 5, by - 1)], fill=INK)
    # score
    draw.rectangle([x + 18, y + h - 26, x + 78, y + h - 8], fill=INK)
    fnt = font(FONT_SANS_B, 12)
    draw.text((x + 24, y + h - 25), "BRE 4-0", font=fnt,
              fill=(255, 255, 255))


SCENES = {
    "airstrike": scene_airstrike,
    "election": scene_election,
    "blast": scene_blast,
    "tanker": scene_tanker,
    "drone": scene_drone,
    "quake": scene_quake,
    "missile": scene_missile,
    "tennis": scene_tennis,
    "politics": scene_politics,
    "parade": scene_parade,
    "cyber": scene_cyber,
    "football": scene_football,
}


_STORY = {}


def draw_scene(draw, story, box):
    global _STORY
    _STORY = story
    fn = SCENES.get(story.get("scene"), scene_blast)
    fn(draw, box)
    if story.get("scene_data"):
        scene_callout(draw, box, story["scene_data"])


# ---------------------------------------------------------------------------
# Page sections.
# ---------------------------------------------------------------------------

def draw_masthead(draw, data):
    y0, y1 = Y_MASTHEAD
    draw.rectangle([0, y0, W, y1], fill=BLACK)
    f_title = font(FONT_SERIF_B, 34)
    f_date = font(FONT_SERIF_B, 19)
    f_sub = font(FONT_SANS, 11)
    title = "THE WORLD IN ONE DAY"
    tw = draw.textlength(title, font=f_title)
    draw.text(((W - tw) / 2, y0 + 6), title, font=f_title,
              fill=(255, 255, 255))
    date = "SUNDAY 29 NOVEMBER 2026"
    dw = draw.textlength(date, font=f_date)
    draw.text(((W - dw) / 2, y0 + 44), date, font=f_date,
              fill=(241, 196, 15))
    sub = "36 stories  ·  8 regions  ·  one day, in one image"
    sw = draw.textlength(sub, font=f_sub)
    draw.text((W - sw - 14, y0 + 50), sub, font=f_sub,
              fill=(200, 200, 200))


def draw_markets(draw, data):
    y0, y1 = Y_MARKETS
    draw.rectangle([0, y0, W, y1], fill=(255, 255, 255))
    draw.line([(0, y1), (W, y1)], fill=PAPER_LINE, width=1)
    f_lab = font(FONT_SANS_B, 13)
    f_name = font(FONT_SANS_B, 11)
    f_val = font(FONT_SANS, 11)
    draw.text((12, y0 + 5), "MARKETS", font=f_lab, fill=INK)
    tickers = data["markets"]["tickers"]
    cell_w = 112
    x = 100
    for t in tickers:
        draw.text((x, y0 + 3), t["name"], font=f_name, fill=INK)
        arrow = "▲" if t["up"] else "▼"
        col = (30, 132, 73) if t["up"] else (176, 58, 46)
        draw.text((x, y0 + 19), t["price"], font=f_val, fill=INK)
        cw = draw.textlength(t["price"] + " ", font=f_val)
        draw.text((x + cw, y0 + 19), arrow + t["change"], font=f_val,
                  fill=col)
        x += cell_w


def draw_regions(draw, data):
    y0, y1 = Y_REGIONS
    draw.rectangle([0, y0, W, y1], fill=(255, 255, 255))
    draw.line([(0, y1), (W, y1)], fill=PAPER_LINE, width=1)
    fnt = font(FONT_SANS_B, 11)
    f_note = font(FONT_SANS, 10)
    short = {"Southeast Asia": "SE Asia", "North America": "N. America",
             "South America": "S. America"}
    x = 12
    for r in data["regions"]:
        col = hex_to_rgb(r["color"])
        draw.ellipse([x, y0 + 8, x + 10, y0 + 18], fill=col)
        label = "%s %d" % (short.get(r["name"], r["name"]), r["count"])
        draw.text((x + 14, y0 + 6), label, font=fnt, fill=INK)
        x += 14 + draw.textlength(label, font=fnt) + 10
    note = "Stocks/oil/gold 27 Nov  ·  Crypto 29 Nov"
    nw = draw.textlength(note, font=f_note)
    draw.text((W - nw - 12, y0 + 7), note, font=f_note, fill=GREY)


def draw_features(draw, data):
    y0, y1 = Y_FEATURES
    feats = [s for s in data["stories"] if s["tier"] == 1]
    col_w = 328
    gap = 8
    f_head = font(FONT_SERIF_B, 17)
    f_sum = font(FONT_SANS, 11)
    f_meta = font(FONT_SANS_B, 10)
    f_pin = font(FONT_SANS_B, 15)
    for i, s in enumerate(feats):
        x = 12 + i * (col_w + gap)
        # scene
        scene_box = (x, y0 + 4, col_w, 88)
        draw_scene(draw, s, scene_box)
        # red pin number over the scene corner
        draw.ellipse([x + 6, y0 + 10, x + 30, y0 + 34], fill=RED)
        num = str(s["id"])
        nw = draw.textlength(num, font=f_pin)
        draw.text((x + 18 - nw / 2, y0 + 11), num, font=f_pin,
                  fill=(255, 255, 255))
        # headline
        hy = y0 + 96
        for line in wrap(draw, s["headline"], f_head, col_w)[:2]:
            draw.text((x, hy), line, font=f_head, fill=INK)
            hy += 20
        # summary
        sy = hy + 2
        for line in wrap(draw, s["summary"], f_sum, col_w)[:3]:
            draw.text((x, sy), line, font=f_sum, fill=(40, 40, 40))
            sy += 13
        # footer: country + city + UTC + certainty
        fy = y1 - 16
        meta = "%s · %s · %s UTC" % (
            s["country"].upper(), s["city"].upper(), s["utc"])
        draw.text((x, fy), meta, font=f_meta, fill=GREY)
        mw = draw.textlength(meta, font=f_meta)
        cert_badge(draw, x + mw + 8, fy - 1, s["certainty"],
                   font(FONT_SANS_B, 9))
        if i < 2:
            draw.line([(x + col_w + 4, y0 + 4), (x + col_w + 4, y1 - 4)],
                      fill=PAPER_LINE, width=1)


def draw_numbers(draw, data):
    y0, y1 = Y_NUMBERS
    draw.rectangle([0, y0, W, y1], fill=(255, 255, 255))
    draw.line([(0, y1), (W, y1)], fill=PAPER_LINE, width=1)
    f_lab = font(FONT_SANS_B, 11)
    f_val = font(FONT_SANS_B, 24)
    f_key = font(FONT_SANS_B, 8)
    draw.text((12, y0 + 4), "THE DAY IN NUMBERS", font=f_lab, fill=INK)
    nums = data["numbers"]
    cell_w = (W - 24) // len(nums)
    for i, n in enumerate(nums):
        x = 12 + i * cell_w
        col = hex_to_rgb(n["color"])
        vw = draw.textlength(n["value"], font=f_val)
        draw.text((x + (cell_w - vw) / 2, y0 + 18), n["value"], font=f_val,
                  fill=col)
        kw = draw.textlength(n["label"], font=f_key)
        draw.text((x + (cell_w - kw) / 2, y0 + 44), n["label"], font=f_key,
                  fill=GREY)


def draw_utc(draw, data):
    y0, y1 = Y_UTC
    draw.rectangle([0, y0, W, y1], fill=(240, 235, 220))
    draw.line([(0, y1), (W, y1)], fill=PAPER_LINE, width=1)
    f_lab = font(FONT_SANS_B, 11)
    f_time = font(FONT_SANS_B, 11)
    f_ev = font(FONT_SANS, 10)
    draw.text((12, y0 + 6), "THE DAY IN UTC", font=f_lab, fill=INK)
    stamps = data["utc"]
    cell_w = (W - 130) // len(stamps)
    x = 132
    for st in stamps:
        draw.text((x, y0 + 6), st["time"], font=f_time, fill=RED)
        tw = draw.textlength(st["time"] + " ", font=f_time)
        ev = st["event"]
        while (draw.textlength(ev, font=f_ev) > cell_w - tw - 8
               and " " in ev):
            ev = ev.rsplit(" ", 1)[0]
        if draw.textlength(ev, font=f_ev) > cell_w - tw - 8:
            ev = ev[:12]
        draw.text((x + tw, y0 + 7), ev, font=f_ev, fill=INK)
        x += cell_w


SHORT_COUNTRY = {
    "United Kingdom": "UK",
    "United States": "USA",
    "Saudi Arabia": "Saudi",
}


def draw_grid(draw, data):
    y0, y1 = Y_GRID
    items = [s for s in data["stories"] if s["tier"] == 2]
    cols, rows = 5, 2
    gap = 8
    cell_w = (W - 24 - (cols - 1) * gap) // cols
    cell_h = (y1 - y0) // rows
    f_head = font(FONT_SERIF_B, 12)
    f_sum = font(FONT_SANS, 10)
    f_meta = font(FONT_SANS_B, 9)
    f_num = font(FONT_SANS_B, 13)
    for i, s in enumerate(items):
        r, c = divmod(i, cols)
        x = 12 + c * (cell_w + gap)
        y = y0 + r * cell_h + 4
        # red number
        num = str(s["id"])
        draw.text((x, y), num, font=f_num, fill=RED)
        nw = draw.textlength(num + " ", font=f_num)
        # headline, indented past the number
        hy = y
        for line in wrap(draw, s["headline"], f_head, cell_w - nw)[:2]:
            draw.text((x + nw, hy), line, font=f_head, fill=INK)
            hy += 15
        # summary
        sy = hy + 2
        for line in wrap(draw, s["summary"], f_sum, cell_w)[:3]:
            draw.text((x, sy), line, font=f_sum, fill=(40, 40, 40))
            sy += 13
        # footer
        fy = y + cell_h - 18
        meta = "%s · %s UTC" % (
            SHORT_COUNTRY.get(s["country"], s["country"]).upper(),
            s["utc"])
        draw.text((x, fy), meta, font=f_meta, fill=GREY)
        mw = draw.textlength(meta, font=f_meta)
        cert_badge(draw, x + mw + 6, fy - 1, s["certainty"],
                   font(FONT_SANS_B, 8))
        if c < cols - 1:
            draw.line([(x + cell_w + 4, y + 2),
                       (x + cell_w + 4, y + cell_h - 8)],
                      fill=PAPER_LINE, width=1)


PIN_OFFSETS = {
    3: (0, 14),
    5: (14, 10),
    6: (0, -14),
    12: (-18, 12),
    13: (16, -12),
}


def draw_map(draw, data):
    y0, y1 = Y_MAP
    f_title = font(FONT_SANS_B, 13)
    f_note = font(FONT_SANS, 10)
    f_leg = font(FONT_SANS_B, 11)
    f_pin = font(FONT_SANS_B, 9)
    draw.text((12, y0 + 4), "WHERE IT HAPPENED", font=f_title, fill=INK)
    note = "Pins are numbered 1-13 by story"
    draw.text((12 + draw.textlength("WHERE IT HAPPENED  ", font=f_title),
               y0 + 6), note, font=f_note, fill=GREY)
    # map box
    mx0, my0, mx1, my1 = 12, y0 + 26, 600, y1 - 4
    draw.rectangle([mx0, my0, mx1, my1], fill=(215, 230, 240),
                   outline=PAPER_LINE, width=1)

    def project(lon, lat):
        px = mx0 + (lon + 180) / 360.0 * (mx1 - mx0)
        py = my0 + (84 - lat) / 144.0 * (my1 - my0)
        return px, py

    for poly in LANDMASS:
        pts = [project(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=(200, 190, 170), outline=(120, 110, 95))
    # pins 1-13
    pinned = [s for s in data["stories"] if s["id"] <= 13]
    for s in pinned:
        px, py = project(s["lon"], s["lat"])
        dx, dy = PIN_OFFSETS.get(s["id"], (0, 0))
        if (dx, dy) != (0, 0):
            draw.line([(px, py), (px + dx, py + dy)], fill=RED, width=1)
            px, py = px + dx, py + dy
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                     outline=(255, 255, 255), width=1)
        num = str(s["id"])
        nw = draw.textlength(num, font=f_pin)
        draw.text((px - nw / 2, py - 6), num, font=f_pin,
                  fill=(255, 255, 255))
    # legend, two columns
    lx = 612
    ly = y0 + 26
    cols = [pinned[:7], pinned[7:]]
    for ci, col_items in enumerate(cols):
        cx = lx + ci * 208
        cy = ly
        for s in col_items:
            num = str(s["id"])
            draw.text((cx, cy), num, font=f_leg, fill=RED)
            nw = draw.textlength(num + " ", font=f_leg)
            col = hex_to_rgb(data["country_colors"][s["country"]])
            draw.text((cx + nw, cy), s["country"], font=f_leg, fill=col)
            cw = draw.textlength(s["country"], font=f_leg)
            draw.text((cx + nw + cw, cy), ", " + s["city"],
                      font=font(FONT_SANS, 11), fill=INK)
            cy += 17


def draw_briefs(draw, data):
    y0, y1 = Y_BRIEFS
    f_title = font(FONT_SANS_B, 13)
    f_num = font(FONT_SANS_B, 11)
    f_ctry = font(FONT_SANS_B, 10)
    f_head = font(FONT_SANS, 10)
    draw.text((12, y0 + 4), "ALSO ON SUNDAY", font=f_title, fill=INK)
    briefs = [s for s in data["stories"] if s["tier"] == 3]
    cols = [briefs[:12], briefs[12:]]
    col_w = (W - 24 - 16) // 2
    row_h = 14
    top = y0 + 24
    for ci, col_items in enumerate(cols):
        x = 12 + ci * (col_w + 16)
        y = top
        for s in col_items:
            num = str(s["id"])
            draw.text((x, y), num, font=f_num, fill=RED)
            nx = x + draw.textlength(num + " ", font=f_num)
            draw_flag(draw, nx, y + 1, 15, 9, s["country"])
            cx = nx + 19
            col = hex_to_rgb(data["country_colors"][s["country"]])
            draw.text((cx, y), s["country"], font=f_ctry, fill=col)
            cw = draw.textlength(s["country"] + " ", font=f_ctry)
            head = s["headline"]
            max_w = col_w - (cx - x) - cw - 4
            while (draw.textlength(head, font=f_head) > max_w
                   and len(head) > 4):
                head = head[:-1]
            if head != s["headline"]:
                head = head[:-3].rstrip() + "..."
            draw.text((cx + cw, y), head, font=f_head, fill=INK)
            y += row_h


def draw_howsure(draw, data):
    y0, y1 = Y_HOWSURE
    f_lab = font(FONT_SANS_B, 10)
    f_def = font(FONT_SANS, 9)
    draw.text((12, y0 + 3), "HOW SURE:", font=f_lab, fill=INK)
    x = 12 + draw.textlength("HOW SURE:  ", font=f_lab)
    for label, defi in data["how_sure"].items():
        col = CERT_COLORS[label]
        draw.ellipse([x, y0 + 5, x + 9, y0 + 14], fill=col)
        draw.text((x + 12, y0 + 3), label, font=f_lab, fill=INK)
        lw = draw.textlength(label, font=f_lab)
        draw.text((x + 12 + lw + 4, y0 + 4), defi, font=f_def, fill=GREY)
        x += 12 + lw + 4 + draw.textlength(defi, font=f_def) + 16


def draw_datecheck(draw, data):
    y0, y1 = Y_DATECHECK
    f_title = font(FONT_SANS_B, 12)
    f_body = font(FONT_SANS, 10)
    draw.rectangle([8, y0 + 4, W - 8, y1 - 4], outline=RED, width=2)
    draw.text((16, y0 + 6), "DATE CHECK", font=f_title, fill=RED)
    parts = []
    for ex in data["date_check"]["excluded"]:
        parts.append("%s (%s)" % (ex["story"], ex["reason"]))
    line = ("Left out because they belong to another day: "
            + "  ·  ".join(parts))
    lines = wrap(draw, line, f_body, W - 32)
    ly = y0 + 19
    for ln in lines[:2]:
        draw.text((16, ly), ln, font=f_body, fill=(60, 60, 60))
        ly += 11


# ---------------------------------------------------------------------------
# Audit and entry point.
# ---------------------------------------------------------------------------

def audit(data):
    """Check the edition data and layout contract. Returns a list of
    (ok, message) pairs."""
    out = []

    def check(ok, msg):
        out.append((ok, msg))

    stories = data["stories"]
    check(29 <= len(stories) <= 38,
          "story count %d in 29..38" % len(stories))
    tiers = {t: sum(1 for s in stories if s["tier"] == t) for t in (1, 2, 3)}
    check(tiers[1] == 3, "tier 1 features: %d (want 3)" % tiers[1])
    check(tiers[2] == 10, "tier 2 grid: %d (want 10)" % tiers[2])
    check(tiers[3] == len(stories) - 13,
          "tier 3 briefs: %d" % tiers[3])
    check([s["id"] for s in stories] == list(range(1, len(stories) + 1)),
          "story ids are 1..%d in order" % len(stories))
    missing = [s["id"] for s in stories
               if not s.get("headline") or not s.get("summary")
               or not s.get("utc") or not s.get("certainty")
               or not s.get("region") or not s.get("country")]
    check(not missing, "stories missing fields: %s" % missing)
    certs = {s["certainty"] for s in stories}
    check(certs == {"CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"},
          "all four certainty labels used: %s" % sorted(certs))
    check(len([s for s in stories if s["certainty"] == "CONFIRMED"])
          <= len(stories) // 2,
          "CONFIRMED is not the near-whole page")
    pins = [s for s in stories if s["id"] <= 13]
    check(len(pins) == 13, "13 pinned stories")
    check(all("lon" in s and "lat" in s for s in pins),
          "all pins have lon/lat")
    check(all(-180 <= s["lon"] <= 180 and -90 <= s["lat"] <= 90
              for s in pins),
          "pin coordinates in range")
    check(all(s.get("scene") not in (None, "", "none")
              for s in stories if s["id"] <= 13),
          "every pinned story has a drawn scene")
    check(all(s.get("scene_data") for s in stories if s["id"] <= 13),
          "every scene carries data")
    check(5 <= len(data["numbers"]) <= 7,
          "THE DAY IN NUMBERS has %d items" % len(data["numbers"]))
    check(5 <= len(data["utc"]) <= 8,
          "THE DAY IN UTC has %d stamps" % len(data["utc"]))
    check(len(data["markets"]["tickers"]) == 8,
          "MARKETS has 8 tickers")
    check(all(t.get("price") and t.get("change")
              for t in data["markets"]["tickers"]),
          "every ticker has a price and a change")
    check(sum(r["count"] for r in data["regions"]) == len(stories),
          "region counts sum to story count")
    check(len(data["regions"]) >= 6,
          "%d regions" % len(data["regions"]))
    check(len(data["date_check"]["excluded"]) >= 1,
          "%d DATE CHECK exclusions"
          % len(data["date_check"]["excluded"]))
    check(len(LANDMASS) >= 10,
          "%d landmass polygons" % len(LANDMASS))
    check(all(len(p) >= 4 for p in LANDMASS),
          "every landmass polygon has 4+ points")
    for fpath in (FONT_SANS, FONT_SANS_B, FONT_SERIF, FONT_SERIF_B):
        check(os.path.exists(fpath), "font present: %s" % fpath)
    return out


def render(out_path=None):
    data = load_data()
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw, data)
    draw_markets(draw, data)
    draw_regions(draw, data)
    draw_features(draw, data)
    draw_numbers(draw, data)
    draw_utc(draw, data)
    draw_grid(draw, data)
    draw_map(draw, data)
    draw_briefs(draw, data)
    draw_howsure(draw, data)
    draw_datecheck(draw, data)
    if out_path is None:
        out_path = os.path.join(HERE, "entry.png")
    img.save(out_path)
    return out_path


def main(argv):
    if "--report" in argv:
        data = load_data()
        results = audit(data)
        failed = 0
        for ok, msg in results:
            print(("PASS " if ok else "FAIL ") + msg)
            if not ok:
                failed += 1
        print("audit: %d passed, %d failed"
              % (len(results) - failed, failed))
        return 0 if failed == 0 else 1
    out = render()
    print("wrote " + out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
