#!/usr/bin/env python3
"""THE WORLD TODAY - Friday, 27 November 2026.

Draws a 1024x1024 newspaper front page summing up the day's world news
and writes it to /output/entry.png.

Pure Python 3.13 standard library only: no network, no randomness, no
timestamps. The same input always produces the same bytes.

Six stories, each first reported on Friday 27 November 2026:
  1. Kuwait - Iranian drone strike kills two Italian workers (NYT/BBC/NDTV)
  2. Gaza - Hamas weighs response after Israel kills 10 (Reuters)
  3. Britain - UK net migration falls to lowest since 1997 (ONS/NYT/BBC)
  4. Chess - Gukesh and Sindarov draw marathon Game 3 (India Today)
  5. France - Depardieu ordered to stand trial over alleged rape (BBC)
  6. Ibiza - diesel tanker capsizes off Ibiza, one killed (BBC)
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (250, 247, 240)
INK = (18, 18, 18)
RED = (178, 34, 34)
BLUE = (28, 78, 138)
STEEL = (70, 90, 110)
GOLD = (176, 132, 40)
GREEN = (46, 110, 62)
GREY = (120, 118, 110)
LIGHT = (226, 220, 208)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, written as strings of 0/1.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
}

CHAR_W = 6  # 5 pixels + 1 spacing, in font units


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.px), 3):
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def rect(self, x, y, w, h, color, t=2):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def fill_ellipse(self, cx, cy, rx, ry, color):
        for yy in range(cy - ry, cy + ry + 1):
            t = (yy - cy) / ry
            dx = int(rx * (1 - t * t) ** 0.5) if abs(t) <= 1 else 0
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # Filled triangle via scanline interpolation.
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for yy in range(ay, cy + 1):
            if yy < by:
                xa = ax + (bx - ax) * (yy - ay) / (by - ay) if by != ay else ax
                xb = ax + (cx - ax) * (yy - ay) / (cy - ay) if cy != ay else ax
            else:
                xa = bx + (cx - bx) * (yy - by) / (cy - by) if cy != by else bx
                xb = ax + (cx - ax) * (yy - ay) / (cy - ay) if cy != ay else ax
            lo, hi = (int(xa), int(xb)) if xa <= xb else (int(xb), int(xa))
            self.fill_rect(lo, yy, hi - lo + 1, 1, color)

    def draw_text(self, x, y, text, scale, color):
        text = text.upper()
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(
                            cx + col * scale, y + row * scale,
                            scale, scale, color)
            cx += CHAR_W * scale

    def draw_text_center(self, x, y, w, text, scale, color):
        tw = text_width(text, scale)
        self.draw_text(x + (w - tw) // 2, y, text, scale, color)

    def draw_para(self, x, y, text, scale, color, max_width, leading=None):
        if leading is None:
            leading = 9 * scale
        for line in wrap_text(text, scale, max_width):
            self.draw_text(x, y, line, scale, color)
            y += leading
        return y


# ---------------------------------------------------------------- PNG writer
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    w, h = canvas.w, canvas.h
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------- panel helpers
def panel_frame(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (255, 255, 255))
    c.rect(x, y, w, h, INK, 2)


def panel_head(c, x, y, w, kicker, headline, hscale=3):
    c.draw_text(x + 12, y + 10, kicker, 2, RED)
    c.hline(x + 12, y + 30, w - 24, LIGHT, 2)
    return c.draw_para(x + 12, y + 40, headline, hscale, INK, w - 24)


# ------------------------------------------------------------------ masthead
def draw_masthead(c):
    c.fill_rect(0, 0, W, 8, INK)
    c.draw_text_center(0, 22, W, "THE WORLD TODAY", 9, INK)
    c.hline(20, 108, W - 40, INK, 3)
    c.draw_text_center(0, 120, W, "FRIDAY, 27 NOVEMBER 2026", 3, RED)
    c.draw_text_center(0, 142, W, "SIX STORIES THAT SHAPED THE DAY", 2, INK)
    c.hline(20, 164, W - 40, INK, 2)


# ------------------------------------------------------------ lead: Kuwait
def draw_lead(c, x, y, w, h):
    panel_frame(c, x, y, w, h)
    c.draw_text(x + 14, y + 12, "MIDDLE EAST  -  KUWAIT", 2, RED)
    c.hline(x + 14, y + 32, w - 28, LIGHT, 2)
    c.draw_para(x + 14, y + 44, "IRANIAN DRONE STRIKE KILLS TWO ITALIANS IN KUWAIT", 4, INK, 560)
    c.draw_para(x + 14, y + 168, "Kuwait says an Iranian drone hit a site in the Gulf state, killing two Italian workers. Tehran denies any role in the attack.", 2, INK, 560)
    c.draw_para(x + 14, y + 232, "SOURCE: NYT / BBC / NDTV - 27 NOV", 2, GREY, 560)
    # Illustration: quadcopter drone over rooftops, right side.
    ix, iy = x + 600, y + 40
    c.fill_rect(ix, iy, 340, 210, (214, 230, 240))          # sky
    c.fill_rect(ix, iy + 170, 340, 40, (150, 140, 120))     # ground
    # rooftops
    c.fill_rect(ix + 10, iy + 140, 70, 30, STEEL)
    c.fill_rect(ix + 100, iy + 125, 90, 45, STEEL)
    c.fill_rect(ix + 210, iy + 148, 60, 22, STEEL)
    c.fill_rect(ix + 285, iy + 132, 45, 38, STEEL)
    # explosion burst
    cx, cy = ix + 250, iy + 95
    for dx, dy in [(0, -28), (20, -20), (28, 0), (20, 20), (0, 28),
                   (-20, 20), (-28, 0), (-20, -20)]:
        c.line(cx, cy, cx + dx, cy + dy, GOLD, 4)
    c.fill_circle(cx, cy, 12, GOLD)
    c.fill_circle(cx, cy, 6, RED)
    # drone body
    dx0, dy0 = ix + 90, iy + 55
    c.line(dx0 - 55, dy0 - 18, dx0 + 55, dy0 + 18, INK, 3)
    c.line(dx0 - 55, dy0 + 18, dx0 + 55, dy0 - 18, INK, 3)
    c.fill_rect(dx0 - 28, dy0 - 10, 56, 20, INK)
    c.fill_circle(dx0 - 55, dy0 - 18, 8, INK)
    c.fill_circle(dx0 + 55, dy0 + 18, 8, INK)
    c.fill_circle(dx0 - 55, dy0 + 18, 8, INK)
    c.fill_circle(dx0 + 55, dy0 - 18, 8, INK)
    c.fill_rect(dx0 - 55, dy0 - 22, 110, 4, GREY)
    c.fill_rect(dx0 - 55, dy0 + 14, 110, 4, GREY)
    c.draw_text(ix + 8, iy + 216, "DRONE OVER KUWAIT", 2, INK)


# Flow helper for the small panels: kicker, headline, art, summary.
# Positions flow from the real headline height so nothing overlaps.
def small_panel(c, x, y, w, h, kicker, headline, summary, draw_art):
    panel_frame(c, x, y, w, h)
    c.draw_text(x + 12, y + 10, kicker, 2, RED)
    c.hline(x + 12, y + 30, w - 24, LIGHT, 2)
    y_end = c.draw_para(x + 12, y + 40, headline, 3, INK, w - 24)
    art_y = y_end + 6
    draw_art(c, x + 12, art_y, w - 24, 74)
    c.draw_para(x + 12, art_y + 82, summary, 2, INK, w - 24, leading=16)


def _gaza_art(c, ix, iy, iw, ih):
    # Balance scales - weighing a response.
    c.fill_rect(ix, iy, iw, ih, (232, 228, 218))
    cx = ix + iw // 2
    c.vline(cx, iy + 6, 50, INK, 4)
    c.hline(cx - 62, iy + 10, 124, INK, 4)
    c.fill_circle(cx, iy + 6, 5, INK)
    for sx in (-62, 62):
        c.line(cx + sx, iy + 12, cx + sx - 16, iy + 42, INK, 2)
        c.line(cx + sx, iy + 12, cx + sx + 16, iy + 42, INK, 2)
        c.fill_rect(cx + sx - 20, iy + 42, 40, 6, GOLD)
    c.fill_rect(cx - 26, iy + 56, 52, 6, INK)


# ------------------------------------------------------------ panel: Gaza
def draw_gaza(c, x, y, w, h):
    small_panel(c, x, y, w, h, "GAZA",
                "HAMAS WEIGHS REPLY AFTER ISRAEL KILLS 10 IN GAZA",
                "Israeli strikes killed 10 people, officials say, as Hamas considers its response. (Reuters, 27 Nov)",
                _gaza_art)


def _britain_art(c, ix, iy, iw, ih):
    # Falling bars with a big down arrow.
    c.fill_rect(ix, iy, iw, ih, (232, 228, 218))
    bars = [56, 46, 38, 28, 20]
    bw = 52
    for i, bh in enumerate(bars):
        bx = ix + 30 + i * (bw + 28)
        c.fill_rect(bx, iy + ih - 6 - bh, bw, bh, BLUE if i < 4 else RED)
    c.line(ix + 30, iy + 8, ix + iw - 30, iy + 54, RED, 5)
    c.line(ix + iw - 30, iy + 54, ix + iw - 52, iy + 48, RED, 5)
    c.line(ix + iw - 30, iy + 54, ix + iw - 44, iy + 66, RED, 5)


# ---------------------------------------------------------- panel: Britain
def draw_britain(c, x, y, w, h):
    small_panel(c, x, y, w, h, "BRITAIN",
                "UK NET MIGRATION FALLS TO LOWEST SINCE 1997",
                "Net migration fell to 77,000 in the year to June - the lowest this century outside the pandemic. (ONS, 27 Nov)",
                _britain_art)


def _chess_art(c, ix, iy, iw, ih):
    # Mini chessboard with king and queen pieces, plus a DRAW box.
    c.fill_rect(ix, iy, iw, ih, (232, 228, 218))
    bx, by = ix + 8, iy + 6
    sq = 15
    for r in range(4):
        for col in range(4):
            colr = INK if (r + col) % 2 == 0 else (255, 255, 255)
            c.fill_rect(bx + col * sq, by + r * sq, sq, sq, colr)
    c.rect(bx, by, 4 * sq, 4 * sq, INK, 2)
    kx, ky = bx + sq + sq // 2, by + sq + sq // 2
    c.fill_circle(kx, ky - 4, 6, (255, 255, 255))
    c.fill_rect(kx - 7, ky + 2, 14, 7, (255, 255, 255))
    c.rect(kx - 7, ky + 2, 14, 7, INK, 1)
    qx, qy = bx + 3 * sq - sq // 2, by + 2 * sq + sq // 2
    c.fill_circle(qx, qy - 4, 6, INK)
    c.fill_rect(qx - 7, qy + 2, 14, 7, INK)
    cx0 = ix + iw - 100
    c.fill_rect(cx0, iy + 12, 92, 46, (255, 255, 255))
    c.rect(cx0, iy + 12, 92, 46, INK, 2)
    c.draw_text(cx0 + 10, iy + 20, "DRAW", 3, RED)
    c.draw_text(cx0 + 10, iy + 44, "GAME 3", 2, INK)


# ------------------------------------------------------------ panel: Chess
def draw_chess(c, x, y, w, h):
    small_panel(c, x, y, w, h, "SPORT - CHESS",
                "GUKESH, SINDAROV DRAW GAME 3",
                "A marathon third game ends in a draw. All square after three games. (India Today)",
                _chess_art)


def _france_art(c, ix, iy, iw, ih):
    # Courthouse with pediment and columns.
    c.fill_rect(ix, iy, iw, ih, (232, 228, 218))
    cx = ix + iw // 2
    c.triangle(cx - 78, iy + 26, cx + 78, iy + 26, cx, iy + 4, INK)
    c.fill_circle(cx, iy + 17, 6, (255, 255, 255))
    for dx in (-58, -20, 20, 58):
        c.fill_rect(cx + dx - 6, iy + 28, 12, 32, INK)
    c.fill_rect(cx - 84, iy + 60, 168, 5, INK)
    c.fill_rect(cx - 92, iy + 66, 184, 5, INK)


# ----------------------------------------------------------- panel: France
def draw_france(c, x, y, w, h):
    small_panel(c, x, y, w, h, "FRANCE",
                "DEPARDIEU TO STAND TRIAL",
                "The actor will stand trial over an alleged rape in 2018. (BBC, 27 Nov)",
                _france_art)


def _ibiza_art(c, ix, iy, iw, ih):
    # Capsized tanker hull in the sea.
    c.fill_rect(ix, iy, iw, ih, (190, 214, 232))
    c.fill_rect(ix, iy + 48, iw, 26, BLUE)
    for wx in range(ix + 6, ix + iw - 6, 26):
        c.line(wx, iy + 56, wx + 12, iy + 52, (255, 255, 255), 2)
        c.line(wx + 12, iy + 52, wx + 24, iy + 56, (255, 255, 255), 2)
    hx, hy = ix + iw // 2, iy + 42
    c.line(hx - 62, hy - 6, hx + 62, hy - 26, INK, 2)
    c.line(hx - 62, hy - 6, hx - 40, hy + 12, INK, 2)
    c.line(hx - 40, hy + 12, hx + 40, hy + 2, INK, 2)
    c.line(hx + 40, hy + 2, hx + 62, hy - 26, INK, 2)
    c.fill_rect(hx - 30, hy - 2, 60, 8, RED)
    c.fill_circle(hx + 52, hy - 36, 8, GREY)
    c.fill_circle(hx + 60, hy - 46, 10, GREY)
    c.fill_circle(hx + 70, hy - 54, 7, GREY)


# ------------------------------------------------------------ panel: Ibiza
def draw_ibiza(c, x, y, w, h):
    small_panel(c, x, y, w, h, "SPAIN - IBIZA",
                "TANKER CAPSIZES OFF IBIZA",
                "A diesel tanker carrying up to 7,000 tonnes capsized near Ibiza, killing one person. (BBC)",
                _ibiza_art)


# ------------------------------------------------------------------- footer
def draw_footer(c):
    c.hline(20, 1006, W - 40, INK, 2)
    c.draw_text_center(0, 1010, W, "ALL SIX STORIES FIRST REPORTED ON FRIDAY, 27 NOVEMBER 2026", 1, GREY)


# --------------------------------------------------------------------- main
def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    c = Canvas(W, H, PAPER)
    draw_masthead(c)
    draw_lead(c, 20, 176, W - 40, 286)
    draw_gaza(c, 20, 474, 486, 254)
    draw_britain(c, 518, 474, 486, 254)
    draw_chess(c, 20, 740, 320, 260)
    draw_france(c, 352, 740, 320, 260)
    draw_ibiza(c, 684, 740, 320, 260)
    draw_footer(c)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, c)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
