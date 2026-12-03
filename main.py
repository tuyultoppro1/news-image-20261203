#!/usr/bin/env python3
"""The World Today -- 3 December 2026.

Draws one newspaper-style image summing up the world news of
Thursday 3 December 2026 and writes it to entry.png.

Pure Python 3.13 standard library only (os, struct, zlib, math).
No network, no clock, no randomness anywhere in the output path,
so every run writes byte-identical output.

The picture is drawn from scratch: a pixel canvas, a hand-made
5x7 bitmap font, and geometric scene panels (skyline, sea, ballot
box, train, satellite, parliament) built out of rectangles,
circles, lines and polygons.
"""

import math
import os
import struct
import sys
import zlib

# ---------------------------------------------------------------------------
# Hand-made bitmap font.
#
# Each glyph is seven rows of five cells; "#" is ink and "." is empty.
# Capitals fill the full height.  Lowercase letters sit on the baseline;
# g, j, p, q and y dip below it.  The table was drawn for this page,
# one glyph at a time, so the page needs no font file at all.
# ---------------------------------------------------------------------------

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
}

FONT.update({
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#..##", ".##.#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
})

FONT.update({
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
})

FONT.update({
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "\u2014": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "\u2022": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
})


# ---------------------------------------------------------------------------
# A tiny pixel canvas (24-bit RGB) and the shapes the page is built from.
# ---------------------------------------------------------------------------

PAPER = (247, 243, 232)   # warm newsprint
INK = (26, 26, 26)       # near-black ink
SOFT = (74, 74, 70)      # standfirst grey
RED = (163, 22, 33)      # kicker red
RULE = (26, 26, 26)


class Canvas:
    def __init__(self, width, height, paper=PAPER):
        self.width = width
        self.height = height
        self.pixels = bytearray(bytes(paper) * (width * height))
        self.clip = None

    def set_clip(self, x, y, w, h):
        self.clip = (x, y, x + w, y + h)

    def clear_clip(self):
        self.clip = None

    def set(self, x, y, color):
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            if not (cx0 <= x < cx1 and cy0 <= y < cy1):
                return
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        if w <= 0 or h <= 0:
            return
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        if self.clip is not None:
            cx0, cy0, cx1, cy1 = self.clip
            x0 = max(x0, cx0)
            y0 = max(y0, cy0)
            x1 = min(x1, cx1)
            y1 = min(y1, cy1)
        if x0 >= x1 or y0 >= y1:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            self.pixels[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def circle_outline(self, cx, cy, r, color):
        steps = max(24, r * 4)
        for i in range(steps):
            a = 2.0 * math.pi * i / steps
            self.fill_rect(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), 2, 2, color)

    def ellipse_outline(self, cx, cy, rx, ry, color):
        steps = 160
        for i in range(steps):
            a = 2.0 * math.pi * i / steps
            self.fill_rect(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)), 2, 2, color)

    def fill_polygon(self, points, color):
        ys = [p[1] for p in points]
        top, bottom = min(ys), max(ys)
        n = len(points)
        for y in range(top, bottom + 1):
            xs = []
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa, xb = int(xs[i]), int(xs[i + 1])
                if xb > xa:
                    self.fill_rect(xa, y, xb - xa, 1, color)


# ---------------------------------------------------------------------------
# Text: measuring, wrapping and drawing with the bitmap font.
# A glyph is 5 cells wide plus 1 cell of space; `scale` is the pixel
# size of one cell.
# ---------------------------------------------------------------------------

