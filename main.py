#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Pure-stdlib program that draws one 1024x1024 PNG: a tabby caught sitting
on a keyboard, one paw raised in denial, the other still planted on the
ENTER key, while the monitor shows the gibberish it just sent the boss.
Rendered at 2x and box-downsampled for smooth edges; fully deterministic.
"""
import math
import os
import struct
import zlib

S = 2                 # supersample factor
W = H = 1024          # final size
CW, CH = W * S, H * S
buf = bytearray(CW * CH * 3)

# palette
INK = (38, 32, 48)
WALL_TOP = (24, 58, 74)
WALL_BOT = (52, 36, 72)
SPOT = (255, 214, 140)
BEZEL = (30, 34, 54)
SCREEN = (214, 244, 255)
SCREEN_BAR = (140, 205, 235)
TEXT = (34, 48, 84)
RED = (226, 54, 64)
DESK = (74, 48, 40)
KB = (44, 46, 72)
KB_EDGE = (28, 30, 50)
KEY = (226, 230, 240)
KEY_ALT = (178, 188, 214)
ORANGE = (244, 150, 52)
ORANGE_D = (206, 104, 30)
CREAM = (255, 238, 210)
PINK = (248, 150, 160)
PINK_D = (226, 96, 118)
GREEN = (64, 176, 96)
WHITE = (255, 255, 255)
BLUSH = (250, 178, 150)


def px(v):
    return int(round(v * S))


def span(y, x0, x1, color):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x, y, w, h, color):
    for yy in range(px(y), px(y + h)):
        span(yy, px(x), px(x + w) - 1, color)


def ellipse(cx, cy, rx, ry, color):
    for yy in range(px(cy - ry), px(cy + ry) + 1):
        t = ((yy / S - cy) / ry) ** 2
        if t > 1:
            continue
        dx = rx * math.sqrt(1 - t)
        span(yy, px(cx - dx), px(cx + dx), color)


def ellipse_o(cx, cy, rx, ry, fill, outline, ow=7):
    ellipse(cx, cy, rx, ry, outline)
    ellipse(cx, cy, rx - ow, ry - ow, fill)


def rrect(x, y, w, h, r, color):
    rect(x + r, y, w - 2 * r, h, color)
    rect(x, y + r, w, h - 2 * r, color)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        ellipse(cx, cy, r, r, color)


def rrect_o(x, y, w, h, r, fill, outline, ow=7):
    rrect(x, y, w, h, r, outline)
    rrect(x + ow, y + ow, w - 2 * ow, h - 2 * ow, max(2, r - ow), fill)


def polygon(points, color):
    ys = [p[1] for p in points]
    for yy in range(px(min(ys)), px(max(ys)) + 1):
        y = yy / S
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) / (y2 - y1) * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, px(xs[i]), px(xs[i + 1]), color)


def line(x1, y1, x2, y2, w, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / max(2.0, w / 3)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, color)


def polyline(points, w, color):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], w, color)


def arc(cx, cy, rx, ry, a0, a1, w, color):
    steps = 60
    pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
            cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / steps)))
           for i in range(steps + 1)]
    polyline(pts, w, color)


FONT = {
    'A': "01110 10001 10001 11111 10001 10001 10001",
    'B': "11110 10001 10001 11110 10001 10001 11110",
    'C': "01110 10001 10000 10000 10000 10001 01110",
    'D': "11100 10010 10001 10001 10001 10010 11100",
    'E': "11111 10000 10000 11110 10000 10000 11111",
    'F': "11111 10000 10000 11110 10000 10000 10000",
    'G': "01110 10001 10000 10111 10001 10001 01111",
    'H': "10001 10001 10001 11111 10001 10001 10001",
    'I': "01110 00100 00100 00100 00100 00100 01110",
    'J': "00111 00010 00010 00010 00010 10010 01100",
    'K': "10001 10010 10100 11000 10100 10010 10001",
    'L': "10000 10000 10000 10000 10000 10000 11111",
    'M': "10001 11011 10101 10101 10001 10001 10001",
    'N': "10001 11001 10101 10011 10001 10001 10001",
    'O': "01110 10001 10001 10001 10001 10001 01110",
    'P': "11110 10001 10001 11110 10000 10000 10000",
    'Q': "01110 10001 10001 10001 10101 10010 01101",
    'R': "11110 10001 10001 11110 10100 10010 10001",
    'S': "01111 10000 10000 01110 00001 00001 11110",
    'T': "11111 00100 00100 00100 00100 00100 00100",
    'U': "10001 10001 10001 10001 10001 10001 01110",
    'V': "10001 10001 10001 10001 10001 01010 00100",
    'W': "10001 10001 10001 10101 10101 11011 10001",
    'X': "10001 01010 00100 00100 00100 01010 10001",
    'Y': "10001 01010 00100 00100 00100 00100 00100",
    'Z': "11111 00001 00010 00100 01000 10000 11111",
    '!': "00100 00100 00100 00100 00100 00000 00100",
    ';': "00000 00100 00100 00000 00100 00100 01000",
    ',': "00000 00000 00000 00000 00100 00100 01000",
    ':': "00000 00100 00000 00000 00100 00000 00000",
    '.': "00000 00000 00000 00000 00000 00000 00100",
    "'": "00100 00100 01000 00000 00000 00000 00000",
    '-': "00000 00000 00000 01110 00000 00000 00000",
    ' ': "00000 00000 00000 00000 00000 00000 00000",
}


def text(x, y, s, scale, color):
    """Draw 5x7 bitmap text; returns width in final-image pixels."""
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' ']).split()
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == '1':
                    rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x - scale


def text_c(cx, y, s, scale, color):
    w = len(s) * 6 * scale - scale
    text(cx - w / 2, y, s, scale, color)


def draw():
    # ---- room: gradient wall + warm spotlight behind the culprit
    for yy in range(CH):
        t = yy / CH
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        span(yy, 0, CW - 1, c)
    ellipse(512, 500, 500, 470, (66, 84, 96))
    ellipse(512, 500, 440, 415, (92, 102, 104))
    rect(0, 958, 1024, 66, DESK)

    # ---- monitor with the evidence on screen
    rrect_o(96, 44, 856, 478, 34, BEZEL, INK, 8)
    rrect(128, 76, 792, 414, 18, SCREEN)
    rrect(128, 76, 792, 46, 18, SCREEN_BAR)
    rect(128, 104, 792, 18, SCREEN_BAR)
    for i, c in enumerate((RED, (250, 190, 60), GREEN)):
        ellipse(164 + i * 42, 99, 13, 13, c)
    text(700, 86, "MAIL", 4, TEXT)
    text(404, 138, "DEAR BOSS,", 6, TEXT)
    text(164, 204, "ASDFGHJKL;;;", 8, TEXT)
    # third gibberish row runs behind the head and out both sides
    text(150, 292, "ZZZZ", 7, TEXT)
    text(726, 292, "ZZZZ", 7, TEXT)
    # paw print where the butt landed
    ellipse(824, 196, 32, 25, (120, 170, 205))
    for dx, dy in ((-36, -24), (-12, -36), (12, -36), (36, -24)):
        ellipse(824 + dx, 196 + dy, 11, 15, (120, 170, 205))
    # the twist: it already sent
    rrect_o(742, 392, 178, 70, 16, RED, INK, 6)
    text_c(831, 408, "SENT!", 5, WHITE)
    rect(452, 522, 120, 46, BEZEL)          # monitor neck (behind cat)

    # ---- keyboard slab the cat is sitting on
    polygon([(96, 788), (928, 788), (992, 986), (32, 986)], KB_EDGE)
    polygon([(108, 796), (916, 796), (976, 974), (48, 974)], KB)
    rows = [(810, 42, 74), (860, 46, 78), (912, 48, 82)]
    letters = ["QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,."]
    for r, (ry, kh, kw) in enumerate(rows):
        x = 512 - (len(letters[r]) * kw) / 2
        for i, ch in enumerate(letters[r]):
            col = KEY_ALT if (i + r) % 4 == 0 else KEY
            rrect_o(x + i * kw + 3, ry, kw - 6, kh, 9, col, KB_EDGE, 4)
            if ch not in ";,.":
                text_c(x + i * kw + kw / 2, ry + kh / 2 - 10, ch, 3, TEXT)
    # ---- tail curling round the right side, striped
    arc(742, 852, 196, 104, -58, 128, 64, INK)
    arc(742, 852, 196, 104, -58, 128, 50, ORANGE)
    for a in (-30, 6, 42, 78, 112):
        x = 742 + 196 * math.cos(math.radians(a))
        y = 852 + 104 * math.sin(math.radians(a))
        ellipse(x, y, 17, 26, ORANGE_D)
    ellipse_o(856, 772, 36, 34, CREAM, INK, 6)          # tail tip

    # ---- body: a round tabby loaf parked on the keys
    ellipse_o(512, 756, 232, 188, ORANGE, INK, 8)
    ellipse(512, 806, 140, 120, CREAM)                  # belly
    for dx in (-182, 182):                              # flank stripes
        for dy in (-70, -6, 58):
            arc(512 + dx, 762 + dy, 44, 30, 200, 340, 13, ORANGE_D)

    # ---- raised paw: the universal "wasn't me"
    line(330, 712, 222, 600, 92, INK)
    line(330, 712, 222, 600, 74, ORANGE)
    ellipse_o(206, 556, 76, 88, ORANGE, INK, 8)
    ellipse(206, 584, 40, 34, PINK)                     # main pad
    for dx, dy in ((-46, -52), (-16, -66), (16, -66), (46, -52)):
        ellipse(206 + dx, 556 + dy, 15, 20, PINK)       # toe beans

    # ---- other arm stretched down, paw still on ENTER
    line(668, 716, 792, 862, 92, INK)
    line(668, 716, 792, 862, 74, ORANGE)
    for t in (0.35, 0.62):
        ellipse(668 + 124 * t, 716 + 146 * t, 30, 16, ORANGE_D)
    rrect_o(742, 890, 198, 66, 12, RED, INK, 6)         # ENTER, pressed flat
    ellipse_o(806, 882, 68, 42, ORANGE, INK, 7)         # paw planted on it
    for dx in (-36, -12, 12, 36):
        line(806 + dx, 854, 806 + dx, 876, 7, ORANGE_D)
    text_c(886, 924, "ENTER", 3, WHITE)                 # label peeking out
    for a in (-140, -95, -50):                          # press shock-lines
        arc(806, 884, 96, 62, a, a + 22, 7, SPOT)

    # foreground spacebar, in front of the loaf, so the keyboard reads
    rrect_o(352, 946, 320, 38, 10, KEY, KB_EDGE, 5)

    # ---- hind feet splayed on the front keys
    for cx in (322, 646):
        ellipse_o(cx, 932, 86, 44, ORANGE, INK, 7)
        for dx in (-34, 0, 34):
            line(cx + dx, 906, cx + dx, 934, 7, ORANGE_D)

    # ---- ears
    for sgn in (-1, 1):
        bx = 512 + sgn * 168
        polygon([(bx - sgn * 96, 392), (bx + sgn * 30, 222),
                 (bx + sgn * 118, 356)], INK)
        polygon([(bx - sgn * 78, 384), (bx + sgn * 28, 244),
                 (bx + sgn * 98, 350)], ORANGE)
        polygon([(bx - sgn * 44, 368), (bx + sgn * 26, 282),
                 (bx + sgn * 66, 344)], PINK)

    # ---- head: huge, close-up, deeply innocent
    ellipse_o(512, 478, 248, 212, ORANGE, INK, 8)
    for dx in (-72, 0, 72):                             # forehead stripes
        line(512 + dx, 286, 512 + dx * 0.8, 338, 16, ORANGE_D)
    for sgn in (-1, 1):                                 # cheek stripes
        for dy in (0, 42):
            line(512 + sgn * 238, 512 + dy, 512 + sgn * 188, 524 + dy,
                 13, ORANGE_D)
    ellipse(512, 596, 138, 88, CREAM)                   # muzzle
    ellipse(352, 566, 44, 28, BLUSH)
    ellipse(672, 566, 44, 28, BLUSH)

    # wide eyes, pupils slid up-left, away from the guilty paw
    for cx in (414, 610):
        ellipse_o(cx, 470, 66, 78, WHITE, INK, 7)
        ellipse(cx - 22, 444, 34, 42, GREEN)
        ellipse(cx - 26, 440, 17, 26, INK)
        ellipse(cx - 34, 426, 9, 12, WHITE)
        arc(cx, 452, 70, 66, 195, 345, 10, INK)         # upper lid line
    # eyebrows hoisted to maximum innocence
    arc(414, 392, 62, 34, 200, 340, 13, ORANGE_D)
    arc(610, 392, 62, 34, 200, 340, 13, ORANGE_D)

    # tiny nose, tiny "o" mouth: shocked. Shocked!
    polygon([(488, 560), (536, 560), (512, 588)], PINK_D)
    ellipse_o(512, 626, 21, 26, (120, 52, 60), INK, 6)
    ellipse(512, 638, 11, 12, PINK_D)

    # whiskers, bristling
    for sgn in (-1, 1):
        for dy, tilt in ((-26, -34), (0, -6), (26, 24)):
            line(512 + sgn * 96, 584 + dy, 512 + sgn * 268, 584 + dy + tilt,
                 6, WHITE)

    # ---- speech bubble: the denial itself
    polygon([(262, 120), (344, 198), (196, 142)], INK)
    polygon([(262, 114), (330, 190), (204, 134)], WHITE)
    ellipse_o(212, 88, 172, 72, WHITE, INK, 8)
    text_c(212, 64, "NOT ME!", 7, INK)

    # ---- keycaps popping off from under the loaf
    for cx, cy, ch, col in ((118, 726, "A", KEY), (900, 652, "S", KEY),
                            (96, 616, "D", KEY_ALT)):
        rrect_o(cx - 34, cy - 34, 68, 68, 12, col, INK, 6)
        text_c(cx, cy - 17, ch, 5, TEXT)
    arc(120, 726, 58, 58, 120, 210, 7, SPOT)
    arc(900, 652, 58, 58, -30, 60, 7, SPOT)


def encode_png():
    """Box-downsample 2x -> 1024 and encode a deterministic RGB PNG."""
    raw = bytearray()
    for y in range(H):
        raw.append(0)                                   # filter: none
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for c in range(3):
                raw.append((buf[i0 + c] + buf[i0 + 3 + c] +
                            buf[i1 + c] + buf[i1 + 3 + c] + 2) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    draw()
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(encode_png())


if __name__ == "__main__":
    main()
