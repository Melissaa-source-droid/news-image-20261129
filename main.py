#!/usr/bin/env python3
"""THE WORLD TODAY - front page for Sunday, 29 November 2026.

A pure-standard-library Python program: it draws a 1024x1024 newspaper
front page (masthead, lead story, four supporting stories, one strip story)
and writes it as entry.png. No third-party packages, no network, no fonts
from disk: the letterforms come from a small 5x7 bitmap font defined below,
so the program renders byte-identically anywhere Python 3 runs.

Stories (each verified against at least two independent sources on
29 Nov 2026; none reused from the 28 November front page):
  1. Spain votes in a snap general election; the far right could enter
     national government for the first time since Franco.
  2. A magnitude 6.2 earthquake shakes Kamchatka at 1.15 a.m. local time.
  3. Medecins Sans Frontieres condemns an Israeli strike that killed two
     of its staff near a Gaza City clinic.
  4. Netanyahu and rival Eisenkot hold unity talks in Israel today.
  5. A 12-year-old boy is pulled alive from a 30-metre borehole in
     Indonesia after three hours trapped underground.
  6. Yemen's army hits Houthi positions as the UN warns of a deepening
     hunger crisis.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)   # newsprint cream
INK = (18, 18, 18)        # near-black ink
RED = (176, 30, 36)       # broadsheet red
BLUE = (31, 58, 95)       # deep blue for secondary marks
GREY = (110, 105, 92)     # muted rule grey
LIGHT = (255, 255, 255)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
# A few lowercase letters (g, j, p, q, y) carry an 8th row as a descender.
FONT = {
'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
'0': (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
'1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
'2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
'3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
'4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
'5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
'6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
'7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
'8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
'9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
'a': (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
'g': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#.", ".##.."),
'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
'y': (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
'.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
'!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
'?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
"'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
'"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
'-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
'(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
'/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
'%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
'&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
'+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
'=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
'$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
'~': (".....", ".....", ".##.#", "#.##.", ".....", ".....", "....."),
}

# ---------------------------------------------------------------- PNG writer
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, pixels, width, height):
    """pixels: bytearray of RGB bytes, row-major. Deterministic output."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter: none
        raw += pixels[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", comp)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.px = bytearray(bg * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=False):
        x = 0
        y = r
        d = 3 - 2 * r
        while y >= x:
            if fill:
                for xx in range(cx - x, cx + x + 1):
                    self.set(xx, cy + y, color)
                    self.set(xx, cy - y, color)
                for xx in range(cx - y, cx + y + 1):
                    self.set(xx, cy + x, color)
                    self.set(xx, cy - x, color)
            else:
                for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                               (cx + x, cy - y), (cx - x, cy - y),
                               (cx + y, cy + x), (cx - y, cy + x),
                               (cx + y, cy - x), (cx - y, cy - x)):
                    self.set(px, py, color)
            x += 1
            if d > 0:
                y -= 1
                d += 4 * (x - y) + 10
            else:
                d += 4 * x + 6

    def ellipse(self, cx, cy, rx, ry, color, fill=False):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                v = ((xx - cx) ** 2) / (rx * rx) + ((yy - cy) ** 2) / (ry * ry)
                if fill:
                    if v <= 1.0:
                        self.set(xx, yy, color)
                elif 0.85 <= v <= 1.12:
                    self.set(xx, yy, color)

    def polyline(self, pts, color, thick=1):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            self.line(x0, y0, x1, y1, color, thick)

    def triangle(self, p0, p1, p2, color):
        xs = [p0[0], p1[0], p2[0]]
        ys = [p0[1], p1[1], p2[1]]
        for yy in range(min(ys), max(ys) + 1):
            for xx in range(min(xs), max(xs) + 1):
                d0 = (xx - p1[0]) * (p0[1] - p1[1]) - (p0[0] - p1[0]) * (yy - p1[1])
                d1 = (xx - p2[0]) * (p1[1] - p2[1]) - (p1[0] - p2[0]) * (yy - p2[1])
                d2 = (xx - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (yy - p0[1])
                if (d0 >= 0 and d1 >= 0 and d2 >= 0) or (d0 <= 0 and d1 <= 0 and d2 <= 0):
                    self.set(xx, yy, color)


# ---------------------------------------------------------------- text
def text_width(text, scale):
    return sum((6 if ch in FONT else 0) for ch in text) * scale - scale


def draw_text(cv, x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT[' ']
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == '#':
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def wrap_text(text, scale, max_width):
    """Split text into lines that fit max_width pixels at the given scale."""
    words = text.split(' ')
    lines = []
    cur = ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, text, scale, color, max_width, leading=None):
    if leading is None:
        leading = 9 * scale
    for line in wrap_text(text, scale, max_width):
        draw_text(cv, x, y, line, scale, color)
        y += leading
    return y

# ---------------------------------------------------------------- pictograms
def draw_globe(cv, cx, cy, r):
    cv.circle(cx, cy, r, INK)
    cv.ellipse(cx, cy, r, r // 2 + 2, INK)
    cv.ellipse(cx, cy, r // 2 + 2, r, INK)
    cv.hline(cx - r, cy, 2 * r, INK)
    cv.circle(cx, cy, 5, RED, fill=True)


def draw_ballot_box(cv, x, y, s):
    """Ballot box with a checked ballot slip. s ~ box width."""
    bx, by = x, y + s // 3
    bw, bh = s, int(s * 0.62)
    cv.rect(bx, by, bw, bh, INK)                    # box body
    cv.rect(bx + 6, by + 6, bw - 12, bh - 12, PAPER)
    cv.rect(bx - 8, by - 12, bw + 16, 14, RED)     # lid
    cv.rect(bx + bw // 2 - 14, by - 12, 28, 6, INK)  # slot shadow
    # ballot slip rising from the slot
    sx = bx + bw // 2 - 16
    cv.rect(sx, by - s // 2, 32, s // 2 + 4, LIGHT)
    cv.line(sx, by - s // 2, sx + 32, by - s // 2, INK)
    cv.line(sx, by - s // 2, sx, by + 2, INK)
    cv.line(sx + 32, by - s // 2, sx + 32, by + 2, INK)
    # red check mark on the slip
    cv.polyline([(sx + 6, by - s // 4 + 2), (sx + 13, by - s // 4 + 9),
                 (sx + 27, by - s // 2 + 6)], RED, thick=4)
    # small cross on the box front
    cv.line(bx + bw // 2 - 12, by + bh // 2, bx + bw // 2 + 12, by + bh // 2, RED, thick=3)
    cv.line(bx + bw // 2, by + bh // 2 - 12, bx + bw // 2, by + bh // 2 + 12, RED, thick=3)


def draw_seismograph(cv, x, y, w, h):
    """A seismograph trace: flat line, then a violent spike."""
    cv.rect(x, y, w, h, LIGHT)
    for xx in range(x, x + w):
        cv.set(xx, y, INK)
        cv.set(xx, y + h - 1, INK)
    for yy in range(y, y + h):
        cv.set(x, yy, INK)
        cv.set(x + w - 1, yy, INK)
    mid = y + h // 2
    pts = [(x + 6, mid), (x + w // 4, mid), (x + w // 4 + 14, mid - 8),
           (x + w // 4 + 26, mid + 10), (x + w // 2 - 8, mid - h // 2 + 6),
           (x + w // 2 + 6, mid + h // 2 - 8), (x + w // 2 + 22, mid - 12),
           (x + 3 * w // 4, mid + 4), (x + w - 8, mid)]
    cv.polyline(pts, RED, thick=3)
    # small mountain marker at the foot of the trace
    cv.line(x + 8, y + h - 8, x + w // 4, y + h - 26, GREY, thick=2)
    cv.line(x + w // 4, y + h - 26, x + w // 2 - 6, y + h - 8, GREY, thick=2)


def draw_cross_emblem(cv, cx, cy, r):
    cv.circle(cx, cy, r, RED, fill=True)
    cv.circle(cx, cy, r, INK)
    cv.rect(cx - r // 3, cy - r // 5 * 3, 2 * r // 3, 6 * r // 5, LIGHT)
    cv.rect(cx - r // 5 * 3, cy - r // 3, 6 * r // 5, 2 * r // 3, LIGHT)


def draw_talks(cv, cx, cy, r):
    """Two overlapping circles seated at one table, olive sprig between."""
    cr = r // 2 - 6
    cy0 = cy + 4
    cv.circle(cx - r // 2, cy0, cr, BLUE)
    cv.circle(cx - r // 2, cy0, cr - 6, PAPER)
    cv.circle(cx + r // 2, cy0, cr, INK)
    cv.circle(cx + r // 2, cy0, cr - 6, PAPER)
    cv.circle(cx - r // 2, cy0, 5, BLUE, fill=True)
    cv.circle(cx + r // 2, cy0, 5, INK, fill=True)
    cv.hline(cx - r, cy0 + cr, 2 * r, INK, thick=3)
    # olive sprig between them
    cv.line(cx, cy0 - 26, cx, cy0 + 8, (74, 110, 60), thick=2)
    cv.line(cx, cy0 - 18, cx - 13, cy0 - 26, (74, 110, 60), thick=2)
    cv.line(cx, cy0 - 12, cx + 13, cy0 - 20, (74, 110, 60), thick=2)


def draw_well(cv, cx, cy, r):
    """A borehole seen from above: stone rim, rope going down."""
    cv.ellipse(cx, cy, r, r // 2, INK, fill=True)
    cv.ellipse(cx, cy, r - 8, r // 2 - 4, (64, 60, 52), fill=True)
    cv.ellipse(cx, cy, r - 8, r // 2 - 4, INK)
    cv.ellipse(cx, cy, r, r // 2, INK)
    cv.vline(cx, cy, r * 2, RED, thick=3)          # rope down the shaft
    cv.circle(cx, cy + r * 2 - 6, 9, RED, fill=True)  # helmet / rescued boy
    cv.circle(cx, cy + r * 2 - 6, 9, INK)
    # rescue frame: two posts and a crossbar
    cv.line(cx - r - 14, cy - r, cx - r - 14, cy + r, INK, thick=3)
    cv.line(cx + r + 14, cy - r, cx + r + 14, cy + r, INK, thick=3)
    cv.line(cx - r - 14, cy - r, cx + r + 14, cy - r, INK, thick=3)


def draw_wheat_bowl(cv, cx, cy, r):
    """A bowl with wheat stalks: hunger, and the grain that must reach it."""
    cv.ellipse(cx, cy + r // 2, r, r // 2, INK)
    cv.line(cx - r, cy + r // 2, cx - r // 2, cy + r, INK, thick=3)
    cv.line(cx + r, cy + r // 2, cx + r // 2, cy + r, INK, thick=3)
    cv.line(cx - r // 2, cy + r, cx + r // 2, cy + r, INK, thick=3)
    for dx in (-r // 2, 0, r // 2):
        cv.line(cx + dx, cy + r // 2 - 4, cx + dx, cy - r, (176, 140, 40), thick=3)
        for k in range(3):
            yy = cy - r + 8 + k * 12
            cv.line(cx + dx, yy, cx + dx - 8, yy - 6, (176, 140, 40), thick=2)
            cv.line(cx + dx, yy, cx + dx + 8, yy - 6, (176, 140, 40), thick=2)


# ---------------------------------------------------------------- page layout
def rule(cv, x, y, w, color=INK, thick=2):
    cv.hline(x, y, w, color, thick=thick)


def story_block(cv, x, y, w, kicker, headline_lines, deck, pic, pic_h,
                head_scale=3, deck_scale=2):
    """Headline + deck on the left, pictogram on the right. Returns bottom y."""
    draw_text(cv, x, y, kicker, 2, RED)
    y += 22
    for line in headline_lines:
        draw_text(cv, x, y, line, head_scale, INK)
        y += 9 * head_scale + 2
    y += 2
    y = draw_para(cv, x, y, deck, deck_scale, INK, w - 170, leading=10 * deck_scale)
    return y


def build_page():
    cv = Canvas(W, H, PAPER)
    mx = 36                      # side margin
    right = W - mx

    # ---- masthead ------------------------------------------------------
    title = "THE WORLD TODAY"
    tw = text_width(title, 7)
    draw_text(cv, (W - tw) // 2, 52, title, 7, INK)
    draw_globe(cv, W - mx - 42, 60, 30)
    rule(cv, mx, 128, right - mx, INK, thick=4)
    rule(cv, mx, 134, right - mx, INK, thick=1)
    dl = "SUNDAY, 29 NOVEMBER 2026"
    draw_text(cv, mx, 146, dl, 2, INK)
    tag = "ONE DAY. SIX STORIES. THE WHOLE WORLD."
    draw_text(cv, right - text_width(tag, 2), 146, tag, 2, RED)
    rule(cv, mx, 168, right - mx, INK, thick=1)

    # ---- lead story: Spain votes ---------------------------------------
    y = 186
    draw_text(cv, mx, y, "SPAIN DECIDES", 2, RED)
    y += 24
    draw_text(cv, mx, y, "SPAIN VOTES IN", 5, INK)
    y += 9 * 5 + 4
    draw_text(cv, mx, y, "SNAP ELECTION", 5, INK)
    y += 9 * 5 + 8
    lead_deck = ("The far right could enter national government for the first "
                 "time since Franco, as polls put the People's Party first "
                 "and Vox holding the balance of power.")
    y = draw_para(cv, mx, y, lead_deck, 2, INK, 620, leading=20)
    draw_ballot_box(cv, 700, 210, 210)
    # poll bar under the lead
    py = 452
    draw_text(cv, mx, py, "POLLS: PP 31%   PSOE 29%   VOX 18%   -   PP + VOX ~190 OF 350 SEATS",
              2, BLUE)
    rule(cv, mx, 478, right - mx, INK, thick=2)

    # ---- middle: two columns, four stories ----------------------------
    col_w = 452
    lx, rx = mx, mx + col_w + 48
    y = 500
    # left column, top: Kamchatka
    draw_text(cv, lx, y, "THE EARTH MOVES", 2, RED)
    y += 22
    draw_text(cv, lx, y, "QUAKE SHAKES", 3, INK)
    y += 29
    draw_text(cv, lx, y, "KAMCHATKA", 3, INK)
    y += 31
    y = draw_para(cv, lx, y,
                  "Magnitude 6.2 at 1.15 a.m., 72 km from Petropavlovsk. "
                  "No tsunami threat.",
                  2, INK, col_w - 130, leading=20)
    draw_seismograph(cv, lx + col_w - 120, 500, 120, 92)
    rule(cv, lx, 648, col_w, GREY, thick=1)
    # left column, bottom: Gaza / MSF
    y = 664
    draw_text(cv, lx, y, "AID UNDER FIRE", 2, RED)
    y += 22
    draw_text(cv, lx, y, "MSF CONDEMNS", 3, INK)
    y += 29
    draw_text(cv, lx, y, "GAZA STRIKE", 3, INK)
    y += 31
    y = draw_para(cv, lx, y,
                  "Two aid workers killed near a Gaza clinic the charity "
                  "says was clearly marked.",
                  2, INK, col_w - 130, leading=20)
    draw_cross_emblem(cv, lx + col_w - 62, 700, 46)
    # right column, top: Israel talks
    y = 500
    draw_text(cv, rx, y, "JERUSALEM", 2, RED)
    y += 22
    draw_text(cv, rx, y, "UNITY TALKS", 3, INK)
    y += 29
    draw_text(cv, rx, y, "DUE TODAY", 3, INK)
    y += 31
    y = draw_para(cv, rx, y,
                  "Netanyahu and Eisenkot meet after the PM offered a "
                  "rotating government.",
                  2, INK, col_w - 130, leading=20)
    draw_talks(cv, rx + col_w - 60, 540, 60)
    rule(cv, rx, 648, col_w, GREY, thick=1)
    # right column, bottom: Indonesia rescue
    y = 664
    draw_text(cv, rx, y, "RESCUE", 2, RED)
    y += 22
    draw_text(cv, rx, y, "BOY PULLED", 3, INK)
    y += 29
    draw_text(cv, rx, y, "ALIVE FROM WELL", 3, INK)
    y += 31
    y = draw_para(cv, rx, y,
                  "A 12-year-old is freed in Indonesia after three hours "
                  "trapped 30 metres down.",
                  2, INK, col_w - 130, leading=20)
    draw_well(cv, rx + col_w - 70, 700, 42)
    rule(cv, mx, 812, right - mx, INK, thick=2)

    # ---- bottom strip: Yemen -------------------------------------------
    y = 828
    draw_text(cv, mx, y, "WAR AND HUNGER", 2, RED)
    y += 22
    draw_text(cv, mx, y, "YEMEN ARMY HITS HOUTHIS", 3, INK)
    y += 29
    draw_text(cv, mx, y, "AS UN WARNS OF HUNGER", 3, INK)
    y += 31
    draw_para(cv, mx, y,
              "Fighting grinds on while the United Nations warns the hunger "
              "crisis is deepening across the region.",
              2, INK, 700, leading=20)
    draw_wheat_bowl(cv, right - 90, 872, 58)

    # ---- footer ---------------------------------------------------------
    rule(cv, mx, 956, right - mx, INK, thick=1)
    foot = "THE WORLD TODAY  -  SUNDAY 29 NOVEMBER 2026  -  SIX STORIES, ONE DAY  -  PAGE 1"
    draw_text(cv, mx, 970, foot, 2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build_page()
    path = os.path.join(out_dir, "entry.png")
    write_png(path, cv.px, W, H)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
