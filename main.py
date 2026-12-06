#!/usr/bin/env python3
"""THE WORLD TODAY - front page of world news, Sunday 6 December 2026.

Draws a 1024x1024 newspaper front page as a PNG, stdlib only.
Deterministic: no time, no randomness, no network. Every run writes
the same bytes. Output: /output/entry.png (see resolve_output).
"""
import binascii
import os
import struct
import sys
import zlib
from math import isqrt

W = 1024
H = 1024

INK = (18, 18, 18)
PAPER = (250, 247, 238)
RED = (158, 28, 28)
BLUE = (28, 58, 110)
GREY = (110, 108, 100)
OCHRE = (196, 138, 52)
TEAL = (24, 96, 96)

# 5x7 bitmap font. Each glyph is 7 rows; bit 4 is the leftmost pixel.
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    'a': (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    'b': (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    'c': (0x00, 0x00, 0x0E, 0x10, 0x10, 0x10, 0x0E),
    'd': (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    'e': (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    'f': (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    'g': (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'h': (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    'i': (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    'j': (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    'k': (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    'l': (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'm': (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    'n': (0x00, 0x00, 0x16, 0x19, 0x11, 0x11, 0x11),
    'o': (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    'p': (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    'q': (0x00, 0x00, 0x0D, 0x13, 0x11, 0x0F, 0x01),
    'r': (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    's': (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    't': (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    'u': (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    'v': (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'w': (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'x': (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    'y': (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'z': (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    '.': (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ',': (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    ':': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ';': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    '-': (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '+': (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    '=': (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    '*': (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
}


class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * (W * H))

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, W), min(y + h, H)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def frame(self, x, y, w, h, color, t=1):
        self.hline(x, y, w, color, t)
        self.hline(x, y + h - t, w, color, t)
        self.vline(x, y, h, color, t)
        self.vline(x + w - t, y, h, color, t)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = isqrt(r * r - dy * dy)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # Filled triangle by scanlines (integer math, deterministic).
        ys = sorted(((y0, x0), (y1, x1), (y2, x2)))
        (ya, xa), (yb, xb), (yc, xc) = ys
        if ya == yc:
            return
        for y in range(ya, yc + 1):
            if y < yb:
                t1 = (y - ya) / (yb - ya) if yb != ya else 0.0
                t2 = (y - ya) / (yc - ya)
                xl = xa + (xb - xa) * t1
                xr = xa + (xc - xa) * t2
            else:
                t1 = (y - yb) / (yc - yb) if yc != yb else 0.0
                t2 = (y - ya) / (yc - ya)
                xl = xb + (xc - xb) * t1
                xr = xa + (xc - xa) * t2
            if xl > xr:
                xl, xr = xr, xl
            self.rect(int(xl), y, int(xr) - int(xl) + 1, 1, color)

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, color):
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch)
            if glyph is None:
                continue
            gx = x + ci * 6 * scale
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (0x10 >> col):
                        self.rect(gx + col * scale, y + row * scale,
                                  scale, scale, color)

    def draw_centered(self, y, s, scale, color):
        w = self.text_width(s, scale)
        self.draw_text((W - w) // 2, y, s, scale, color)


def wrap_text(cv, s, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines = []
    for raw in s.split('\n'):
        words = raw.split(' ')
        cur = ''
        for word in words:
            trial = word if not cur else cur + ' ' + word
            if cv.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur or not lines:
            lines.append(cur)
    return lines


def draw_block(cv, x, y, max_w, lines, scale, color, leading=None):
    """Draw wrapped lines; returns y after the last line."""
    if leading is None:
        leading = 7 * scale + 4
    for ln in lines:
        cv.draw_text(x, y, ln, scale, color)
        y += leading
    return y


def kicker(cv, x, y, s, color=RED):
    cv.draw_text(x, y, s, 2, color)
    return y + 20


def encode_png(cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', binascii.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))


def resolve_output():
    """ENTRY_OUT (file or dir) -> MAKEFUN_OUTPUT_DIR -> /output/entry.png
    -> cwd/entry.png. Never writes into the repo when ENTRY_OUT is unset."""
    entry_out = os.environ.get('ENTRY_OUT')
    if entry_out:
        if os.path.isdir(entry_out):
            return os.path.join(entry_out, 'entry.png')
        return entry_out
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if out_dir:
        return os.path.join(out_dir, 'entry.png')
    if os.path.isdir('/output'):
        return '/output/entry.png'
    return os.path.join(os.getcwd(), 'entry.png')


def draw_masthead(cv):
    cv.frame(12, 12, W - 24, H - 24, INK, 3)
    cv.draw_centered(34, 'THE WORLD TODAY', 9, INK)
    cv.hline(40, 116, W - 80, INK, 3)
    cv.hline(40, 122, W - 80, INK, 1)
    cv.draw_centered(134, 'SUNDAY, 6 DECEMBER 2026', 3, INK)
    cv.draw_text(40, 134, 'WORLD EDITION', 2, GREY)
    right = 'ONE DAY  -  ONE PAGE'
    cv.draw_text(W - 40 - cv.text_width(right, 2), 134, right, 2, GREY)
    cv.hline(40, 164, W - 80, INK, 3)


def draw_hero(cv):
    x, y, w = 40, 186, 600
    y = kicker(cv, x, y, 'PAKISTAN  -  REKO DIQ COPPER MINE')
    head = wrap_text(cv, 'HOSTAGES KILLED IN PAKISTAN MINE ATTACK', 4, w)
    y = draw_block(cv, x, y + 6, w, head, 4, INK, leading=34)
    deck = ('Militants stormed the Reko Diq copper mine in south-west '
            'Pakistan, killing eight people and taking hostages including '
            'Australians. Pakistan says all the attackers were killed.')
    y = draw_block(cv, x, y + 8, w, wrap_text(cv, deck, 2, w), 2, INK,
                   leading=19)
    # Illustration: desert dusk over the mine. Flat shapes, drawn by code.
    ix, iy, iw, ih = x, y + 10, w, 150
    cv.rect(ix, iy, iw, ih, (232, 214, 178))
    cv.disc(ix + iw - 90, iy + 34, 24, OCHRE)
    cv.triangle(ix + 10, iy + ih - 46, ix + 130, iy + 20, ix + 250, iy + ih - 46,
                (120, 96, 70))
    cv.triangle(ix + 190, iy + ih - 46, ix + 330, iy + 44, ix + 470, iy + ih - 46,
                (96, 76, 56))
    cv.triangle(ix + 420, iy + ih - 46, ix + 520, iy + 62, ix + iw - 10,
                iy + ih - 46, (120, 96, 70))
    cv.rect(ix, iy + ih - 46, iw, 46, (176, 138, 82))
    # Mine headframe tower.
    tx = ix + 300
    cv.rect(tx, iy + 58, 8, 92, INK)
    cv.rect(tx + 44, iy + 58, 8, 92, INK)
    cv.rect(tx - 8, iy + 52, 68, 8, INK)
    cv.disc(tx + 26, iy + 44, 14, INK)
    cv.disc(tx + 26, iy + 44, 8, OCHRE)
    cv.rect(tx - 16, iy + 96, 84, 6, INK)
    cv.rect(tx + 4, iy + 108, 44, 6, INK)
    # Warning triangle.
    wx = ix + 60
    cv.triangle(wx, iy + 96, wx + 22, iy + 132, wx + 44, iy + 96, RED)
    cv.rect(wx + 20, iy + 104, 4, 16, PAPER)
    cv.rect(wx + 20, iy + 124, 4, 4, PAPER)
    cap = ('The Reko Diq mine in Balochistan, where gunmen seized staff '
           'on Thursday.')
    draw_block(cv, x, iy + ih + 10, w, wrap_text(cv, cap, 2, w), 2, GREY,
               leading=19)


def draw_rest(cv):
    # ---- Right column: two stories beside the hero ----
    rx, rw = 668, 316
    y = 186
    y = kicker(cv, rx, y, 'UNITED STATES')
    head = wrap_text(cv, 'FORT HOOD SHOOTER EXECUTED', 3, rw)
    y = draw_block(cv, rx, y + 4, rw, head, 3, INK, leading=26)
    body = ('Nidal Hasan, who killed 13 people at Fort Hood in 2009, was '
            'executed by firing squad on Saturday. He was pronounced dead '
            'at 1:17 p.m. local time.')
    y = draw_block(cv, rx, y + 6, rw, wrap_text(cv, body, 2, rw), 2, INK,
                   leading=19)
    y += 10
    cv.hline(rx, y, rw, INK, 2)
    y += 14
    y = kicker(cv, rx, y, 'CHINA')
    head = wrap_text(cv, '26 DIE IN CHINA TUNNEL FIRE', 3, rw)
    y = draw_block(cv, rx, y + 4, rw, head, 3, INK, leading=26)
    body = ('A lorry caught fire inside an expressway tunnel in China, '
            'killing 26 people, state media reported.')
    y = draw_block(cv, rx, y + 6, rw, wrap_text(cv, body, 2, rw), 2, INK,
                   leading=19)

    # ---- Divider, then bottom row of three stories ----
    cv.hline(40, 578, W - 80, INK, 3)
    cols = [(40, 300), (356, 300), (672, 312)]
    # Story 4: trilateral summit.
    cx, cw = cols[0]
    y = 598
    y = kicker(cv, cx, y, 'SHENZHEN, CHINA')
    head = wrap_text(cv, 'SUMMIT OF THREE POWERS', 3, cw)
    y = draw_block(cv, cx, y + 4, cw, head, 3, INK, leading=26)
    body = ('Donald Trump, Xi Jinping and Vladimir Putin held the first '
            'trilateral summit of the three nuclear powers, talking arms '
            'control and the war in Ukraine. No concrete deal was announced.')
    y = draw_block(cv, cx, y + 6, cw, wrap_text(cv, body, 2, cw), 2, INK,
                   leading=19)
    # Three small flags: US, China, Russia.
    fy = y + 8
    cv.rect(cx, fy, 60, 36, (178, 34, 34))
    for i in range(4):
        cv.rect(cx, fy + i * 9, 60, 4, PAPER)
    cv.rect(cx, fy, 26, 18, BLUE)
    cv.rect(cx + 76, fy, 60, 36, (222, 41, 16))
    cv.disc(cx + 96, fy + 18, 7, (255, 222, 0))
    cv.rect(cx + 152, fy, 60, 36, PAPER)
    cv.rect(cx + 152, fy, 60, 12, (210, 210, 210))
    cv.rect(cx + 152, fy + 12, 60, 12, BLUE)
    cv.rect(cx + 152, fy + 24, 60, 12, RED)
    cv.draw_text(cx, fy + 46, 'US  -  CHINA  -  RUSSIA', 2, GREY)
    # Story 5: Waltz + Bolton.
    cx, cw = cols[1]
    y = 598
    y = kicker(cv, cx, y, 'WASHINGTON')
    head = wrap_text(cv, 'WALTZ NAMED PRESS SECRETARY', 3, cw)
    y = draw_block(cv, cx, y + 4, cw, head, 3, INK, leading=26)
    body = ('President Trump named Mike Waltz, his ambassador to the United '
            'Nations, as White House press secretary from 1 January.')
    y = draw_block(cv, cx, y + 6, cw, wrap_text(cv, body, 2, cw), 2, INK,
                   leading=19)
    cv.hline(cx, y + 4, cw, GREY, 1)
    y += 16
    cv.draw_text(cx, y, 'ALSO:', 2, RED)
    y += 20
    body = ('John Bolton, his former national security adviser, was jailed '
            'for six months for mishandling classified material.')
    y = draw_block(cv, cx, y, cw, wrap_text(cv, body, 2, cw), 2, INK,
                   leading=19)
    # Story 6: sport and markets.
    cx, cw = cols[2]
    y = 598
    y = kicker(cv, cx, y, 'SPORT  &  MARKETS')
    head = wrap_text(cv, 'CITY HELD; HADJAR ON POLE', 3, cw)
    y = draw_block(cv, cx, y + 4, cw, head, 3, INK, leading=26)
    body = ('Brentford held Manchester City 1-1 with an 88th-minute '
            'equaliser from Igor Thiago. Isack Hadjar took his first '
            'Formula 1 pole at the Abu Dhabi Grand Prix.')
    y = draw_block(cv, cx, y + 6, cw, wrap_text(cv, body, 2, cw), 2, INK,
                   leading=19)
    cv.hline(cx, y + 4, cw, GREY, 1)
    y += 16
    cv.draw_text(cx, y, 'BITCOIN BELOW $41,000', 2, RED)
    y += 22
    body = ('Bitcoin fell below $41,000, cut in half in a month as AI and '
            'encryption fears rattled crypto markets.')
    y = draw_block(cv, cx, y, cw, wrap_text(cv, body, 2, cw), 2, INK,
                   leading=19)

    # ---- Footer: date restated + sources ----
    cv.hline(40, 950, W - 80, INK, 1)
    cv.draw_centered(962, 'SUNDAY 6 DECEMBER 2026  -  THE WORLD IN ONE PAGE',
                     2, INK)
    cv.draw_centered(984,
                     'Sources: Reuters, USA TODAY, BBC, Dateline Wire, '
                     'Argus weekly recap', 2, GREY)
    # Column rules between bottom stories.
    cv.vline(344, 598, 336, GREY, 1)
    cv.vline(660, 598, 336, GREY, 1)


def main():
    cv = Canvas()
    draw_masthead(cv)
    draw_hero(cv)
    draw_rest(cv)
    data = encode_png(cv)
    path = resolve_output()
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)
    sys.stdout.write('wrote %s (%d bytes)\n' % (path, len(data)))


if __name__ == '__main__':
    main()
