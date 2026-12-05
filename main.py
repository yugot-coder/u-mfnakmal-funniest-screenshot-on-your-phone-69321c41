#!/usr/bin/env python3
"""Funniest Screenshot On Your Phone -- make.fun entry (program/v1).

Writes one image to /output/entry.png: a realistic-looking phone
screenshot of a chat that lands its joke fast -- a wrong-number text
that turns out to be Dad. Pure standard library only: the PNG is
encoded by hand (zlib) and the text is drawn with an embedded 5x7
bitmap font, so the grader needs nothing installed.

The humour is situational (a chat that simply happened), readable at
a glance, and the phone chrome (status bar, app header, bubbles,
timestamps, read ticks, input bar) is drawn to read as a captured
screen rather than a composed picture.
"""

import math
import os
import struct
import zlib

W, H = 768, 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, rows top to bottom, '#' = on.
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "a": ("     ", "     ", " ### ", "    #", " ####", "#   #", " ####"),
    "b": ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#### "),
    "c": ("     ", "     ", " ####", "#    ", "#    ", "#    ", " ####"),
    "d": ("    #", "    #", " ####", "#   #", "#   #", "#   #", " ####"),
    "e": ("     ", "     ", " ### ", "#   #", "#####", "#    ", " ### "),
    "f": ("  ## ", " #  #", " #   ", "#### ", " #   ", " #   ", " #   "),
    "g": ("     ", "     ", " ####", "#   #", "#   #", " ####", "    #"),
    "h": ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    "i": ("  #  ", "     ", " ##  ", "  #  ", "  #  ", "  #  ", " ### "),
    "j": ("   # ", "     ", "  ## ", "   # ", "   # ", "   # ", "   # "),
    "k": ("#    ", "#    ", "#  # ", "# #  ", "##   ", "# #  ", "#  # "),
    "l": (" ##  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "m": ("     ", "     ", "## # ", "# # #", "# # #", "# # #", "# # #"),
    "n": ("     ", "     ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    "o": ("     ", "     ", " ### ", "#   #", "#   #", "#   #", " ### "),
    "p": ("     ", "     ", "#### ", "#   #", "#   #", "#### ", "#    "),
    "q": ("     ", "     ", " ####", "#   #", "#   #", " ####", "    #"),
    "r": ("     ", "     ", "# ## ", "##  #", "#    ", "#    ", "#    "),
    "s": ("     ", "     ", " ####", "#    ", " ### ", "    #", "#### "),
    "t": (" #   ", " #   ", "#### ", " #   ", " #   ", " #   ", "  ## "),
    "u": ("     ", "     ", "#   #", "#   #", "#   #", "#  ##", " ## #"),
    "v": ("     ", "     ", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "w": ("     ", "     ", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "x": ("     ", "     ", "#   #", " # # ", "  #  ", " # # ", "#   #"),
    "y": ("     ", "     ", "#   #", "#   #", "#   #", " ####", "    #"),
    "z": ("     ", "     ", "#####", "   # ", "  #  ", " #   ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", "     ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ";": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    "%": ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    "@": (" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "),
    "/": ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    "&": (" ### ", "#   #", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    "_": ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
    "#": (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    "*": ("     ", " # # ", "  #  ", "#####", "  #  ", " # # ", "     "),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def _off(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self._off(x, y)
            self.px[o:o + 3] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            o = self._off(x0, yy)
            self.px[o:o + (x1 - x0) * 3] = c * (x1 - x0)

    def fill_circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, thick, c):
        for dy in range(-r - thick, r + thick + 1):
            for dx in range(-r - thick, r + thick + 1):
                d = math.sqrt(dx * dx + dy * dy)
                if abs(d - r) <= thick / 2.0:
                    self.set(cx + dx, cy + dy, c)

    def arc(self, cx, cy, r, a0, a1, thick, c):
        steps = max(8, int(abs(a1 - a0) / 3))
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            self.fill_circle(int(cx + r * math.cos(a)),
                             int(cy + r * math.sin(a)),
                             max(1, thick // 2), c)

    def line(self, x0, y0, x1, y1, c, w=2):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x = int(x0 + (x1 - x0) * i / n)
            y = int(y0 + (y1 - y0) * i / n)
            self.fill_circle(x, y, max(1, w // 2), c)

    def rounded_rect(self, x, y, w, h, r, c):
        self.fill_rect(x + r, y, w - 2 * r, h, c)
        self.fill_rect(x, y + r, w, h - 2 * r, c)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            self.fill_circle(cx, cy, r, c)

    def fill_triangle(self, p0, p1, p2, c):
        xs = [p[0] for p in (p0, p1, p2)]
        ys = [p[1] for p in (p0, p1, p2)]
        for yy in range(min(ys), max(ys) + 1):
            xs_at = []
            for a, b in ((p0, p1), (p1, p2), (p2, p0)):
                if a[1] == b[1]:
                    continue
                if min(a[1], b[1]) <= yy <= max(a[1], b[1]):
                    t = (yy - a[1]) / (b[1] - a[1])
                    xs_at.append(a[0] + t * (b[0] - a[0]))
            if len(xs_at) >= 2:
                self.fill_rect(int(min(xs_at)), yy,
                               int(max(xs_at)) - int(min(xs_at)) + 1, 1, c)


def text_w(s, scale):
    return len(s) * 6 * scale - scale if s else 0


def draw_text(cv, x, y, s, scale, color):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT["?"])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == "#":
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
        cx += 6 * scale
    return cx - scale


def wrap(s, scale, max_w):
    lines, cur = [], ""
    for word in s.split(" "):
        t = word if not cur else cur + " " + word
        if text_w(t, scale) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- colours
GREEN_DARK = bytes((7, 94, 84))      # WhatsApp header
GREEN_MSG = bytes((220, 248, 198))   # outgoing bubble
WHITE = bytes((255, 255, 255))
CHAT_BG = bytes((239, 234, 226))
INK = bytes((17, 27, 33))
GRAY = bytes((101, 116, 120))
GRAY_LT = bytes((134, 150, 160))
BLUE_TICK = bytes((83, 189, 235))
CHIP_DATE = bytes((207, 227, 242))
CHIP_SYS = bytes((252, 243, 198))
INPUT_BG = bytes((240, 242, 245))
AVATAR = bytes((207, 212, 215))
AVATAR_FG = bytes((255, 255, 255))
DOODLE = bytes((226, 219, 205))
DOODLE2 = bytes((242, 238, 228))
RED = bytes((255, 59, 48))

BUBBLE_PAD_X = 18
BUBBLE_PAD_Y = 14
LINE_H = 34          # text scale 4: 28px glyph + 6 leading
MSG_SCALE = 4
TIME_SCALE = 2
MAX_BUBBLE = 640


def draw_check(cv, x, y, color, s=2):
    """One small check mark, ~10px wide."""
    cv.line(x, y + 5, x + 4, y + 9, color, 2)
    cv.line(x + 4, y + 9, x + 11, y, color, 2)


def draw_bubble(cv, x, y, text, time_str, outgoing):
    """Draw one chat bubble; returns its height."""
    lines = wrap(text, MSG_SCALE, MAX_BUBBLE - 2 * BUBBLE_PAD_X)
    cw = max(text_w(l, MSG_SCALE) for l in lines)
    tw = text_w(time_str, TIME_SCALE)
    last_w = text_w(lines[-1], MSG_SCALE)
    inline = last_w + 12 + tw <= MAX_BUBBLE - 2 * BUBBLE_PAD_X
    bw = max(cw, last_w + 12 + tw) + 2 * BUBBLE_PAD_X if inline \
        else cw + 2 * BUBBLE_PAD_X
    text_h = len(lines) * LINE_H - 6
    bh = text_h + (0 if inline else 22) + 2 * BUBBLE_PAD_Y
    bg = GREEN_MSG if outgoing else WHITE
    cv.rounded_rect(x, y, bw, bh, 16, bg)
    # tail
    if outgoing:
        cv.fill_triangle((x + bw - 16, y + 8), (x + bw + 2, y - 2),
                         (x + bw - 2, y + 22), bg)
    else:
        cv.fill_triangle((x + 16, y + 8), (x - 2, y - 2),
                         (x + 2, y + 22), bg)
    ty = y + BUBBLE_PAD_Y
    for ln in lines:
        draw_text(cv, x + BUBBLE_PAD_X, ty, ln, MSG_SCALE, INK)
        ty += LINE_H
    if inline:
        tx = x + BUBBLE_PAD_X + last_w + 12
        tyy = y + BUBBLE_PAD_Y + (len(lines) - 1) * LINE_H
    else:
        tx = x + bw - BUBBLE_PAD_X - tw
        tyy = y + BUBBLE_PAD_Y + text_h + 6
    draw_text(cv, tx, tyy, time_str, TIME_SCALE, GRAY)
    if outgoing:
        draw_check(cv, tx + tw + 6, tyy + 2, BLUE_TICK)
        draw_check(cv, tx + tw + 12, tyy + 2, BLUE_TICK)
    return bh


def draw_chip(cv, text, y, bg, fg):
    tw = text_w(text, TIME_SCALE)
    w = tw + 36
    x = (W - w) // 2
    cv.rounded_rect(x, y, w, 34, 17, bg)
    draw_text(cv, x + 18, y + 10, text, TIME_SCALE, fg)
    return 34


def draw_status_bar(cv):
    draw_text(cv, 28, 13, "2:47", TIME_SCALE, WHITE)
    # 5G + signal bars + wifi + battery, right side
    draw_text(cv, 548, 13, "5G", TIME_SCALE, WHITE)
    bx = 588
    for i, h in enumerate((7, 11, 15, 19)):
        cv.fill_rect(bx + i * 7, 31 - h, 5, h, WHITE)
    cv.arc(648, 34, 13, 200, 340, 3, WHITE)
    cv.arc(648, 34, 8, 200, 340, 3, WHITE)
    cv.fill_circle(648, 30, 2, WHITE)
    cv.rounded_rect(668, 11, 40, 20, 5, WHITE)
    cv.fill_rect(670, 13, 36, 16, GREEN_DARK)
    cv.fill_rect(670, 13, 4, 16, RED)          # 12% battery, nearly dead
    cv.fill_rect(708, 17, 4, 8, WHITE)


def draw_header(cv):
    # back arrow
    cv.line(34, 78, 48, 64, WHITE, 4)
    cv.line(34, 78, 48, 92, WHITE, 4)
    # avatar: grey circle, simple person silhouette
    cv.fill_circle(88, 78, 26, AVATAR)
    cv.fill_circle(88, 70, 9, AVATAR_FG)
    cv.fill_circle(88, 96, 13, AVATAR_FG)
    cv.fill_rect(70, 96, 36, 10, AVATAR)
    draw_text(cv, 126, 58, "Unknown number", 3, WHITE)
    draw_text(cv, 126, 88, "online", TIME_SCALE, bytes((169, 220, 192)))
    # video camera icon
    cv.fill_rect(616, 70, 26, 18, WHITE)
    cv.fill_triangle((644, 70), (644, 88), (658, 79), WHITE)
    cv.fill_rect(618, 72, 22, 14, GREEN_DARK)
    # phone handset icon (arc + earpieces)
    cv.arc(700, 72, 13, 150, 390, 5, WHITE)
    cv.fill_circle(688, 80, 4, WHITE)
    cv.fill_circle(712, 80, 4, WHITE)


def draw_input_bar(cv):
    cv.fill_rect(0, 940, W, H - 940, INPUT_BG)
    cv.rounded_rect(20, 952, 620, 56, 28, WHITE)
    # smiley
    cv.ring(52, 980, 13, 3, GRAY_LT)
    cv.fill_circle(47, 976, 2, GRAY_LT)
    cv.fill_circle(57, 976, 2, GRAY_LT)
    cv.arc(52, 978, 7, 20, 160, 2, GRAY_LT)
    draw_text(cv, 80, 968, "Message", 3, GRAY_LT)
    # camera icon
    cv.rounded_rect(586, 966, 30, 22, 4, GRAY_LT)
    cv.fill_rect(596, 960, 10, 8, GRAY_LT)
    cv.ring(601, 977, 7, 3, WHITE)
    # green mic button
    cv.fill_circle(700, 980, 27, bytes((0, 168, 132)))
    cv.fill_rect(696, 966, 9, 18, WHITE)
    cv.arc(700, 982, 9, 0, 180, 3, WHITE)
    cv.fill_rect(699, 990, 3, 8, WHITE)
    cv.fill_rect(693, 998, 15, 3, WHITE)


def draw_doodles(cv):
    # Deterministic faint wallpaper pattern, like WhatsApp's doodle bg.
    seed = 1234567

    def rnd():
        nonlocal seed
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        return seed

    for _ in range(90):
        x = 20 + rnd() % (W - 40)
        y = 130 + rnd() % 790
        kind = rnd() % 3
        if kind == 0:
            cv.fill_circle(x, y, 2 + rnd() % 3, DOODLE)
        elif kind == 1:
            cv.fill_rect(x, y, 8 + rnd() % 10, 2, DOODLE2)
        else:
            cv.arc(x, y, 4 + rnd() % 4, 0, 180, 2, DOODLE)


def main():
    cv = Canvas(W, H, CHAT_BG)
    draw_doodles(cv)

    # status bar + header
    cv.fill_rect(0, 0, W, 40, GREEN_DARK)
    cv.fill_rect(0, 40, W, 76, GREEN_DARK)
    draw_status_bar(cv)
    draw_header(cv)

    # date chip
    y = 132
    draw_chip(cv, "Today", y, CHIP_DATE, INK)
    y += 34 + 18

    msgs = [
        ("Hey babe, u up?", "2:41 AM", False),
        ("Wrong number.", "2:42 AM", True),
        ("Oops sorry, who is this?", "2:43 AM", False),
        ("Your dad.", "2:44 AM", True),
        ("DAD???", "2:44 AM", False),
        ("Go to bed, it's 2:47 AM.", "2:47 AM", True),
        ("ok sorry dad", "2:47 AM", False),
    ]
    for text, t, out in msgs:
        # measure width first to right-align outgoing bubbles
        lines = wrap(text, MSG_SCALE, MAX_BUBBLE - 2 * BUBBLE_PAD_X)
        cw = max(text_w(l, MSG_SCALE) for l in lines)
        tw = text_w(t, TIME_SCALE)
        last_w = text_w(lines[-1], MSG_SCALE)
        inline = last_w + 12 + tw <= MAX_BUBBLE - 2 * BUBBLE_PAD_X
        bw = max(cw, last_w + 12 + tw) + 2 * BUBBLE_PAD_X if inline \
            else cw + 2 * BUBBLE_PAD_X
        x = W - 24 - bw if out else 24
        bh = draw_bubble(cv, x, y, text, t, out)
        y += bh + 16

    # system kicker: the block, a final laugh
    y += 4
    draw_chip(cv, "You blocked this contact", y, CHIP_SYS, bytes((90, 74, 31)))

    draw_input_bar(cv)

    # ---- write PNG (filter 0 rows, zlib) ----
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += cv.px[yy * W * 3:(yy + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes, %dx%d)" % (OUT, len(png), W, H))


if __name__ == "__main__":
    main()
