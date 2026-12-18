#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

One original, caption-free 1024x1024 cartoon PNG, standard library only.
A frantic little alarm clock rings, shouts through a megaphone and sweats
while a huge orange cat sleeps blissfully through all of it, one paw
draped over its ear.  Drawn at 2x with a scanline rasteriser and
box-downsampled; two runs write byte-identical output.
"""
import math
import os
import struct
import sys
import zlib

S = 2
W = 1024 * S

INK = (43, 32, 48)
WALL_T = (38, 44, 92)
WALL_B = (74, 62, 128)
FLOOR = (92, 58, 74)
FLOOR_D = (72, 42, 60)
MOON = (255, 238, 178)
STAR = (255, 246, 205)
CUSHION = (38, 150, 148)
CUSHION_D = (26, 112, 116)
CUSHION_L = (92, 196, 188)
CAT = (244, 140, 52)
CAT_D = (206, 96, 32)
CAT_L = (252, 176, 96)
CREAM = (255, 238, 210)
PINK = (248, 150, 150)
RED = (232, 64, 72)
RED_D = (178, 38, 54)
FACE = (255, 250, 234)
GOLD = (250, 190, 64)
STEEL = (188, 200, 214)
STEEL_D = (128, 142, 162)
WHITE = (255, 255, 255)
SWEAT = (128, 216, 248)
TEAL = (44, 178, 190)


class Canvas:
    def __init__(self):
        self.rows = [bytearray(W * 3) for _ in range(W)]

    def span(self, y, x0, x1, c):
        if y < 0 or y >= W:
            return
        x0 = max(0, int(x0))
        x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        self.rows[y][x0 * 3:(x1 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, c):
        for yy in range(int(y * S), int((y + h) * S)):
            self.span(yy, x * S, (x + w) * S - 1, c)

    def ellipse(self, cx, cy, rx, ry, c, rot=0.0):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        if rot == 0.0:
            for yy in range(int(cy - ry), int(cy + ry) + 1):
                t = (yy - cy) / ry
                if abs(t) > 1:
                    continue
                dx = rx * math.sqrt(1 - t * t)
                self.span(yy, cx - dx, cx + dx, c)
            return
        ca, sa = math.cos(rot), math.sin(rot)
        ey = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2)
        a = (ca / rx) ** 2 + (sa / ry) ** 2
        for yy in range(int(cy - ey), int(cy + ey) + 1):
            dy = yy - cy
            b = 2 * dy * ca * sa * (1 / rx ** 2 - 1 / ry ** 2)
            cc = dy * dy * ((sa / rx) ** 2 + (ca / ry) ** 2) - 1
            disc = b * b - 4 * a * cc
            if disc < 0:
                continue
            sq = math.sqrt(disc)
            self.span(yy, cx + (-b - sq) / (2 * a), cx + (-b + sq) / (2 * a), c)

    def poly(self, pts, c):
        p = [(x * S, y * S) for x, y in pts]
        ys = [q[1] for q in p]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(p)):
                x0, y0 = p[i]
                x1, y1 = p[(i + 1) % len(p)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, xs[i], xs[i + 1], c)

    def rrect(self, x, y, w, h, r, c):
        pts = []
        for cx, cy, a0 in ((x + r, y + r, 180), (x + w - r, y + r, 270),
                           (x + w - r, y + h - r, 0), (x + r, y + h - r, 90)):
            for a in range(a0, a0 + 91, 10):
                pts.append((cx + r * math.cos(math.radians(a)),
                            cy + r * math.sin(math.radians(a))))
        self.poly(pts, c)

    def line(self, p0, p1, width, c):
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        steps = max(2, int(dist / max(2.0, width / 3)))
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(p0[0] + (p1[0] - p0[0]) * t,
                         p0[1] + (p1[1] - p0[1]) * t,
                         width / 2, width / 2, c)

    def arc(self, cx, cy, rx, ry, a0, a1, width, c):
        steps = max(8, int(abs(a1 - a0) / 3))
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev, pt, width, c)
            prev = pt

    def outline_poly(self, pts, width, c):
        for i in range(len(pts)):
            self.line(pts[i], pts[(i + 1) % len(pts)], width, c)


def oe(cv, cx, cy, rx, ry, c, rot=0.0, w=6):
    cv.ellipse(cx, cy, rx + w, ry + w, INK, rot)
    cv.ellipse(cx, cy, rx, ry, c, rot)


def sparkle(cv, cx, cy, r, c):
    cv.poly([(cx, cy - r), (cx + r * .2, cy - r * .2), (cx + r, cy),
             (cx + r * .2, cy + r * .2), (cx, cy + r),
             (cx - r * .2, cy + r * .2), (cx - r, cy),
             (cx - r * .2, cy - r * .2)], c)


def drop(cv, cx, cy, r, c):
    pts = []
    for i in range(25):
        t = 2 * math.pi * i / 24
        x = math.sin(t)
        y = -math.cos(t) - 0.55 * math.cos(t) ** 3
        pts.append((cx + x * r * 0.72, cy + y * r * 0.72))
    cv.poly(pts, INK)
    pts = [(cx + (x - cx) * 0.82, cy + (y - cy) * 0.82) for x, y in pts]
    cv.poly(pts, c)
    cv.ellipse(cx - r * 0.22, cy + r * 0.18, r * 0.16, r * 0.26, WHITE)


def draw():
    cv = Canvas()
    # Night wall gradient and floor.
    for y in range(1024):
        t = y / 1023
        c = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t) for i in range(3))
        cv.rect(0, y, 1024, 1, c)
    cv.rect(0, 800, 1024, 224, FLOOR)
    cv.rect(0, 800, 1024, 12, FLOOR_D)
    for x in range(-80, 1100, 150):
        cv.line((x, 1024), (x + 90, 812), 5, FLOOR_D)
    # Window with moon and stars, upper right.
    cv.rrect(742, 56, 226, 252, 26, INK)
    cv.rrect(756, 70, 198, 224, 18, (24, 30, 74))
    cv.ellipse(888, 140, 44, 44, MOON)
    cv.ellipse(868, 126, 40, 40, (24, 30, 74))
    for sx, sy, sr in ((796, 112, 10), (822, 196, 8), (918, 232, 9),
                       (786, 258, 7), (858, 262, 6)):
        sparkle(cv, sx, sy, sr, STAR)
    cv.rect(848, 70, 10, 224, INK)
    cv.rect(756, 176, 198, 10, INK)
    # Scattered wall stars.
    for sx, sy, sr in ((96, 96, 12), (210, 160, 8), (420, 84, 10),
                       (560, 140, 7), (660, 70, 9), (120, 300, 7)):
        sparkle(cv, sx, sy, sr, (150, 150, 210))
    # Rug.
    oe(cv, 560, 902, 452, 96, (128, 72, 110), w=6)
    cv.ellipse(560, 902, 392, 74, (156, 92, 132))
    cv.ellipse(560, 902, 318, 54, (128, 72, 110))

    # ---- The cat: huge, curled, utterly asleep on a cushion. ----
    # Cushion.
    oe(cv, 652, 792, 330, 118, CUSHION, w=7)
    cv.ellipse(652, 762, 300, 92, CUSHION_L)
    cv.ellipse(652, 782, 316, 96, CUSHION)
    for a in range(15, 166, 25):
        x = 652 + 292 * math.cos(math.radians(a))
        y = 792 + 96 * math.sin(math.radians(a))
        cv.line((652, 792), (x, y), 5, CUSHION_D)
    cv.ellipse(652, 792, 26, 16, CUSHION_D)
    # Body: one big curled loaf, low and to the right.
    oe(cv, 700, 672, 262, 164, CAT, rot=-0.05, w=7)
    cv.ellipse(748, 706, 182, 108, CAT_L, rot=-0.05)
    cv.ellipse(772, 730, 102, 58, CREAM, rot=-0.05)
    # Back stripes.
    for x, y, ln in ((640, 532, 54), (726, 518, 62), (812, 532, 56),
                     (882, 572, 46)):
        cv.line((x, y), (x + 14, y + ln), 17, CAT_D)
    # Tail wrapping around the front of the body, striped, tip flicking up.
    cv.arc(700, 672, 246, 150, 24, 158, 58, INK)
    cv.arc(700, 672, 246, 150, 24, 158, 44, CAT)
    for a in (44, 72, 100, 128):
        x = 700 + 246 * math.cos(math.radians(a))
        y = 672 + 150 * math.sin(math.radians(a))
        cv.line((x - 8, y - 22), (x + 8, y + 22), 15, CAT_D)
    oe(cv, 934, 742, 40, 34, CAT_L, rot=0.5, w=6)
    # Hind paw poking out over the belly, toes up.
    oe(cv, 872, 668, 64, 42, CAT, rot=-0.35, w=6)
    for dx in (-30, -4, 22):
        cv.line((872 + dx, 638), (876 + dx, 664), 7, CAT_D)
    cv.ellipse(886, 662, 24, 16, PINK, rot=-0.35)
    # Head propped high on the body, clear of the megaphone blast.
    # Ears first (behind head).
    for pts in ([(414, 416), (430, 306), (512, 382)],
                [(534, 376), (616, 300), (636, 410)]):
        cv.poly(pts, INK)
        inner = [(x + (520 - x) * 0.16, y + (448 - y) * 0.16) for x, y in pts]
        cv.poly(inner, CAT)
        inner2 = [(x + (520 - x) * 0.36, y + (448 - y) * 0.36) for x, y in pts]
        cv.poly(inner2, PINK)
    oe(cv, 522, 486, 134, 118, CAT, w=7)
    cv.ellipse(522, 530, 92, 68, CAT_L)
    cv.ellipse(522, 550, 62, 44, CREAM)
    # Forehead stripes.
    for x in (482, 522, 562):
        cv.line((x, 384), (x, 430), 14, CAT_D)
    # Cheek stripes.
    for sx, sy in ((402, 494), (406, 528), (642, 494), (638, 528)):
        sgn = -1 if sx < 522 else 1
        cv.line((sx, sy), (sx + sgn * 36, sy + 6), 11, CAT_D)
    # Closed, blissful eyes: downward-curving arcs.
    cv.arc(468, 474, 29, 21, 15, 165, 10, INK)
    cv.arc(576, 474, 29, 21, 15, 165, 10, INK)
    # Nose and contented mouth.
    cv.poly([(506, 518), (538, 518), (522, 536)], INK)
    cv.poly([(510, 521), (534, 521), (522, 533)], PINK)
    cv.arc(504, 536, 19, 14, 10, 150, 7, INK)
    cv.arc(542, 536, 19, 14, 30, 170, 7, INK)
    # Short whiskers, drooping with sleep.
    for y0, y1 in ((510, 502), (526, 532)):
        cv.line((436, y0), (376, y1), 5, INK)
        cv.line((608, y0), (668, y1), 5, INK)
    # Blush.
    cv.ellipse(440, 544, 25, 14, PINK)
    cv.ellipse(604, 544, 25, 14, PINK)
    # Front paw clamped over the far ear: heard it, not listening.
    cv.line((648, 640), (622, 452), 54, INK)
    cv.line((648, 640), (622, 452), 41, CAT)
    oe(cv, 620, 434, 42, 36, CAT, rot=0.35, w=6)
    for dx in (-20, 0, 20):
        cv.line((620 + dx, 412), (624 + dx, 434), 6, CAT_D)
    # Sleep bubble at the chin.
    cv.ellipse(522, 592, 16, 16, INK)
    cv.ellipse(522, 592, 12, 12, (196, 232, 252))
    cv.ellipse(517, 587, 4, 4, WHITE)
    # Dream crescent: outer arc minus a shifted inner arc, as one polygon.
    cres = []
    for i in range(21):
        a = math.radians(-115 + 230 * i / 20)
        cres.append((748 + 34 * math.cos(a), 322 + 38 * math.sin(a)))
    for i in range(20, -1, -1):
        a = math.radians(-115 + 230 * i / 20)
        cres.append((736 + 30 * math.cos(a), 322 + 34 * math.sin(a)))
    cv.poly(cres, MOON)
    sparkle(cv, 812, 382, 14, STAR)
    sparkle(cv, 704, 398, 10, STAR)
    sparkle(cv, 850, 296, 10, STAR)

    # ---- The alarm clock: small, frantic, trying everything. ----
    # Vibration arcs around the bells.
    for r in (52, 84):
        cv.arc(150, 330, r, r, 150, 300, 9, GOLD)
        cv.arc(392, 330, r, r, 240, 30, 9, GOLD)
    # Legs and stomping shoes.
    cv.line((206, 742), (176, 826), 26, INK)
    cv.line((336, 742), (372, 800), 26, INK)
    oe(cv, 162, 838, 52, 26, RED_D, rot=-0.08, w=6)
    oe(cv, 392, 812, 52, 26, RED_D, rot=0.28, w=6)
    cv.ellipse(150, 830, 34, 14, RED, rot=-0.08)
    cv.ellipse(380, 804, 34, 14, RED, rot=0.28)
    # Left arm banging a cymbal lid overhead.
    cv.line((142, 612), (72, 478), 34, INK)
    cv.line((142, 612), (72, 478), 22, RED_D)
    oe(cv, 78, 442, 76, 30, GOLD, rot=-0.5, w=6)
    cv.ellipse(78, 436, 52, 18, (255, 220, 120), rot=-0.5)
    cv.ellipse(78, 442, 15, 11, RED_D, rot=-0.5)
    for a in (190, 230, 270):
        x = 78 + 104 * math.cos(math.radians(a))
        y = 442 + 104 * math.sin(math.radians(a))
        sparkle(cv, x, y, 12, GOLD)
    # Bells and hammer.
    cv.line((196, 452), (156, 372), 22, INK)
    cv.line((346, 452), (386, 372), 22, INK)
    oe(cv, 148, 338, 84, 56, RED, rot=-0.62, w=7)
    oe(cv, 394, 338, 84, 56, RED, rot=0.62, w=7)
    cv.ellipse(126, 320, 44, 24, (255, 140, 140), rot=-0.62)
    cv.ellipse(416, 320, 44, 24, (255, 140, 140), rot=0.62)
    cv.line((271, 428), (271, 356), 18, INK)
    oe(cv, 271, 342, 30, 30, GOLD, w=6)
    # Body: red rim, cream face.
    oe(cv, 271, 596, 168, 168, RED, w=8)
    cv.ellipse(271, 596, 146, 146, FACE)
    cv.arc(271, 596, 146, 146, 200, 320, 10, (255, 170, 160))
    # Tick marks (no numerals: the picture carries no text).
    for k in range(12):
        a = math.radians(k * 30)
        r0 = 118 if k % 3 == 0 else 128
        cv.line((271 + r0 * math.cos(a), 596 + r0 * math.sin(a)),
                (271 + 140 * math.cos(a), 596 + 140 * math.sin(a)),
                9 if k % 3 == 0 else 6, INK)
    # Strained squeezed-shut eyes above the hands: > < effort.
    cv.line((192, 526), (230, 544), 11, INK)
    cv.line((192, 562), (230, 544), 11, INK)
    cv.line((350, 526), (312, 544), 11, INK)
    cv.line((350, 562), (312, 544), 11, INK)
    # Hands pointing at seven-ish, centre pin.
    cv.line((271, 596), (271, 500), 15, INK)
    cv.line((271, 596), (198, 662), 19, INK)
    oe(cv, 271, 596, 17, 17, RED, w=5)
    # Wide-open shouting mouth.
    oe(cv, 271, 682, 40, 34, (120, 32, 44), w=6)
    cv.ellipse(271, 700, 26, 15, PINK)
    cv.rect(243, 652, 56, 13, WHITE)
    # Cheeks puffed with effort.
    cv.ellipse(178, 640, 24, 15, PINK)
    cv.ellipse(364, 640, 24, 15, PINK)
    # Sweat flying off.
    drop(cv, 108, 520, 26, SWEAT)
    drop(cv, 84, 652, 20, SWEAT)
    drop(cv, 402, 612, 18, SWEAT)
    # Right arm holding a megaphone aimed up at the cat's chin.
    cv.line((412, 648), (478, 634), 34, INK)
    cv.line((412, 648), (478, 634), 22, RED_D)
    cone = [(470, 612), (584, 556), (584, 686), (470, 656)]
    cv.poly(cone, INK)
    cone2 = [(478, 618), (576, 568), (576, 674), (478, 650)]
    cv.poly(cone2, TEAL)
    cv.poly([(478, 618), (526, 596), (526, 656), (478, 650)], (32, 140, 156))
    oe(cv, 580, 621, 19, 62, (32, 140, 156), w=6)
    cv.ellipse(580, 621, 10, 47, (18, 96, 110))
    oe(cv, 470, 634, 24, 24, WHITE, w=5)
    # Sound arcs blasting from megaphone to cat, bouncing off.
    for r, wdt in ((42, 11), (76, 11), (110, 10)):
        cv.arc(594, 621, r, r, -54, 54, wdt, GOLD)
    sparkle(cv, 700, 540, 15, GOLD)
    sparkle(cv, 716, 700, 13, GOLD)
    return cv


def encode_png(cv):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        r0, r1 = cv.rows[2 * y], cv.rows[2 * y + 1]
        for x in range(1024):
            i = 6 * x
            raw += bytes((
                (r0[i] + r0[i + 3] + r1[i] + r1[i + 3] + 2) // 4,
                (r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4] + 2) // 4,
                (r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5] + 2) // 4))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    data = encode_png(draw())
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(data)
    print(f"wrote {out} ({len(data)} bytes)")


if __name__ == "__main__":
    main()

# Design notes:
# The gag is scale and effort: a small clock doing absolutely
# everything -- twin bells ringing, a cymbal lid banged overhead,
# a megaphone at full blast, sweat flying, one foot stomping --
# against a cat three times its size that has not even opened an
# eye.  The cat's paw draped over its near ear is the punchline:
# it heard, and it has decided not to care.
# No text anywhere, per the brief: the clock face has tick marks
# but no numerals, and sleep is shown with a nose bubble and a
# drifting dream crescent rather than letters.
# The clock leans its whole performance toward the cat while the
# cat curls away into its cushion, so the eye travels from noise
# on the left to silence on the right and the joke lands in one
# glance, thumbnail included.
