#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Thursday 26 November 2026.

A one-page newspaper front page summing up the world's news of
26 November 2026 in a single 1024x1024 image. Drawn entirely in code
with the Python standard library only: a hand-written PNG encoder and
a hand-written 5x7 bitmap font. No network, no fonts, no images loaded
from disk. Deterministic: two runs write byte-identical files.

36 stories, 7 regions. Three hand-drawn hero illustrations, a day-in-
numbers strip, a timeline of the day in order, region columns, a
schematic world map and a date-check box.
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)
INK = (25, 25, 25)
RED = (166, 30, 30)
BLUE = (29, 78, 121)
GREY = (107, 101, 88)
LIGHT = (255, 255, 255)
SKY = (178, 214, 235)
SEA = (46, 111, 148)
DUSK = (232, 164, 96)
SAND = (226, 205, 160)
GREEN = (46, 110, 62)
GOLD = (201, 149, 40)

# ------------------------------------------------------------------- font
# 5x7 bitmap font, all caps. Each glyph: 7 rows of 5 bits ('1' on, '0' off).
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
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap, returns list of lines each <= max_chars."""
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def border(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - r <= d <= r * r + r:
                        self.set(xx, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                    self.set(x, y, c)

    def text(self, s, x, y, scale=1, c=INK, align="left"):
        s = s.upper()
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        cx = x
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                cx += 6 * scale
                continue
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def para(self, text, x, y, width, scale=1, c=INK, gap=2):
        """Wrapped paragraph; returns y after the last line."""
        max_chars = max(1, width // (6 * scale))
        lh = 7 * scale + gap
        for line in wrap(text, max_chars):
            self.text(line, x, y, scale, c)
            y += lh
        return y


# -------------------------------------------------------------- illustrations
def draw_tariffs(cv, x, y, w, h):
    """Container ship under a globe: new tariffs on 14 partners."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 34, w, 34, SEA)
    # sun
    cv.circle(x + w - 42, y + 30, 16, GOLD)
    # globe, top left
    gx, gy, gr = x + 56, y + 46, 26
    cv.circle(gx, gy, gr, BLUE)
    cv.circle(gx, gy, gr, LIGHT, fill=False)
    cv.line(gx - gr, gy, gx + gr, gy, LIGHT)
    cv.line(gx, gy - gr, gx, gy + gr, LIGHT)
    cv.circle(gx - 8, gy - 6, 5, GREEN)
    cv.circle(gx + 9, gy + 8, 6, GREEN)
    # ship hull
    hy = y + h - 52
    cv.poly([(x + 30, hy), (x + w - 30, hy), (x + w - 55, hy + 22),
             (x + 55, hy + 22)], (60, 60, 60))
    cv.rect(x + 34, hy + 6, w - 68, 3, RED)
    # stacked containers
    cols = [(RED, BLUE, GOLD), (BLUE, GOLD, RED), (GOLD, RED, BLUE)]
    cw, chh = 44, 16
    for i in range(3):
        bx = x + 52 + i * 62
        for j, cc in enumerate(cols[i]):
            cv.rect(bx, hy - (j + 1) * chh - 2, cw, chh - 2, cc)
            cv.border(bx, hy - (j + 1) * chh - 2, cw, chh - 2, INK)
    # bridge
    cv.rect(x + w - 78, hy - 34, 22, 34, LIGHT)
    cv.border(x + w - 78, hy - 34, 22, 34, INK)
    cv.rect(x + w - 74, hy - 30, 14, 6, BLUE)
    # waves
    for wx in range(x + 8, x + w - 8, 26):
        cv.line(wx, y + h - 18, wx + 12, y + h - 14, LIGHT, 2)
        cv.line(wx + 12, y + h - 14, wx + 24, y + h - 18, LIGHT, 2)


def draw_gaza(cv, x, y, w, h):
    """City skyline at dawn with smoke: Gaza strike."""
    cv.rect(x, y, w, h, DUSK)
    cv.circle(x + w - 48, y + 34, 18, (250, 226, 150))
    # skyline silhouettes
    heights = [58, 92, 70, 110, 84, 64, 96, 74, 52]
    bw = w // len(heights)
    for i, hh in enumerate(heights):
        bx = x + i * bw + 3
        cv.rect(bx, y + h - 30 - hh, bw - 6, hh + 30, (64, 52, 48))
        # lit windows
        for wy in range(y + h - 30 - hh + 8, y + h - 34, 14):
            for wx in range(bx + 5, bx + bw - 10, 10):
                if (wx + wy) % 20 < 10:
                    cv.rect(wx, wy, 3, 4, GOLD)
    # smoke plumes
    for sx, sy, sr in [(x + 70, y + 42, 12), (x + 96, y + 26, 16),
                       (x + 128, y + 34, 10), (x + 210, y + 30, 13),
                       (x + 238, y + 18, 15)]:
        cv.circle(sx, sy, sr, (120, 116, 108))
        cv.circle(sx + 4, sy - 4, sr - 4, (140, 136, 128))
    # ground line
    cv.rect(x, y + h - 30, w, 30, (52, 44, 40))


