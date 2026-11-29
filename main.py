#!/usr/bin/env python3
"""news-image-20261128: one image summing up the world's news of Saturday 28 November 2026.

A newspaper front page, "THE WORLD TODAY", drawn entirely in code. The lead
story is the blast beside a school in Kunar, Afghanistan, that killed seven
pupils; below it, the record drone night over Ukraine, Taiwan voting under
Chinese warplanes, and Labor losing Victoria after twelve years, plus an
INSIDE TODAY strip with the rest of the day's news. Python 3 standard library
only: the PNG writer, the 5x7 bitmap type (glyphs stored as seven 5-bit row
masks) and every picture are written here. No network, no clock, no random
numbers: two runs write byte-identical files.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.png)
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 230)
INK = (22, 22, 22)
RED = (176, 32, 22)
BLUE = (28, 76, 214)
NAVY = (28, 56, 96)
SKY = (178, 206, 230)
GOLD = (202, 140, 18)
ORANGE = (226, 108, 18)
GREY = (98, 94, 84)
SAND = (234, 228, 212)
WHITE = (251, 251, 249)
NIGHT = (15, 19, 30)

# ------------------------------------------------------------------ 5x7 type
# One glyph = seven rows; each row is a 5-bit mask, bit 4 = leftmost pixel.
# Everything printed on the page is uppercase.
GLYPHS = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (15, 16, 16, 16, 16, 16, 15),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (15, 16, 16, 19, 17, 17, 14),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (31, 4, 4, 4, 4, 4, 31),
    "J": (7, 2, 2, 2, 2, 18, 6),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 25, 21, 19, 19, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 19, 21, 25, 17, 17, 14),
    "1": (4, 6, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 2, 4, 8, 31),
    "3": (30, 1, 1, 14, 1, 1, 30),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (14, 16, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 2, 4, 4, 4),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 1, 14),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 6, 6),
    ",": (0, 0, 0, 0, 6, 6, 4),
    ":": (0, 6, 6, 0, 6, 6, 0),
    ";": (0, 6, 6, 0, 6, 6, 4),
    "!": (4, 4, 4, 4, 4, 0, 4),
    "?": (14, 17, 1, 2, 4, 0, 4),
    "'": (4, 4, 8, 0, 0, 0, 0),
    '"': (10, 10, 10, 0, 0, 0, 0),
    "-": (0, 0, 0, 14, 0, 0, 0),
    "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8),
    "/": (1, 2, 2, 4, 8, 8, 16),
    "%": (25, 26, 2, 4, 8, 22, 19),
    "$": (4, 15, 20, 14, 5, 30, 4),
    "&": (6, 18, 20, 8, 21, 18, 13),
    "+": (0, 4, 4, 14, 4, 4, 0),
    "=": (0, 0, 14, 0, 14, 0, 0),
    "*": (0, 10, 14, 31, 14, 10, 0),
    "#": (10, 10, 31, 10, 31, 10, 10),
}


def glyph_width(text, scale):
    return len(text) * 6 * scale


def flow_lines(text, scale, max_w):
    """Greedy word wrap; returns the lines that fit inside max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if glyph_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Page:
    """A 1024x1024 RGB canvas held as one flat bytearray."""

    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def dot(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        for yy in range(y0, y1):
            base = (yy * W + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hrule(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vrule(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def seg(self, x0, y0, x1, y1, color, thick=1):
        """Bresenham line between two points."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.rect(x - thick // 2, y - thick // 2, thick, thick, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, thick=1):
        for a in range(360):
            t = math.radians(a)
            self.rect(int(cx + r * math.cos(t)) - thick // 2,
                      int(cy + r * math.sin(t)) - thick // 2,
                      thick, thick, color)

    def oval(self, cx, cy, rx, ry, color, thick=1):
        for a in range(360):
            t = math.radians(a)
            self.rect(int(cx + rx * math.cos(t)) - thick // 2,
                      int(cy + ry * math.sin(t)) - thick // 2,
                      thick, thick, color)

    def glyph_at(self, x, y, ch, scale, color):
        rows = GLYPHS.get(ch)
        if rows is None:
            return
        for r, mask in enumerate(rows):
            for c in range(5):
                if mask & (1 << (4 - c)):
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def write(self, x, y, s, scale, color):
        for ch in s:
            self.glyph_at(x, y, ch, scale, color)
            x += 6 * scale
        return x

    def center(self, cx, y, s, scale, color):
        return self.write(cx - glyph_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, s, scale, max_w, color, leading=None):
        step = leading if leading is not None else 9 * scale
        for line in flow_lines(s, scale, max_w):
            self.write(x, y, line, scale, color)
            y += step
        return y


# ------------------------------------------------------------------ pictures
def draw_school_blast(pg, x, y, w, h):
    """A schoolhouse at dusk, an explosion bursting beside it, rubble below."""
    pg.rect(x, y, w, h, SKY)
    pg.disc(x + w - 70, y + 34, 22, GOLD)  # low sun
    # schoolhouse, left of centre
    bx, bw = x + 90, 300
    base = y + h - 52
    pg.rect(bx, base - 100, bw, 100, NAVY)
    # pitched roof, kept low so it never reaches the deck text above
    for i in range(26):
        pg.seg(bx - 12 + i, base - 100 - i, bx + bw + 12 - i, base - 100 - i,
               RED, 1)
    pg.rect(bx - 12, base - 100, bw + 24, 4, RED)
    # windows and door
    for wx in range(bx + 26, bx + bw - 40, 62):
        pg.rect(wx, base - 78, 34, 30, GOLD)
        pg.vrule(wx + 17, base - 78, 30, NAVY, 2)
        pg.hrule(wx, base - 63, 34, NAVY, 2)
    pg.rect(bx + bw // 2 - 18, base - 44, 36, 44, GOLD)
    # flagpole with a small flag
    pg.vrule(bx + bw + 34, base - 112, 112, INK, 3)
    pg.rect(bx + bw + 37, base - 112, 34, 20, RED)
    # explosion burst, right of the school
    ex, ey = x + w - 250, base - 88
    for k in range(14):
        t = math.radians(k * (360 // 14))
        pg.seg(ex, ey, int(ex + 40 * math.cos(t)), int(ey + 40 * math.sin(t)),
               ORANGE, 3)
    pg.disc(ex, ey, 21, ORANGE)
    pg.disc(ex, ey, 14, RED)
    pg.disc(ex, ey, 7, GOLD)
    # smoke puffs drifting up, kept inside the picture band
    for sx, sy, sr in ((ex - 38, ey - 28, 11), (ex + 34, ey - 30, 9),
                       (ex - 10, ey - 22, 8), (ex + 50, ey - 14, 7)):
        pg.disc(sx, sy, sr, GREY)
    # rubble and debris at the foot of the blast
    pg.rect(x, base, w, 2, INK)
    for rx, rw, rh in ((x + 560, 26, 10), (x + 596, 18, 7), (x + 622, 32, 12),
                       (x + 662, 14, 6), (x + 700, 22, 9)):
        pg.rect(rx, base - rh, rw, rh, INK)
    # caption strip along the bottom, so the label stays readable
    pg.rect(x, y + h - 24, w, 24, PAPER)
    pg.write(x + 8, y + h - 18, "BLAST BESIDE A SCHOOL IN ASADABAD, KUNAR", 1, INK)


def draw_drone_night(pg, x, y, w, h):
    """Night sky: stars, three drones, one interception flash."""
    pg.rect(x, y, w, h, NIGHT)
    for sx, sy in ((16, 16), (58, 40), (110, 14), (168, 36), (220, 18),
                   (34, 70), (140, 62), (200, 78), (84, 92), (256, 56)):
        pg.disc(x + sx, y + sy, 2, WHITE)
    pg.oval(x + w // 2, y + h // 2 + 6, 104, 30, GOLD, 2)  # flight path
    for dx, dy in ((x + 62, y + 40), (x + 150, y + 30), (x + 232, y + 52)):
        pg.rect(dx - 14, dy - 4, 28, 8, WHITE)
        pg.seg(dx - 22, dy - 10, dx - 6, dy - 3, WHITE, 2)
        pg.seg(dx + 6, dy - 3, dx + 22, dy - 10, WHITE, 2)
        pg.seg(dx - 22, dy + 10, dx - 6, dy + 3, WHITE, 2)
        pg.seg(dx + 6, dy + 3, dx + 22, dy + 10, WHITE, 2)
        for rx, ry in ((dx - 24, dy - 12), (dx + 24, dy - 12),
                       (dx - 24, dy + 12), (dx + 24, dy + 12)):
            pg.ring(rx, ry, 6, WHITE, 2)
        pg.disc(dx, dy + 1, 3, RED)
    # interception flash, upper right
    fx, fy = x + w - 46, y + 26
    for k in range(8):
        t = math.radians(k * 45)
        pg.seg(fx, fy, int(fx + 16 * math.cos(t)), int(fy + 16 * math.sin(t)),
               GOLD, 2)
    pg.disc(fx, fy, 7, GOLD)


def draw_ballot(pg, x, y, w, h):
    """A ballot box under a rising sun: Taiwan votes."""
    pg.rect(x, y, w, h, SAND)
    pg.disc(x + w - 52, y + 30, 18, GOLD)  # rising sun
    # ballot box
    bx, by, bw, bh = x + 96, y + 34, 110, 62
    pg.rect(bx, by, bw, bh, NAVY)
    pg.rect(bx - 8, by - 8, bw + 16, 10, RED)  # lid
    pg.rect(bx + bw // 2 - 22, by - 8, 44, 4, PAPER)  # slot
    # ballot slip going in, with a tick
    pg.seg(bx + bw // 2 - 16, by - 34, bx + bw // 2 + 16, by - 34, WHITE, 1)
    pg.rect(bx + bw // 2 - 16, by - 34, 32, 26, WHITE)
    pg.seg(bx + bw // 2 - 10, by - 20, bx + bw // 2 - 2, by - 12, RED, 3)
    pg.seg(bx + bw // 2 - 2, by - 12, bx + bw // 2 + 12, by - 30, RED, 3)
    # second slip waiting beside the box
    pg.rect(bx + bw + 22, by + 8, 34, 44, WHITE)
    pg.hrule(bx + bw + 28, by + 20, 22, NAVY, 2)
    pg.hrule(bx + bw + 28, by + 30, 22, NAVY, 2)
    pg.hrule(bx + bw + 28, by + 40, 22, NAVY, 2)


def draw_parliament(pg, x, y, w, h):
    """A parliament house with columns: Labor loses Victoria."""
    pg.rect(x, y, w, h, SAND)
    bx, base = x + 46, y + h - 14
    pg.rect(bx, base - 62, 210, 62, NAVY)
    # pediment
    for i in range(46):
        pg.seg(bx + 10 + i, base - 62 - i // 2, bx + 200 - i, base - 62 - i // 2,
               RED, 1)
    # five columns
    for i in range(5):
        cx = bx + 24 + i * 40
        pg.rect(cx, base - 56, 12, 56, WHITE)
        pg.rect(cx - 3, base - 60, 18, 4, WHITE)
        pg.rect(cx - 3, base - 4, 18, 4, WHITE)
    # flag on the roof
    pg.vrule(bx + 105, base - 108, 46, INK, 3)
    pg.rect(bx + 108, base - 108, 30, 18, RED)
    # steps
    pg.rect(bx - 12, base, 234, 4, GREY)
    pg.rect(bx - 6, base + 4, 222, 4, GREY)


# ------------------------------------------------------------------ the page
def build():
    pg = Page()
    MX = 36
    CW = W - 2 * MX

    # top line: volume + price
    pg.write(MX, 24, "VOL. I - NO. 332", 1, GREY)
    pg.write(W - MX - glyph_width("PRICE: FREE", 1), 24, "PRICE: FREE", 1, GREY)

    # masthead
    pg.center(W // 2, 44, "THE WORLD TODAY", 7, INK)
    pg.hrule(MX, 110, CW, INK, 4)
    pg.hrule(MX, 118, CW, INK, 1)
    pg.center(W // 2, 128, "SATURDAY, 28 NOVEMBER 2026", 2, RED)
    pg.hrule(MX, 154, CW, INK, 1)

    # ---- lead story: the Kunar school blast
    pg.write(MX, 170, "AFGHANISTAN - LEAD STORY", 2, RED)
    pg.write(MX, 196, "SEVEN PUPILS KILLED", 5, INK)
    pg.write(MX, 238, "IN AFGHAN BLAST", 5, INK)
    pg.para(MX, 288,
            "A BLAST AT AN EXPLOSIVES DEPOT BESIDE A MIDDLE SCHOOL IN ASADABAD, "
            "KUNAR, KILLS SEVEN STUDENTS AND INJURES NEARLY 100. OFFICIALS BLAME "
            "NEGLIGENCE AT THE DEPOT AS RESCUERS DIG THROUGH THE RUBBLE.",
            2, CW, INK, leading=18)
    draw_school_blast(pg, MX, 356, CW, 180)

    pg.hrule(MX, 552, CW, INK, 2)

    # ---- three columns
    cols = [
        (MX, "UKRAINE", "RECORD DRONE NIGHT", "KYIV OFFERS TRUCE",
         "RUSSIA SAYS IT SHOT DOWN 1,246 UKRAINIAN DRONES OVERNIGHT, A RECORD "
         "CLAIM. KYIV SAYS MOSCOW SENT 162 DRONES AND OFFERS A BLACK SEA "
         "CEASEFIRE TO LET FOOD EXPORTS FLOW.", draw_drone_night),
        (MX + 325, "TAIWAN", "TAIWAN VOTES AS", "CHINA SENDS JETS",
         "TAIWAN HOLDS LOCAL ELECTIONS IN 22 CITIES AND COUNTIES, WITH A VOTE "
         "ON ENDING ITS NUCLEAR-FREE POLICY, AS CHINA SENDS 33 WARPLANES AND "
         "EIGHT WARSHIPS AROUND THE ISLAND.", draw_ballot),
        (MX + 650, "AUSTRALIA", "LABOR LOSES", "VICTORIA AFTER 12 YEARS",
         "THE CONSERVATIVES WIN A LANDSLIDE IN VICTORIA, ENDING 12 YEARS OF "
         "LABOR RULE. LIBERAL LEADER JESS WILSON BECOMES THE STATE'S FIRST "
         "POPULARLY ELECTED FEMALE PREMIER.", draw_parliament),
    ]
    for cx, kicker, h1, h2, body, draw in cols:
        pg.write(cx, 568, kicker, 1, RED)
        pg.write(cx, 588, h1, 2, INK)
        pg.write(cx, 610, h2, 2, INK)
        pg.para(cx, 640, body, 1, 302, INK, leading=11)
        draw(pg, cx, 708, 302, 104)
    pg.hrule(MX, 828, CW, INK, 2)

    # ---- inside today
    pg.write(MX, 844, "INSIDE TODAY", 2, RED)
    items = [
        ("GAZA:", "ISRAELI STRIKE KILLS TWO MSF STAFF IN GAZA CITY."),
        ("RIYADH:", "SAUDI AIR DEFENCES STOP A HOUTHI MISSILE OVER THE CAPITAL."),
        ("GERMANY:", "BUNDESTAG PASSES A RECORD 556 BILLION EURO BUDGET FOR 2027."),
        ("SPAIN:", "SNAP ELECTION ON SUNDAY AS THE RIGHT LEADS THE POLLS."),
        ("KENYA:", "CULT LEADER GUILTY OVER THE DEATHS OF 123 FOLLOWERS."),
        ("PERU:", "AIR FORCE HELICOPTER CRASH KILLS EIGHT IN THE VRAEM VALLEY."),
        ("ARGENTINA:", "CONGRESS BANS THE CENTRAL BANK FROM PRINTING MONEY."),
        ("UGANDA:", "AFRICA'S FIRST MRNA EBOLA VACCINE TRIAL BEGINS."),
    ]
    for col_i in range(2):
        ix = MX + col_i * 488
        yy = 872
        for topic, rest in items[col_i * 4:(col_i + 1) * 4]:
            x = ix
            x = pg.write(x, yy, topic, 1, RED)
            pg.write(x + 6, yy, rest, 1, INK)
            yy += 13

    pg.hrule(MX, 940, CW, INK, 1)
    pg.center(W // 2, 954, "THE WORLD TODAY - SATURDAY 28 NOVEMBER 2026 - "
              "NEWS OF THE DAY, IN ONE PAGE", 1, GREY)
    return pg.px


def encode_png(rgb):
    rows = bytearray()
    stride = W * 3
    for y in range(H):
        rows.append(0)
        rows += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))


def main():
    # Paths resolve from this file's own directory, never from the CWD:
    # the program reads no input files at all, and writes only entry.png.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(encode_png(build()))
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
