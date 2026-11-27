#!/usr/bin/env python3
"""News image: Friday, 27 November 2026.

Draws a one-page newspaper front page summing up the world news of
Friday 27 November 2026 and writes it to /output/entry.png.

Pure Python 3.13 standard library: the PNG encoder is written by hand
(zlib + struct), and text is rendered with a built-in 5x7 bitmap font.
The output is fully deterministic: run it twice and the bytes match.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (18, 18, 18)
NAVY = (20, 33, 61)
RED = (178, 34, 34)
BLUE = (31, 78, 121)
GOLD = (201, 162, 39)
LIGHT = (232, 226, 210)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)
SKY = (24, 38, 66)
ORANGE = (232, 116, 26)
YELLOW = (245, 196, 66)
SEA = (38, 84, 110)
GREEN = (46, 110, 66)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 bits, written as strings of 0/1.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px per glyph cell)."""
    return len(text) * 6 * scale


def wrap_text(text, scale, max_w):
    """Wrap text to lines that fit max_w pixels."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, t=2):
        for yy in range(cy - r - 1, cy + r + 2):
            for xx in range(cx - r - 1, cx + r + 2):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if abs(d - r) <= t / 2:
                    self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            x = round(x0 + (x1 - x0) * i / steps)
            y = round(y0 + (y1 - y0) * i / steps)
            self.rect(x - t // 2, y - t // 2, t, t, color)

    def text(self, x, y, s, scale, color):
        """Draw upper-case text; unknown chars become a blank cell."""
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, color, max_w, leading=None):
        """Wrapped paragraph; returns y after the last line."""
        if leading is None:
            leading = 9 * scale
        for line in wrap_text(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += leading
        return y

    def to_png(self):
        raw = bytearray()
        stride = self.w * 3
        for yy in range(self.h):
            raw.append(0)  # filter: none
            raw += self.px[yy * stride:(yy + 1) * stride]

        def chunk(kind, data):
            c = struct.pack(">I", len(data)) + kind + data
            c += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
            return c

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


# ------------------------------------------------------------- illustrations
def draw_drone_scene(cv, x, y, w, h):
    """Night sky over Kuwait: a drone silhouette and a blast of fire."""
    cv.rect(x, y, w, h, SKY)
    # stars
    for sx, sy in [(x + 30, y + 18), (x + 90, y + 40), (x + 150, y + 14),
                   (x + 210, y + 34), (x + 260, y + 16), (x + 310, y + 44),
                   (x + 60, y + 60), (x + 180, y + 58), (x + 300, y + 66)]:
        cv.rect(sx, sy, 3, 3, WHITE)
    # ground / city silhouette
    cv.rect(x, y + h - 46, w, 46, (12, 20, 36))
    for bx, bw, bh in [(x + 12, 34, 26), (x + 58, 26, 18), (x + 96, 40, 30),
                       (x + 150, 30, 20), (x + 196, 36, 26), (x + 246, 28, 18),
                       (x + 288, 34, 24)]:
        cv.rect(bx, y + h - 46 - bh, bw, bh, (30, 46, 74))
        for wy in range(y + h - 46 - bh + 5, y + h - 50, 9):
            for wx in range(bx + 5, bx + bw - 5, 10):
                cv.rect(wx, wy, 3, 4, YELLOW)
    # explosion burst, right side: layered fireball, no spokes
    ex, ey = x + w - 110, y + 78
    for r, col in [(52, ORANGE), (38, YELLOW), (24, WHITE)]:
        cv.circle(ex, ey, r, col)
    # flame tongues and embers around the fireball
    for fx, fy, fr in [(ex - 58, ey - 34, 9), (ex + 56, ey - 40, 8),
                       (ex - 48, ey + 44, 8), (ex + 50, ey + 38, 9),
                       (ex - 66, ey + 6, 6), (ex + 64, ey - 4, 6)]:
        cv.circle(fx, fy, fr, ORANGE)
    cv.circle(ex - 58, ey - 34, 4, YELLOW)
    cv.circle(ex + 50, ey + 38, 4, YELLOW)
    # drone silhouette, upper left
    dx, dy = x + 88, y + 52
    cv.rect(dx - 34, dy - 6, 68, 12, INK)
    cv.rect(dx - 10, dy - 14, 20, 28, INK)
    cv.rect(dx - 52, dy - 10, 22, 4, INK)
    cv.rect(dx + 30, dy - 10, 22, 4, INK)
    cv.circle(dx - 46, dy - 12, 7, INK)
    cv.circle(dx + 46, dy - 12, 7, INK)
    cv.rect(dx - 6, dy + 14, 4, 16, INK)
    cv.rect(dx - 2, dy + 30, 8, 8, RED)


def draw_storm_scene(cv, x, y, w, h):
    """Grey storm sky, rain and a parade balloon drifting low."""
    cv.rect(x, y, w, h, (58, 74, 92))
    # clouds
    for cx, cy, r in [(x + 40, y + 26, 26), (x + 80, y + 18, 32),
                      (x + 130, y + 30, 24), (x + 190, y + 20, 28),
                      (x + 240, y + 34, 22)]:
        cv.circle(cx, cy, r, (210, 216, 224))
    # rain
    for rx in range(x + 8, x + w - 8, 22):
        cv.line(rx, y + 56, rx - 8, y + 78, (170, 200, 225), 3)
    # balloon (parade balloon, sagging low)
    bx, by = x + w // 2, y + h - 34
    cv.circle(bx, by, 26, RED)
    cv.rect(bx - 26, by - 4, 52, 8, RED)
    cv.circle(bx - 8, by - 6, 4, WHITE)
    cv.circle(bx + 10, by - 6, 4, WHITE)
    cv.line(bx - 12, by + 24, bx - 18, y + h - 8, INK, 2)
    cv.line(bx + 12, by + 24, bx + 20, y + h - 8, INK, 2)
    cv.rect(x, y + h - 10, w, 10, (30, 40, 52))


def draw_tanker_scene(cv, x, y, w, h):
    """A capsized tanker in the sea off Ibiza."""
    cv.rect(x, y, w, h, (126, 178, 205))
    # sun
    cv.circle(x + w - 44, y + 30, 18, YELLOW)
    # capsized hull, tilted
    hx, hy = x + 40, y + h - 46
    cv.line(hx, hy, hx + 150, hy - 22, (40, 40, 40), 22)
    cv.rect(hx + 118, hy - 44, 34, 22, (40, 40, 40))
    cv.rect(hx + 60, hy - 30, 26, 12, RED)
    # smoke from the wreck
    for sx, sy, r in [(hx + 138, hy - 52, 10), (hx + 154, hy - 64, 12),
                      (hx + 170, hy - 52, 9)]:
        cv.circle(sx, sy, r, (120, 120, 120))
    # waves
    for wy in (y + h - 30, y + h - 16):
        for wx in range(x, x + w, 26):
            cv.rect(wx, wy, 14, 4, WHITE)
    # oil sheen
    for ox in range(x + 24, x + w - 20, 30):
        cv.rect(ox, y + h - 12, 18, 5, (30, 30, 40))


def draw_chessboard(cv, x, y, s):
    """Small 8x8 board with a few pieces standing on it."""
    cell = s // 8
    cv.rect(x - 3, y - 3, s + 6, s + 6, GOLD)
    for r in range(8):
        for c in range(8):
            col = WHITE if (r + c) % 2 == 0 else INK
            cv.rect(x + c * cell, y + r * cell, cell, cell, col)
    # white king on e1, black queen on d8, pawns
    for px, py, col in [(4, 7, WHITE), (3, 0, INK), (4, 6, WHITE),
                        (3, 1, INK), (5, 6, WHITE)]:
        cx = x + px * cell + cell // 2
        cy = y + py * cell + cell // 2
        cv.circle(cx, cy, cell // 2 - 2, col)
        cv.ring(cx, cy, cell // 2 - 2, GOLD, 2)


# ------------------------------------------------------------------ layout
def build():
    cv = Canvas(W, H, PAPER)
    m = 36  # outer margin

    # ---- masthead ------------------------------------------------------
    cv.rect(0, 0, W, 118, NAVY)
    cv.text_center(W // 2, 18, "THE WORLD TODAY", 6, WHITE)
    cv.rect(0, 118, W, 6, RED)
    cv.text_center(W // 2, 136, "FRIDAY, 27 NOVEMBER 2026", 5, RED)
    cv.text_center(W // 2, 178, "ONE DAY. ONE PAGE. THE WORLD'S NEWS.",
                   2, GREY)
    cv.hline(m, 198, W - 2 * m, INK, 3)

    # ---- lead story: Kuwait drone strike -------------------------------
    ly = 212
    cv.text(m, ly, "LEAD STORY", 2, RED)
    cv.text(m, ly + 26, "DRONE STRIKE IN", 5, INK)
    cv.text(m, ly + 26 + 42, "KUWAIT KILLS TWO", 5, INK)
    cv.text(m, ly + 26 + 84, "ITALIANS", 5, INK)
    draw_drone_scene(cv, m, ly + 158, 560, 150)
    cv.para(m, ly + 320, "AN IRANIAN DRONE HIT AN AIR-DEFENCE SITE IN "
            "KUWAIT, KILLING TWO ITALIAN WORKERS. TEHRAN DENIES "
            "RESPONSIBILITY AS GULF TENSIONS RISE.", 2, INK, 560, 18)

    # ---- right column: Gaza + UK migration ----------------------------
    rx = m + 596
    cv.text(rx, ly, "MIDDLE EAST", 2, RED)
    cv.text(rx, ly + 26, "ISRAELI STRIKES", 4, INK)
    cv.text(rx, ly + 26 + 34, "KILL 10 IN GAZA", 4, INK)
    cv.para(rx, ly + 104, "HAMAS WEIGHS ITS RESPONSE AFTER THE DEADLIEST "
            "DAY FOR THE FRAGILE CEASEFIRE. AID GROUPS WARN OF A "
            "DEEPENING CRISIS.", 2, INK, W - m - rx, 18)
    cv.hline(rx, ly + 216, W - m - rx, INK, 2)
    cv.text(rx, ly + 232, "EUROPE", 2, RED)
    cv.text(rx, ly + 258, "UK MIGRATION AT", 3, INK)
    cv.text(rx, ly + 258 + 26, "LOWEST SINCE 1997", 3, INK)
    cv.para(rx, ly + 320, "NET MIGRATION FELL TO ITS LOWEST LEVEL IN "
            "NEARLY 30 YEARS, NEW FIGURES SHOW.", 2, INK,
            W - m - rx, 18)

    cv.hline(m, 606, W - 2 * m, INK, 3)

    # ---- middle row: storm + tanker ------------------------------------
    my = 622
    # storm, left
    cv.text(m, my, "UNITED STATES", 2, RED)
    cv.text(m, my + 26, "STORM HALTS", 4, INK)
    cv.text(m, my + 26 + 34, "MACY'S PARADE", 4, INK)
    draw_storm_scene(cv, m, my + 104, 440, 120)
    cv.para(m, my + 234, "THE 100TH THANKSGIVING PARADE IS POSTPONED FOR "
            "THE FIRST TIME AS A HUGE STORM SWEEPS THE EAST COAST. "
            "OVER 500,000 HOMES LOSE POWER.", 2, INK, 440, 18)
    # tanker, right
    tx = m + 476
    cv.text(tx, my, "MEDITERRANEAN", 2, RED)
    cv.text(tx, my + 26, "TANKER CAPSIZES", 4, INK)
    cv.text(tx, my + 26 + 34, "OFF IBIZA", 4, INK)
    draw_tanker_scene(cv, tx, my + 104, 440, 120)
    cv.para(tx, my + 234, "A DIESEL TANKER CARRYING UP TO 7,000 TONNES "
            "CAPSIZES NEAR IBIZA. ONE CREW MEMBER IS DEAD AND A "
            "SPILL IS FEARED.", 2, INK, 440, 18)

    cv.hline(m, 920, W - 2 * m, INK, 3)

    # ---- bottom strip: chess -------------------------------------------
    by = 932
    cv.text(m, by, "SPORT", 2, RED)
    cv.text(m + 110, by, "CHESS: GUKESH HOLDS SINDAROV", 3, INK)
    cv.para(m + 110, by + 28, "GAME 3 OF THE WORLD CHAMPIONSHIP ENDS IN A "
            "MARATHON DRAW. NOTHING SEPARATES THE CHAMPION AND HIS "
            "CHALLENGER AFTER THREE GAMES.", 2, INK, 660, 18)
    draw_chessboard(cv, W - m - 72, by + 2, 72)

    # ---- footer --------------------------------------------------------
    cv.hline(m, 1010, W - 2 * m, INK, 2)
    cv.text_center(W // 2, 1014, "SOURCES: NYT, BBC, REUTERS, INDIA TODAY",
                   1, GREY)

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    data = cv.to_png()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