def draw_economy(cv, x, y, w, h):
    """Rising bars and arrow: US GDP 4.3%, inflation 3.8%."""
    cv.rect(x, y, w, h, LIGHT)
    cv.border(x, y, w, h, INK)
    base = y + h - 26
    bars = [34, 52, 44, 74, 96]
    bw = 30
    gap = 14
    bx = x + 34
    for i, bh in enumerate(bars):
        col = BLUE if i < 4 else RED
        cv.rect(bx + i * (bw + gap), base - bh, bw, bh, col)
        cv.border(bx + i * (bw + gap), base - bh, bw, bh, INK)
    cv.hline(x + 16, base, w - 32, INK, 2)
    # rising arrow
    pts = [(x + 30, base - 30), (x + 90, base - 56), (x + 150, base - 44),
           (x + 210, base - 78), (x + 268, base - 100)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED, 3)
    hx, hy = pts[-1]
    cv.poly([(hx, hy), (hx - 16, hy + 2), (hx - 4, hy + 14)], RED)
    # dollar sign
    cv.text("$", x + w - 56, y + 22, 4, GREEN)
    cv.text("4.3%", x + 34, y + 14, 2, BLUE)


def draw_map(cv, x, y, w, h):
    """Schematic world map with story pins."""
    cv.rect(x, y, w, h, (222, 232, 222))
    cv.border(x, y, w, h, INK)
    # rough continent blobs (schematic, not to scale)
    land = (96, 128, 84)
    cv.poly([(x + 8, y + 22), (x + 46, y + 14), (x + 62, y + 30),
             (x + 44, y + 62), (x + 22, y + 70), (x + 6, y + 48)], land)  # N America
    cv.poly([(x + 52, y + 78), (x + 74, y + 72), (x + 78, y + 96),
             (x + 62, y + 112), (x + 50, y + 96)], land)  # S America
    cv.poly([(x + 104, y + 26), (x + 132, y + 18), (x + 140, y + 34),
             (x + 124, y + 48), (x + 106, y + 42)], land)  # Europe
    cv.poly([(x + 118, y + 52), (x + 150, y + 48), (x + 156, y + 80),
             (x + 138, y + 108), (x + 122, y + 84)], land)  # Africa
    cv.poly([(x + 158, y + 18), (x + 208, y + 12), (x + 224, y + 34),
             (x + 200, y + 66), (x + 172, y + 58), (x + 156, y + 36)], land)  # Asia
    cv.poly([(x + 206, y + 92), (x + 226, y + 88), (x + 230, y + 102),
             (x + 214, y + 108), (x + 204, y + 100)], land)  # Oceania
    # pins: (x, y, colour)
    pins = [(30, 40, RED), (120, 32, RED), (176, 40, BLUE), (140, 66, RED),
            (66, 92, BLUE), (216, 98, BLUE), (196, 30, BLUE)]
    for px, py, pc in pins:
        cv.circle(x + px, y + py, 4, pc)
        cv.circle(x + px, y + py, 2, LIGHT)
    cv.text("WORLD MAP: 7 REGIONS, 36 STORIES", x + 6, y + h - 14, 1, INK)


# ------------------------------------------------------------------- content
HEROES = [
    {
        "art": draw_tariffs,
        "kicker": "TRADE - WASHINGTON",
        "headline": "US HITS 14 PARTNERS WITH NEW TARIFFS",
        "standfirst": "Levies aimed at China, the EU, India and more over industrial overcapacity.",
        "source": "REUTERS",
    },
    {
        "art": draw_gaza,
        "kicker": "MIDDLE EAST - GAZA CITY",
        "headline": "GAZA STRIKE KILLS HAMAS SECURITY CHIEF AND FAMILY",
        "standfirst": "Dawn raid kills Mohammed Abu al-Ouf, his wife and two teenage daughters.",
        "source": "AL JAZEERA",
    },
    {
        "art": draw_economy,
        "kicker": "ECONOMY - WASHINGTON",
        "headline": "US GDP 4.3% AS INFLATION RUNS 3.8%",
        "standfirst": "Growth beats forecasts in the second estimate; price gains stay hot.",
        "source": "BEA / REUTERS",
    },
]

