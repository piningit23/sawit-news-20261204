#!/usr/bin/env python3
"""news-image-20261204: draw a newspaper front page summing up the world news
of Friday 4 December 2026 as a 1024x1024 PNG.

Pure Python 3.13 standard library only (zlib, struct, os). No network, no
randomness, no timestamps: two runs produce byte-identical output.
The image is drawn entirely from code: a hand-built 5x7 bitmap font and
simple vector shapes (rectangles, circles, polygons).
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
INK = (18, 24, 32)
NAVY = (16, 36, 62)
NAVY_DK = (10, 26, 46)
GOLD = (232, 182, 76)
RED = (178, 34, 34)
WHITE = (255, 255, 255)
GREY = (90, 96, 104)
LIGHT = (226, 232, 238)
PANEL = (255, 255, 255)
BLUE = (52, 96, 140)
MAPLAND = (176, 196, 214)
MAPLINE = (110, 135, 160)
SKY = (214, 230, 240)
SUN = (232, 182, 76)
GREEN = (46, 110, 70)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 pixels, '#' = on, '.' = off.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "10001", "01111", "00001"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '|': ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    '\u2022': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    max_chars = max(1, (max_w + scale) // (6 * scale))
    words = s.split(' ')
    lines, cur = [], ''
    for w_ in words:
        cand = w_ if not cur else cur + ' ' + w_
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w_
            while len(cur) > max_chars:  # very long word: hard split
                lines.append(cur[:max_chars])
                cur = cur[max_chars:]
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def border(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c)

    def poly(self, pts, c):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                ch2 = '?'
                g = FONT[ch2]
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill_rect(cx + col * scale, y + row * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, scale, c, cx0=0, cx1=None):
        if cx1 is None:
            cx1 = self.w
        w_ = text_width(s, scale)
        self.text(cx0 + (cx1 - cx0 - w_) // 2, y, s, scale, c)


# ---------------------------------------------------------------- world map
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 73), (-60, 60), (-55, 47), (-65, 45), (-75, 35), (-80, 25),
     (-90, 20), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49),
     (-140, 60), (-155, 58), (-165, 60)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 70), (-30, 68), (-20, 70), (-25, 76), (-55, 76)],
    # South America
    [(-80, 10), (-75, 10), (-65, 10), (-55, 5), (-50, 0), (-40, -5),
     (-35, -8), (-40, -20), (-48, -28), (-55, -35), (-65, -40), (-70, -50),
     (-70, -55), (-75, -50), (-75, -35), (-80, -20), (-80, -5)],
    # Europe
    [(-10, 36), (-5, 44), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (30, 70), (25, 71),
     (18, 69), (12, 65), (5, 60), (5, 58), (-5, 58), (-10, 54), (-10, 48)],
    # Africa
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (43, 11), (48, 10), (51, 12), (44, 0), (40, -10), (35, -18),
     (32, -28), (26, -33), (18, -35), (15, -27), (12, -18), (9, -1), (9, 4),
     (-8, 4), (-13, 8)],
    # Asia
    [(30, 70), (40, 68), (50, 70), (60, 70), (70, 73), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 70), (170, 67), (178, 65), (170, 60), (162, 56), (158, 52),
     (150, 60), (142, 50), (140, 40), (135, 35), (130, 33), (127, 35),
     (122, 38), (120, 30), (115, 22), (110, 20), (105, 10), (100, 8),
     (98, 15), (95, 20), (90, 22), (85, 20), (80, 15), (75, 10), (72, 20),
     (68, 23), (62, 25), (58, 26), (55, 26), (50, 29), (48, 30), (45, 30),
     (40, 35), (35, 36), (30, 36), (30, 42), (28, 45), (28, 48), (30, 55),
     (35, 60), (40, 65)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (150, -25),
     (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
]

# (number, draw lon, draw lat, label) - draw coords nudged so close
# European / South Asian dots do not overlap on the small map.
DOTS = [
    (1, 116, 40, "BEIJING - KIM GOES HOME"),
    (2, 26, 55, "KYIV - MALL STRIKE KILLS 4"),
    (3, -77, 39, "WASHINGTON - HUANG GRILLED"),
    (4, 72, 31, "NEW DELHI - SEATS BILLS"),
    (5, 2, 44, "GENEVA - GUKESH DRAWS GAME 7"),
    (6, 38, 37, "ANKARA - QUAKE FELT"),
    (7, 92, 24, "KATHMANDU - FLOOD DEATH TOLL"),
    (8, -16, 18, "NOUAKCHOTT - BOAT TRAGEDY"),
]


def draw_map(cv, x0, y0, w, h):
    cv.fill_rect(x0, y0, w, h, SKY)
    cv.border(x0, y0, w, h, INK, 1)
    for cont in CONTINENTS:
        pts = []
        for lon, lat in cont:
            px = x0 + int((lon + 180) / 360 * w)
            py = y0 + int((75 - lat) / 130 * h)
            pts.append((px, py))
        cv.poly(pts, MAPLAND)
    for num, lon, lat, _ in DOTS:
        px = x0 + int((lon + 180) / 360 * w)
        py = y0 + int((75 - lat) / 130 * h)
        cv.circle(px, py, 11, RED)
        cv.text(px - 6, py - 7, str(num), 2, WHITE)


# ---------------------------------------------------------------- train art
def draw_train_scene(cv, x0, y0, w, h):
    cv.fill_rect(x0, y0, w, h, SKY)
    # sun
    cv.circle(x0 + w - 52, y0 + 34, 22, SUN)
    # mountains
    cv.poly([(x0, y0 + h), (x0 + 70, y0 + 78), (x0 + 150, y0 + h)], (150, 170, 150))
    cv.poly([(x0 + 110, y0 + h), (x0 + 210, y0 + 62), (x0 + 300, y0 + h)], (120, 150, 135))
    cv.poly([(x0 + 230, y0 + h), (x0 + 300, y0 + 84), (x0 + w, y0 + h)], (150, 170, 150))
    # ground
    cv.fill_rect(x0, y0 + h - 34, w, 34, (96, 120, 96))
    cv.fill_rect(x0, y0 + h - 40, w, 6, (70, 90, 70))
    # flags on poles
    cv.vline(x0 + 26, y0 + 26, 46, INK, 3)
    cv.fill_rect(x0 + 29, y0 + 26, 34, 20, RED)
    cv.text(x0 + 36, y0 + 29, "*", 2, GOLD)
    cv.vline(x0 + w - 66, y0 + 26, 46, INK, 3)
    cv.fill_rect(x0 + w - 63, y0 + 26, 34, 20, BLUE)
    cv.circle(x0 + w - 52, y0 + 36, 6, WHITE)
    # train body
    ty = y0 + h - 92
    cv.fill_rect(x0 + 40, ty, w - 80, 44, NAVY)
    cv.fill_rect(x0 + 40, ty, w - 80, 6, GOLD)
    cv.fill_rect(x0 + 40, ty + 44, w - 80, 6, RED)
    # windows
    for i in range(6):
        wx = x0 + 58 + i * 42
        cv.fill_rect(wx, ty + 12, 28, 20, (200, 225, 240))
        cv.vline(wx + 13, ty + 12, 20, NAVY, 2)
    # wheels
    for i in range(4):
        wx = x0 + 78 + i * 66
        cv.circle(wx, ty + 56, 9, INK)
        cv.circle(wx, ty + 56, 4, GREY)
    # rails
    cv.hline(x0, ty + 66, w, INK, 3)
    cv.text_center(y0 + h - 26, "KIM'S TRAIN LEAVES CHINA", 2, WHITE, x0, x0 + w)


# ---------------------------------------------------------------- panels
def story_panel(cv, x, y, w, h, kicker, kcolor, headline, body):
    cv.fill_rect(x, y, w, h, PANEL)
    cv.border(x, y, w, h, INK, 1)
    cv.fill_rect(x, y, w, 4, kcolor)
    cv.text(x + 12, y + 12, kicker, 2, kcolor)
    lines = wrap_text(headline, 3, w - 24)
    yy = y + 30
    for ln in lines[:2]:
        cv.text(x + 12, yy, ln, 3, INK)
        yy += 24
    blines = wrap_text(body, 2, w - 24)
    yy = y + 80
    for ln in blines[:2]:
        cv.text(x + 12, yy, ln, 2, (48, 54, 62))
        yy += 15


# ---------------------------------------------------------------- build
def build():
    cv = Canvas(W, H, PAPER)
    cv.border(6, 6, W - 12, H - 12, NAVY, 2)
    cv.border(10, 10, W - 20, H - 20, NAVY, 1)

    # ---- masthead
    cv.fill_rect(12, 12, W - 24, 96, NAVY)
    cv.text_center(26, "THE WORLD TODAY", 6, WHITE, 12, W - 12)
    cv.text_center(72, "FRIDAY  -  4 DECEMBER 2026", 3, GOLD, 12, W - 12)
    cv.hline(12, 108, W - 24, GOLD, 3)

    # ---- lead story
    lx, ly, lw, lh = 16, 118, 992, 170
    cv.fill_rect(lx, ly, lw, lh, PANEL)
    cv.border(lx, ly, lw, lh, INK, 2)
    cv.text(lx + 14, ly + 12, "LEAD  -  ASIA", 2, RED)
    cv.text(lx + 14, ly + 34, "KIM HEADS HOME AFTER", 4, INK)
    cv.text(lx + 14, ly + 66, "FIRST STATE VISIT TO CHINA", 4, INK)
    lead_body = ("North Korea's leader left China by train on Friday, calling the trip a step to "
                 "a 'new higher stage' in ties with Beijing.")
    yy = ly + 104
    for ln in wrap_text(lead_body, 2, 620):
        cv.text(lx + 14, yy, ln, 2, (48, 54, 62))
        yy += 17
    draw_train_scene(cv, lx + 656, ly + 10, 322, 150)

    # ---- section label
    cv.text(16, 296, "THE DAY IN SIX STORIES", 2, NAVY)
    cv.hline(292, 302, 716, NAVY, 2)

    # ---- six story panels
    panels = [
        ("UKRAINE", RED, "RUBIO: WAR COULD SPREAD",
         "US warns NATO the war may widen; Kyiv mall strike kills four."),
        ("TECHNOLOGY", BLUE, "HUANG GRILLED IN SENATE",
         "Nvidia chief faces senators over China chip ties and a spy affair."),
        ("CLIMATE", GREEN, "RECORD EL NINO TO LAST INTO 2027",
         "Strongest since 1950, says the WMO, with more heat, floods and droughts."),
        ("INDIA", RED, "PARLIAMENT PASSES WOMEN'S SEATS BILLS",
         "Delimitation and reservation bills clear both houses; a bigger house ahead."),
        ("MARKETS", BLUE, "JOBS REPORT AND RBI DECISION DUE TODAY",
         "US payrolls and India's rate call land Friday; the Fed meets next week."),
        ("SPORT", GREEN, "GUKESH DRAWS GAME 7 IN GENEVA",
         "World champion holds Sindarov. IPL lists 282 players for its 2027 auction."),
    ]
    px0, py0 = 16, 308
    pw, ph, gap = 488, 112, 16
    for i, (kick, kc, head, body) in enumerate(panels):
        x = px0 + (i % 2) * (pw + gap)
        y = py0 + (i // 2) * (ph + 10)
        story_panel(cv, x, y, pw, ph, kick, kc, head, body)

    # ---- map
    my = 672
    cv.text(16, my, "WHERE THE NEWS HAPPENED", 2, NAVY)
    cv.hline(316, my + 6, 692, NAVY, 2)
    draw_map(cv, 16, my + 20, 600, 130)
    lx2 = 636
    for i, (num, lon, lat, label) in enumerate(DOTS):
        yy = my + 20 + i * 15
        cv.circle(lx2 + 10, yy + 6, 7, RED)
        cv.text(lx2 + 4, yy, str(num), 2, WHITE)
        cv.text(lx2 + 26, yy, label, 2, INK)

    # ---- world in brief
    by = 820
    cv.fill_rect(16, by, 992, 172, PANEL)
    cv.border(16, by, 992, 172, INK, 1)
    cv.fill_rect(16, by, 992, 26, NAVY)
    cv.text(28, by + 6, "WORLD IN BRIEF", 2, WHITE)
    cv.text(768, by + 6, "FIRST REPORTED TODAY", 2, GOLD)
    briefs_l = [
        "Nepal: 5,366 dead in August floods",
        "Migrant boat sinks off Mauritania",
        "Gaza floods drown boy; fuel runs low",
        "Norway ousts Nobel Peace Prize chair",
        "Carney drops 2030 climate target",
    ]
    briefs_r = [
        "EU boards suspected Russian shadow ship",
        "China tested a space weapon in Oct: US",
        "US court split over assault-rifle bans",
        "Israel: Eisenkot coalition bid back on",
        "Crypto value falls below $2 trillion",
    ]
    for i, b in enumerate(briefs_l):
        cv.text(28, by + 40 + i * 26, "\u2022 " + b, 2, INK)
    for i, b in enumerate(briefs_r):
        cv.text(520, by + 40 + i * 26, "\u2022 " + b, 2, INK)

    # ---- footer
    cv.text_center(1000, "SOURCES: REUTERS, BBC, AP, THE HINDU  -  FRIDAY 4 DECEMBER 2026", 2, GREY)

    return cv


# ---------------------------------------------------------------- png write
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


def write_png(cv, path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * W * 3:(y + 1) * W * 3]
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
