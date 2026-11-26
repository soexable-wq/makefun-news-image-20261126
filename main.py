#!/usr/bin/env python3
"""Sum up 26 November's world news in one image — make.fun entry.

Draws a 1024x1024 front-page infographic of Thursday 26 November 2026
and writes it to /output/entry.png.

Pure Python standard library only: no network, no fonts, no image
libraries. Text is rendered with a hand-coded 5x7 bitmap font and the
PNG is encoded by hand (zlib + struct), so both runs write byte-identical
output. Deterministic: no timestamps, no randomness.
"""

import os
import struct
import zlib

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ";": ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    '"': ["01010", "01010", "00000", "00000", "00000", "00000", "00000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
}

CHAR_W = 6
CHAR_H = 7


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def draw_text(canvas, width, x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch.upper(), FONT["?"])
        for row in range(CHAR_H):
            for col in range(5):
                if glyph[row][col] == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            px, py = cx + col * scale + dx, y + row * scale + dy
                            if 0 <= px < width and 0 <= py < len(canvas):
                                canvas[py][px] = color
        cx += CHAR_W * scale
    return cx - x


def draw_rect(canvas, width, x, y, w, h, color):
    for py in range(y, y + h):
        if 0 <= py < len(canvas):
            for px in range(x, x + w):
                if 0 <= px < width:
                    canvas[py][px] = color


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, width, height, canvas):
    raw = bytearray()
    for row in canvas:
        raw.append(0)
        for (r, g, b) in row:
            raw.extend((r, g, b))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (26, 26, 26)
GRAY = (68, 68, 68)
NAVY = (20, 33, 61)
GOLD = (252, 163, 17)
WHITE = (255, 255, 255)

STORIES = [
    ("GLOBAL ECONOMY",
     "US UNVEILS NEW TARIFFS ON 14 TRADING PARTNERS",
     "Washington targets mostly Asian economies; India faces up to 25%.",
     (192, 57, 43)),
    ("ASIA SECURITY",
     "NORTH KOREA VOWS TO EXPAND NUCLEAR ARSENAL",
     "Kim Jong Un calls deploying tactical nuclear arms an urgent task.",
     (46, 134, 171)),
    ("UKRAINE WAR",
     "RUSSIA STRIKES KYIV WITH BALLISTIC MISSILES",
     "Seven wounded in the capital; grain ships hit near Odesa.",
     (108, 52, 131)),
    ("MIDDLE EAST",
     "ISRAELI STRIKES KILL NINE IN GAZA",
     "Overnight raids hit central Gaza; a senior Hamas figure killed.",
     (125, 102, 8)),
    ("DISASTER",
     "BUILDING COLLAPSE IN KARACHI KILLS FOUR",
     "Six-storey block falls; 17 people feared missing in the rubble.",
     (17, 122, 101)),
]


def build():
    canvas = [[PAPER for _ in range(W)] for _ in range(H)]
    draw_rect(canvas, W, 0, 0, W, 150, NAVY)
    date = "THURSDAY 26 NOVEMBER 2026"
    draw_text(canvas, W, (W - text_width(date, 4)) // 2, 26, date, 4, WHITE)
    draw_rect(canvas, W, 112, 92, W - 224, 4, GOLD)
    sub = "WORLD NEWS IN ONE IMAGE"
    draw_text(canvas, W, (W - text_width(sub, 2)) // 2, 112, sub, 2, GOLD)
    y = 168
    for i, (kicker, headline, deck, accent) in enumerate(STORIES):
        draw_rect(canvas, W, 32, y + 6, 56, 56, accent)
        draw_text(canvas, W, 32 + (56 - text_width(str(i + 1), 3)) // 2,
                  y + 6 + (56 - 7 * 3) // 2, str(i + 1), 3, WHITE)
        draw_text(canvas, W, 112, y + 8, kicker, 2, accent)
        head_lines = wrap(headline, 48)
        hy = y + 34
        for line in head_lines[:2]:
            draw_text(canvas, W, 112, hy, line, 3, INK)
            hy += 7 * 3 + 6
        deck_lines = wrap(deck, 72)
        dy = hy + 2
        for line in deck_lines[:2]:
            draw_text(canvas, W, 112, dy, line, 2, GRAY)
            dy += 7 * 2 + 4
        if i < len(STORIES) - 1:
            draw_rect(canvas, W, 32, y + 158, W - 64, 2, (200, 192, 175))
        y += 164
    foot = "SUMMED UP FROM REPORTS OF 26 NOVEMBER 2026"
    draw_text(canvas, W, (W - text_width(foot, 2)) // 2, 992, foot, 2, GRAY)
    return canvas


def main():
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), W, H, build())


if __name__ == "__main__":
    main()