NUMBERS = [
    ("36", "STORIES"),
    ("7", "REGIONS"),
    ("14", "TARIFF PARTNERS"),
    ("4.3%", "US GDP GROWTH"),
    ("19", "KILLED IN SUDAN"),
    ("17 HRS", "CARTAGENA ORDEAL"),
]

TIMELINE = [
    ("04:00", "GAZA DAWN STRIKE"),
    ("13:30", "US GDP 4.3% + PCE 3.8%"),
    ("PM", "TARIFFS UNVEILED"),
    ("EVE", "CARTAGENA FREED"),
    ("NIGHT", "KRAGUJEVAC SHOOTING"),
    ("20:00", "UCL KICK-OFFS"),
]

REGIONS = [
    ("EUROPE", "6", [
        "KYIV: 5 RUSSIAN JETS HIT AT SAVASLEYKA",
        "KRAGUJEVAC SCHOOL SHOOTING WOUNDS TWO",
        "PUIGDEMONT PLANS DEC 12 RETURN TO SPAIN",
        "LONDON, BRUSSELS AGREE CLOSER TIES",
        "SANCHEZ WARNS OF RIGHT-WING RULE",
        "UCL TONIGHT: 9 TIES, PSG HOST ROMA",
    ]),
    ("MIDDLE EAST", "5", [
        "GAZA STRIKE KILLS HAMAS SECURITY CHIEF",
        "IRAN RATIONS POWER AS ENERGY CRISIS DEEPENS",
        "KNESSET ADVANCES OCT 7 STATE INQUIRY",
        "HOUTHIS 60 KM FROM ADEN; QATAR GP ON",
        "SAUDI COALITION INTERCEPTS HOUTHI STRIKES",
    ]),
    ("ASIA-PACIFIC", "5", [
        "CHINA TO DUTCH: KEEP TRADE FAIR",
        "NORTH KOREA ORDERS SWISS DIPLOMAT OUT",
        "GUKESH V SINDAROV: WORLD CHESS GAME 3",
        "INDIA: CONSTITUTION DAY, 6,000 NEW IIT SEATS",
        "DELHI COURT HEARS DAS CASE TODAY",
    ]),
    ("AMERICAS", "9", [
        "US HITS 14 PARTNERS WITH NEW TARIFFS",
        "US GDP 4.3% AS INFLATION RUNS 3.8%",
        "ANTHROPIC SHARES SLIDE BELOW $80",
        "CARTAGENA HOSTAGES FREED AFTER 17 HRS",
        "PLANE CRASH OFF MISSISSIPPI KILLS 6",
        "ABREGO GARCIA LANDS IN SPAIN",
        "TRUMP TO TALK HEALTH COVER WITH EL-SAYED",
        "THANKSGIVING DAY AS STORM HITS EAST COAST",
        "ALASKA ENDS VOTER-ROLL DEAL WITH DOJ",
    ]),
    ("AFRICA", "5", [
        "RAMAPHOSA WINS FARMGATE COURT FIGHT",
        "RSF DRONE STRIKES KILL 19 IN SUDAN",
        "ARREST WARRANT FOR MUGABE'S SON",
        "GUINEA GOLD CRACKDOWN PUSHES THOUSANDS TO MALI",
        "SAHEL INSURGENTS USE DRONES IN WAR",
    ]),
    ("OCEANIA", "2", [
        "SOLOMONS DROPS CHINA PACT FOR AUSTRALIA TREATY",
        "FIJI TO SHUT SCHOOLS AS DROUGHT WORSENS",
    ]),
    ("WORLD", "4", [
        "SYRIA CLEARS MINES AFTER BLAST KILLS 4 CHILDREN",
        "SAUDI NATIONAL KIDNAPPED IN NIGER",
        "KUSHNER PUSHES EUROPE-MOSCOW TALKS",
        "US SHELVES RUSSIA-DEALS PLAN TO END WAR",
    ]),
]