def text_width(text, scale):
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def draw_text(cv, x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row, cells in enumerate(glyph):
            for col, cell in enumerate(cells):
                if cell == "#":
                    cv.fill_rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x


def draw_text_centered(cv, cx, y, text, scale, color):
    draw_text(cv, cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(cv, x, y, text, scale, max_width, color, line_height):
    lines = wrap_text(text, scale, max_width)
    for i, line in enumerate(lines):
        draw_text(cv, x, y + i * line_height, line, scale, color)
    return len(lines)


# ---------------------------------------------------------------------------
# PNG writer: filter-0 scanlines, one IDAT, CRCs from the standard library.
# Nothing in a PNG carries a timestamp, so the bytes are deterministic.
# ---------------------------------------------------------------------------

def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def png_bytes(cv):
    raw = bytearray()
    stride = cv.width * 3
    for y in range(cv.height):
        raw.append(0)
        raw += cv.pixels[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.width, cv.height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )


# ---------------------------------------------------------------------------
# Scene panels.  Each draws one story's picture inside the box
# (x, y, w, h) with flat shapes only: no photographs, no borrowed art.
# ---------------------------------------------------------------------------

def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def panel_skyline(cv, x, y, w, h):
    """Kyiv at dusk: a dark skyline, a low sun, smoke over the city."""
    top = (30, 42, 58)
    horizon = (226, 138, 74)
    for row in range(h):
        cv.fill_rect(x, y + row, w, 1, _lerp(top, horizon, row / max(1, h - 1)))
    # low sun
    cv.fill_circle(x + int(w * 0.72), y + int(h * 0.60), 24, (244, 196, 110))
    cv.fill_circle(x + int(w * 0.72), y + int(h * 0.60), 15, (250, 214, 140))
    # far skyline
    far = [(0.00, 0.10, 0.30), (0.12, 0.08, 0.42), (0.22, 0.12, 0.36),
           (0.36, 0.07, 0.46), (0.45, 0.11, 0.34), (0.58, 0.09, 0.44),
           (0.69, 0.12, 0.38), (0.83, 0.08, 0.48), (0.93, 0.07, 0.40)]
    for fx, fw, fh in far:
        cv.fill_rect(x + int(w * fx), y + int(h * (1 - fh)), int(w * fw), int(h * fh), (52, 58, 72))
    # searchlight beams from two rooftops
    cv.fill_polygon([(x + int(w * 0.20), y + int(h * 0.58)),
                     (x + int(w * 0.16), y + int(h * 0.10)),
                     (x + int(w * 0.19), y + int(h * 0.10))], (250, 230, 170))
    cv.fill_polygon([(x + int(w * 0.78), y + int(h * 0.52)),
                     (x + int(w * 0.84), y + int(h * 0.08)),
                     (x + int(w * 0.87), y + int(h * 0.08))], (250, 230, 170))
    # near skyline, with lit windows
    near = [(0.02, 0.09, 0.52), (0.13, 0.07, 0.62), (0.22, 0.10, 0.48),
            (0.34, 0.08, 0.66), (0.44, 0.09, 0.55), (0.55, 0.07, 0.70),
            (0.64, 0.10, 0.50), (0.76, 0.08, 0.60), (0.86, 0.09, 0.54),
            (0.95, 0.05, 0.44)]
    for bi, (fx, fw, fh) in enumerate(near):
        bx = x + int(w * fx)
        bw = int(w * fw)
        bh = int(h * fh)
        cv.fill_rect(bx, y + h - bh, bw, bh, (24, 26, 34))
        for wy in range(y + h - bh + 8, y + h - 6, 12):
            for wx in range(bx + 6, bx + bw - 4, 10):
                if (wx // 10 + wy // 12 + bi) % 3 == 0:
                    cv.fill_rect(wx, wy, 4, 5, (240, 190, 90))
    # two smoke plumes rising over the rooftops
    for px, base in ((0.30, 0.48), (0.60, 0.42)):
        for i in range(6):
            cx = x + int(w * px) + i * 3
            cy = y + int(h * base) - i * 16
            r = 9 + i * 3
            shade = (110 + i * 8, 110 + i * 8, 116 + i * 8)
            cv.fill_circle(cx, cy, r, shade)
    # street at the bottom
    cv.fill_rect(x, y + h - 16, w, 16, (18, 18, 22))


def panel_sea(cv, x, y, w, h):
    """A small boat on a grey sea, off the Mauritanian coast."""
    cv.fill_rect(x, y, w, int(h * 0.38), (186, 205, 218))
    cv.fill_circle(x + int(w * 0.82), y + int(h * 0.20), 12, (244, 226, 170))
    cv.fill_rect(x, y + int(h * 0.38), w, h - int(h * 0.38), (36, 86, 116))
    cv.fill_rect(x, y + int(h * 0.38), w, 2, (220, 230, 235))
    # waves: short white strokes, staggered
    for row, off in ((0.50, 0), (0.62, 40), (0.74, 18), (0.86, 55), (0.95, 8)):
        wy = y + int(h * row)
        for wx in range(x + off, x + w - 20, 64):
            cv.fill_rect(wx, wy, 34, 3, (200, 220, 232))
    # gulls
    for gx, gy in ((0.18, 0.16), (0.30, 0.10), (0.62, 0.12)):
        px, py = x + int(w * gx), y + int(h * gy)
        cv.line(px - 8, py, px, py - 5, INK)
        cv.line(px, py - 5, px + 8, py, INK)
    # the boat: dark hull, mast, white sail, red flag
    bx, by = x + int(w * 0.38), y + int(h * 0.62)
    cv.fill_polygon([(bx, by), (bx + 150, by), (bx + 132, by + 26), (bx + 18, by + 26)], (74, 52, 36))
    cv.fill_rect(bx + 18, by + 26, 132, 4, (52, 36, 24))
    cv.line(bx + 78, by, bx + 78, by - 62, (40, 30, 20))
    cv.fill_polygon([(bx + 82, by - 60), (bx + 82, by - 4), (bx + 128, by - 4)], (240, 238, 228))
    cv.fill_polygon([(bx + 74, by - 60), (bx + 74, by - 4), (bx + 40, by - 4)], (226, 220, 205))
    cv.fill_polygon([(bx + 78, by - 62), (bx + 100, by - 56), (bx + 78, by - 50)], (163, 22, 33))


def panel_ballot(cv, x, y, w, h):
    """A parliament hemicycle of seats above a ballot box."""
    cv.fill_rect(x, y, w, h, (238, 230, 210))
    cx, cy = x + w // 2, y + h + 14
    seat_colors = [(163, 22, 33), (31, 78, 121), (120, 120, 120)]
    for ring, radius in enumerate((52, 74, 96)):
        for k in range(13):
            a = math.pi * (0.12 + 0.76 * k / 12.0)
            sx = int(cx + radius * 1.9 * math.cos(a))
            sy = int(cy - radius * math.sin(a))
            cv.fill_circle(sx, sy, 4, seat_colors[(k + ring) % 3])
    # ballot box and a paper slip going in
    bx, by = x + w // 2 - 46, y + h - 46
    cv.fill_rect(bx, by, 92, 42, (31, 78, 121))
    cv.fill_rect(bx, by, 92, 6, (22, 58, 94))
    cv.fill_rect(bx + 28, by - 2, 36, 4, (18, 18, 18))
    cv.fill_polygon([(bx + 30, by - 34), (bx + 62, by - 34), (bx + 58, by - 2), (bx + 34, by - 2)], (250, 250, 246))
    cv.line(bx + 38, by - 26, bx + 44, by - 18, (22, 120, 60))
    cv.line(bx + 44, by - 18, bx + 56, by - 30, (22, 120, 60))


def panel_train(cv, x, y, w, h):
    """An armoured train crossing the hills into Beijing."""
    cv.fill_rect(x, y, w, h, (210, 222, 232))
    cv.fill_polygon([(x, y + h), (x + int(w * 0.30), y + int(h * 0.25)),
                     (x + int(w * 0.55), y + h)], (150, 162, 172))
    cv.fill_polygon([(x + int(w * 0.45), y + h), (x + int(w * 0.75), y + int(h * 0.35)),
                     (x + w, y + h)], (168, 178, 186))
    cv.fill_rect(x, y + h - 12, w, 12, (120, 140, 110))
    # rails
    cv.fill_rect(x, y + h - 20, w, 3, (60, 60, 60))
    cv.fill_rect(x, y + h - 12, w, 2, (60, 60, 60))
    # the train: dark red carriages, lit windows, wheels
    tx, ty = x + 14, y + h - 52
    cv.fill_rect(tx, ty, 196, 30, (140, 30, 30))
    cv.fill_rect(tx, ty, 196, 5, (110, 22, 22))
    cv.fill_polygon([(tx + 196, ty), (tx + 214, ty + 8), (tx + 214, ty + 30), (tx + 196, ty + 30)], (120, 26, 26))
    for i in range(6):
        cv.fill_rect(tx + 10 + i * 30, ty + 9, 18, 12, (240, 220, 150))
    for i in range(5):
        cv.fill_circle(tx + 22 + i * 40, ty + 33, 6, (30, 30, 30))
    # two small flags at the front carriage
    cv.line(tx + 150, ty, tx + 150, ty - 22, (40, 40, 40))
    cv.fill_rect(tx + 150, ty - 22, 20, 12, (222, 41, 16))
    cv.fill_rect(tx + 154, ty - 19, 3, 3, (255, 222, 0))
    cv.line(tx + 178, ty, tx + 178, ty - 22, (40, 40, 40))
    cv.fill_rect(tx + 178, ty - 22, 20, 12, (240, 240, 240))
    cv.fill_rect(tx + 178, ty - 18, 20, 4, (0, 60, 140))


def panel_space(cv, x, y, w, h):
    """A satellite on its orbit above the Earth at night."""
    cv.fill_rect(x, y, w, h, (10, 16, 32))
    for i in range(26):
        sx = x + (i * 37 + 11) % (w - 6) + 3
        sy = y + (i * 53 + 7) % (h - 6) + 3
        cv.fill_rect(sx, sy, 2 if i % 4 else 3, 2 if i % 4 else 3, (220, 220, 230))
    # the Earth, rising at the lower left (clipped to the panel)
    ex, ey = x + 28, y + h + 22
    cv.fill_circle(ex, ey, 56, (40, 90, 160))
    cv.fill_circle(ex - 18, ey - 28, 11, (60, 140, 80))
    cv.fill_circle(ex + 18, ey - 22, 8, (60, 140, 80))
    cv.fill_circle(ex + 2, ey - 38, 13, (200, 220, 235))
    # orbit ellipse and the satellite on it
    cv.ellipse_outline(x + w // 2, y + h // 2 + 6, 128, 34, (200, 200, 210))
    sx, sy = x + w - 78, y + 22
    cv.fill_rect(sx - 26, sy - 3, 22, 6, (60, 90, 160))
    cv.fill_rect(sx + 12, sy - 3, 22, 6, (60, 90, 160))
    cv.fill_rect(sx - 8, sy - 7, 18, 14, (180, 180, 190))
    cv.fill_rect(sx - 8, sy - 7, 18, 3, (120, 120, 130))
    cv.line(sx + 1, sy - 7, sx + 1, sy - 16, (200, 200, 210))
    cv.fill_circle(sx + 1, sy - 17, 2, (250, 220, 120))


def panel_parliament(cv, x, y, w, h):
    """A parliament house with a dome, columns and a tricolour flag."""
    cv.fill_rect(x, y, w, h, (205, 220, 235))
    cv.fill_circle(x + int(w * 0.80), y + 12, 9, (244, 226, 170))
    # the building: steps, colonnade, roof, and a half-dome on top
    bx = x + 28
    cv.fill_rect(bx, y + h - 12, w - 56, 4, (190, 180, 160))
    cv.fill_rect(bx + 6, y + h - 18, w - 68, 6, (200, 190, 170))
    cv.fill_rect(bx + 12, y + h - 34, w - 80, 16, (220, 210, 190))
    for i in range(6):
        cv.fill_rect(bx + 22 + i * 40, y + h - 52, 10, 20, (245, 242, 232))
    cv.fill_rect(bx + 12, y + h - 58, w - 80, 6, (210, 200, 180))
    cx, cy, r = x + w // 2, y + h - 58, 20
    dome = [(int(cx + r * math.cos(math.pi * k / 18.0)),
             int(cy - r * math.sin(math.pi * k / 18.0))) for k in range(19)]
    cv.fill_polygon(dome, (180, 170, 160))
    cv.line(cx, cy - r - 4, cx, cy - r + 1, (120, 110, 100))
    # flag pole with the Indian tricolour, to the right of the dome
    fx = x + w - 34
    cv.line(fx, y + 6, fx, y + 34, (60, 60, 60))
    cv.fill_rect(fx, y + 6, 18, 5, (255, 153, 51))
    cv.fill_rect(fx, y + 11, 18, 5, (245, 245, 240))
    cv.fill_rect(fx, y + 16, 18, 5, (19, 136, 8))


# ---------------------------------------------------------------------------
# The front page.  One masthead, one lead story, two second stories and
# three third stories, each with a kicker, a headline, a standfirst and
# a drawn panel, then a footer.  All copy is set from the facts first
# reported on 3 December 2026.
# ---------------------------------------------------------------------------

WIDTH = 1024
HEIGHT = 1024
MARGIN = 36
RIGHT = WIDTH - MARGIN
CONTENT = RIGHT - MARGIN


def _rule(cv, y, thick=2):
    cv.fill_rect(MARGIN, y, CONTENT, thick, RULE)


def _story(cv, x, y, w, kicker, headline, standfirst, panel, panel_h,
           head_scale, head_lines, stand_lines):
    """Draw one story block; return the y just below its panel."""
    draw_text(cv, x, y, kicker, 2, RED)
    hy = y + 22
    lines = wrap_text(headline, head_scale, w)
    for i, line in enumerate(lines[:head_lines]):
        draw_text(cv, x, hy + i * (7 * head_scale + 4), line, head_scale, INK)
    sy = hy + head_lines * (7 * head_scale + 4) + 6
    n = draw_wrapped(cv, x, sy, standfirst, 2, w, SOFT, 17)
    assert n <= stand_lines, "standfirst overflow: %r (%d lines)" % (standfirst, n)
    py = sy + stand_lines * 17 + 8
    cv.set_clip(x, py, w, panel_h)
    panel(cv, x, py, w, panel_h)
    cv.clear_clip()
    return py + panel_h


def build_image():
    cv = Canvas(WIDTH, HEIGHT)
    # thin frame around the whole page
    cv.fill_rect(12, 12, WIDTH - 24, 2, INK)
    cv.fill_rect(12, HEIGHT - 14, WIDTH - 24, 2, INK)
    cv.fill_rect(12, 12, 2, HEIGHT - 24, INK)
    cv.fill_rect(WIDTH - 14, 12, 2, HEIGHT - 24, INK)

    # masthead
    _rule(cv, 24, 2)
    _rule(cv, 28, 1)
    draw_text_centered(cv, WIDTH // 2, 40, "THE WORLD TODAY", 10, INK)
    draw_text(cv, MARGIN, 122, "WORLD EDITION", 2, INK)
    draw_text_centered(cv, WIDTH // 2, 118, "Thursday 3 December 2026", 3, INK)
    right_label = "ONE DAY, ONE PICTURE"
    draw_text(cv, RIGHT - text_width(right_label, 2), 122, right_label, 2, INK)
    _rule(cv, 146, 2)

    # ---- lead story: Russian strikes on Ukraine ----
    y = _story(
        cv, MARGIN, 156, CONTENT,
        "UKRAINE  \u2022  RUSSIA'S WAR",
        "RUSSIAN STRIKES KILL 25 ACROSS UKRAINE",
        "Nine dead in Kyiv and six at a Kharkiv bus terminal; shrapnel "
        "damages Germany's embassy as Washington warns the war risks spreading.",
        panel_skyline, 240, 4, 1, 2,
    )
    _rule(cv, 500, 2)

    # ---- second row: Mauritania boat, Spain election ----
    col_w = (CONTENT - 16) // 2
    bottom = _story(
        cv, MARGIN, 510, col_w,
        "AFRICA",
        "BOAT TOLL CLIMBS OFF MAURITANIA",
        "About 300 people were aboard the boat from Senegal; more than "
        "100 are dead, and the toll may reach 224.",
        panel_sea, 110, 3, 2, 3,
    )
    bottom = max(bottom, _story(
        cv, MARGIN + col_w + 16, 510, col_w,
        "EUROPE",
        "FEIJOO VOWS TO GOVERN AFTER PP ELECTION WIN",
        "The People's Party won 132 seats and needs Vox's 52; Sanchez "
        "resigned as party leader.",
        panel_ballot, 110, 3, 2, 3,
    ))
    cv.fill_rect(MARGIN + col_w + 7, 510, 1, bottom - 510, (180, 175, 160))
    _rule(cv, 758, 2)

    # ---- third row: Kim in Beijing, space weapon, India ----
    third_w = (CONTENT - 24) // 3
    xs = [MARGIN, MARGIN + third_w + 12, MARGIN + 2 * (third_w + 12)]
    stories = [
        ("ASIA", "KIM IN BEIJING FOR FIRST STATE VISIT",
         "Kim Jong Un arrived by armoured train; Xi vowed 'firm support'.",
         panel_train),
        ("DEFENCE", "PENTAGON: CHINA TESTED NEW SPACE WEAPON",
         "China tried a new space weapon in orbit, the Pentagon confirmed.",
         panel_space),
        ("ASIA", "INDIA MOVES TO EXPAND PARLIAMENT",
         "Parliament is set to grow, with a third of seats reserved for women.",
         panel_parliament),
    ]
    bottom = 0
    for x, (kicker, headline, standfirst, panel) in zip(xs, stories):
        bottom = max(bottom, _story(
            cv, x, 768, third_w, kicker, headline, standfirst, panel, 70, 2, 2, 3))
    cv.fill_rect(xs[1] - 6, 768, 1, bottom - 768, (180, 175, 160))
    cv.fill_rect(xs[2] - 6, 768, 1, bottom - 768, (180, 175, 160))
    _rule(cv, 962, 2)

    # ---- footer ----
    draw_text_centered(cv, WIDTH // 2, 970,
                       "All stories first reported on Thursday 3 December 2026.",
                       2, SOFT)
    draw_text_centered(cv, WIDTH // 2, 988,
                       "Also: shadow-fleet ship boarded \u2022 rifle bans weighed "
                       "\u2022 122 bodies in Cape Town",
                       2, SOFT)
    return png_bytes(cv)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = build_image()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s: %d bytes, %dx%d" % (path, len(data), WIDTH, HEIGHT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