# --------------------------------------------------------------------- draw
def draw_page():
    cv = Canvas(W, H, PAPER)
    M = 24
    CW = W - 2 * M  # 976

    # ---- masthead
    cv.hline(M, 24, CW, INK, 3)
    cv.text("THE WORLD IN ONE DAY", M + CW // 2, 36, 5, INK, align="center")
    cv.text("THURSDAY, 26 NOVEMBER 2026", M, 84, 2, INK)
    cv.text("36 STORIES - 7 REGIONS - ONE PAGE", M + CW, 84, 2, RED,
            align="right")
    cv.hline(M, 106, CW, INK, 2)
    cv.hline(M, 110, CW, INK, 1)

    # ---- day in numbers
    ny, nh = 120, 42
    bw = (CW - 5 * 8) // 6
    for i, (num, label) in enumerate(NUMBERS):
        bx = M + i * (bw + 8)
        cv.rect(bx, ny, bw, nh, LIGHT)
        cv.border(bx, ny, bw, nh, INK)
        cv.text(num, bx + bw // 2, ny + 5, 2, RED, align="center")
        cv.text(label, bx + bw // 2, ny + 26, 1, INK, align="center")

    # ---- heroes
    hy, hh = 172, 296
    colw = (CW - 2 * 8) // 3
    for i, hero in enumerate(HEROES):
        hx = M + i * (colw + 8)
        cv.border(hx, hy, colw, hh, INK)
        hero["art"](cv, hx + 6, hy + 6, colw - 12, 148)
        ty = hy + 162
        cv.text(hero["kicker"], hx + 8, ty, 1, RED)
        ty += 12
        ty = cv.para(hero["headline"], hx + 8, ty, colw - 16, 2, INK, gap=2)
        ty += 4
        ty = cv.para(hero["standfirst"], hx + 8, ty, colw - 16, 1, INK,
                      gap=2)
        cv.text(hero["source"], hx + 8, hy + hh - 16, 1, GREY)

    # ---- timeline
    ty0 = 480
    cv.hline(M, ty0, CW, INK, 2)
    cv.text("THE DAY, IN ORDER", M, ty0 + 8, 2, INK)
    cv.text("ALL TIMES UTC", M + CW, ty0 + 8, 1, GREY, align="right")
    tw = CW // 6
    for i, (t, what) in enumerate(TIMELINE):
        tx = M + i * tw
        cv.text(t, tx + 4, ty0 + 30, 2, RED)
        cv.para(what, tx + 4, ty0 + 50, tw - 10, 1, INK, gap=1)
        if i:
            cv.vline(tx, ty0 + 30, 44, GREY)

    # ---- region grid, row A
    gy = 556
    gh = 192
    colw2 = (CW - 3 * 8) // 4
    for i, (name, count, stories) in enumerate(REGIONS[:4]):
        gx = M + i * (colw2 + 8)
        cv.rect(gx, gy, colw2, 22, BLUE if i % 2 == 0 else RED)
        cv.text(name + "  (" + count + ")", gx + 8, gy + 7, 1, LIGHT)
        sy = gy + 30
        for s in stories:
            sy = cv.para("* " + s, gx + 4, sy, colw2 - 8, 1, INK, gap=2)
            sy += 5

    # ---- region grid, row B
    gy2 = gy + gh + 10
    for i, (name, count, stories) in enumerate(REGIONS[4:7]):
        gx = M + i * (colw2 + 8)
        cv.rect(gx, gy2, colw2, 22, RED if i % 2 == 0 else BLUE)
        cv.text(name + "  (" + count + ")", gx + 8, gy2 + 7, 1, LIGHT)
        sy = gy2 + 30
        for s in stories:
            sy = cv.para("* " + s, gx + 4, sy, colw2 - 8, 1, INK, gap=2)
            sy += 5
    # map + date check, last column of row B
    mx = M + 3 * (colw2 + 8)
    draw_map(cv, mx, gy2, colw2, 118)
    dy = gy2 + 126
    cv.rect(mx, dy, colw2, 66, LIGHT)
    cv.border(mx, dy, colw2, 66, RED, 2)
    cv.text("DATE CHECK", mx + 8, dy + 6, 1, RED)
    cv.para("EVERY STORY FIRST REPORTED 26 NOV 2026 IN SOME TIME ZONE.",
            mx + 8, dy + 20, colw2 - 16, 1, INK, gap=2)

    # ---- footer
    fy = 962
    cv.hline(M, fy, CW, INK, 2)
    cv.text("SOURCES: REUTERS - AL JAZEERA - STARLIT DAILY - AP - BBC - CNN - FT - RNZ",
            M + CW // 2, fy + 10, 1, GREY, align="center")
    cv.text("DRAWN BY HAND IN CODE - NO PHOTOGRAPHS - ALL 36 STORIES ON THIS PAGE",
            M + CW // 2, fy + 24, 1, GREY, align="center")
    return cv


# ---------------------------------------------------------------------- png
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    data += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    return len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = draw_page()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
