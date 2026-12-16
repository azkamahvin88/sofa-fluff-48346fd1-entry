#!/usr/bin/env python3
"""Whistling Throne - code-drawn editorial cartoon, deterministic, no network.

A huge golden retriever sits proudly in the crater of a torn teal sofa
cushion, chin up, eyes squeezed shut, whistling innocently while fluff
sticks to its nose and ear, one paw shoves the torn flap behind it, and a
paw-print trail in the foreground fluff tells the real story. No text.
Drawn with PIL shapes at 2048 supersample, downscaled to 1024x1024.
"""
import math
import os
import random

from PIL import Image, ImageDraw

S = 2  # supersample factor; all coordinates authored in 1024 space
W = 1024

# palette: teal sofa / mustard wall / cream fluff / golden dog
WALL = (232, 176, 62)
WALL_D = (214, 154, 44)
FLOOR = (146, 92, 48)
FLOOR_D = (122, 74, 38)
TEAL = (18, 122, 128)
TEAL_D = (10, 88, 96)
TEAL_L = (38, 156, 160)
HOLE = (6, 52, 58)
CREAM = (252, 244, 220)
CREAM_D = (238, 222, 184)
GOLD = (238, 168, 64)
GOLD_D = (204, 128, 38)
GOLD_L = (250, 198, 110)
CHEST = (252, 226, 170)
INK = (58, 36, 22)
NOSE = (44, 30, 28)
PINK = (240, 130, 130)


def sc(box):
    return [v * S for v in box]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, W * S), WALL)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, box, fill, outline=None, width=1):
        self.d.ellipse(sc(box), fill=fill,
                       outline=outline, width=width * S if outline else 1)

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def rrect(self, box, rad, fill, outline=None, width=1):
        self.d.rounded_rectangle(sc(box), radius=rad * S, fill=fill,
                                 outline=outline,
                                 width=width * S if outline else 1)

    def poly(self, pts, fill, outline=None, width=1):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=width * S, joint="curve")

    def line(self, pts, fill, width=4):
        p = [(x * S, y * S) for x, y in pts]
        self.d.line(p, fill=fill, width=width * S, joint="curve")
        for x, y in (p[0], p[-1]):
            r = width * S / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, box, start, end, fill, width=6):
        self.d.arc(sc(box), start, end, fill=fill, width=width * S)

    def blob(self, cx, cy, r, fill, rng, squash=0.78):
        """A fluff cloud: union of overlapping circles, seeded."""
        for _ in range(9):
            a = rng.uniform(0, math.tau)
            dist = rng.uniform(0, r * 0.55)
            rr = r * rng.uniform(0.42, 0.68)
            x = cx + math.cos(a) * dist
            y = cy + math.sin(a) * dist * squash
            self.ellipse([x - rr, y - rr * squash, x + rr, y + rr * squash], fill)
        self.ellipse([cx - r * 0.72, cy - r * 0.72 * squash,
                      cx + r * 0.72, cy + r * 0.72 * squash], fill)

    def jagged(self, cx, cy, rx, ry, teeth, fill, rng, outline=None, width=3):
        pts = []
        for i in range(teeth * 2):
            a = i / (teeth * 2) * math.tau
            k = 1.0 if i % 2 == 0 else rng.uniform(0.68, 0.85)
            pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
        self.poly(pts, fill, outline, width)


def paw_print(c, cx, cy, size, angle, fill):
    """One paw print: main pad + four toes, rotated by angle (degrees)."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)

    def rot(dx, dy):
        return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca

    px, py = rot(0, size * 0.25)
    c.ellipse([px - size * 0.52, py - size * 0.42,
               px + size * 0.52, py + size * 0.42], fill)
    for dx, dy, r in ((-0.62, -0.38, 0.24), (-0.22, -0.62, 0.27),
                      (0.22, -0.62, 0.27), (0.62, -0.38, 0.24)):
        tx, ty = rot(dx * size, dy * size)
        c.circle(tx, ty, r * size, fill)


def draw():
    rng = random.Random(48346)
    c = Canvas()
    d = c.d

    # ---- room: mustard wall, picture-frame rectangles, wooden floor ----
    c.rrect([-20, 700, 1044, 1044], 0, FLOOR)
    for x in range(-40, 1080, 150):
        c.line([(x, 716), (x - 90, 1024)], FLOOR_D, 5)
    c.line([(0, 712), (1024, 712)], FLOOR_D, 8)
    # faint wall panels so the mustard is not flat
    for x in (60, 830):
        c.rrect([x, 70, x + 140, 300], 10, None, WALL_D, 7)
    # rug under the sofa
    c.ellipse([60, 800, 964, 1010], (168, 62, 52))
    c.ellipse([110, 822, 914, 992], (188, 82, 66))

    # ---- sofa back: big teal slab behind everything ----
    c.rrect([96, 250, 928, 760], 90, TEAL_D)
    c.rrect([126, 278, 898, 740], 76, TEAL)
    # back cushion seams
    c.line([(512, 300), (512, 560)], TEAL_D, 7)
    for x in (250, 774):
        c.circle(x, 420, 13, TEAL_D)

    # radial frozen fluff burst behind the dog (short thick rays)
    for i in range(12):
        a = math.radians(-165 + i * 15)
        x1, y1 = 512 + math.cos(a) * 332, 520 + math.sin(a) * 295
        x2, y2 = 512 + math.cos(a) * 368, 520 + math.sin(a) * 326
        if y2 > 150:
            c.line([(x1, y1), (x2, y2)], (255, 236, 180, 190), 13)

    # ---- crater: torn dark hole the dog sits in, wide enough to read ----
    c.jagged(512, 688, 372, 168, 15, HOLE, rng)
    c.jagged(512, 680, 336, 142, 15, (10, 68, 74), rng)
    # stuffing bursting out of the tear, both sides of the dog
    for cx, cy, r in ((196, 640, 62), (238, 724, 56), (828, 640, 62),
                      (786, 724, 56), (300, 586, 44), (724, 586, 44)):
        c.blob(cx, cy, r, CREAM, rng)

    # ---- cushion halves splayed like open doors, stuffing spilling ----
    # left half, swung forward and down
    c.poly([(86, 612), (316, 664), (272, 862), (72, 822)], TEAL, TEAL_D, 6)
    c.poly([(116, 640), (298, 684), (262, 832), (104, 796)], TEAL_L)
    for cx, cy in ((306, 690), (292, 762), (282, 828)):
        c.blob(cx, cy, 42, CREAM, rng)
    # right half
    c.poly([(938, 612), (708, 664), (752, 862), (952, 822)], TEAL, TEAL_D, 6)
    c.poly([(908, 640), (726, 684), (762, 832), (920, 796)], TEAL_L)
    for cx, cy in ((718, 690), (732, 762), (742, 828)):
        c.blob(cx, cy, 42, CREAM, rng)
    # sofa arms peeking at the far edges
    c.rrect([38, 520, 150, 820], 48, TEAL_D)
    c.rrect([874, 520, 986, 820], 48, TEAL_D)
    c.rrect([58, 542, 132, 800], 38, TEAL)
    c.rrect([892, 542, 966, 800], 38, TEAL)

    # airborne fluff puffs around the burst
    for cx, cy, r in ((168, 330, 44), (856, 320, 48), (120, 470, 36),
                      (905, 465, 38), (255, 215, 34), (775, 205, 36),
                      (512, 128, 30), (350, 150, 26), (680, 148, 26)):
        c.blob(cx, cy, r, CREAM, rng)
        c.blob(cx - r * 0.18, cy + r * 0.22, r * 0.62, CREAM_D, rng)

    # ================= THE DOG (huge, front-center) =================
    # tail wagging out on the left, feathered tip, arcs flinging fluff
    c.poly([(330, 760), (196, 716), (108, 622), (142, 584),
            (248, 656), (356, 692)], GOLD_D)
    c.blob(126, 602, 46, GOLD_L, rng)
    c.blob(104, 648, 34, GOLD_L, rng)
    for r in (70, 106):
        c.arc([128 - r, 612 - r, 128 + r, 612 + r], 168, 252, GOLD_D, 8)
    c.blob(66, 508, 24, CREAM, rng)

    # haunches spread wide, sitting proud in the crater
    c.ellipse([268, 640, 520, 900], GOLD)
    c.ellipse([504, 640, 756, 900], GOLD)
    c.ellipse([300, 700, 470, 884], GOLD_L)
    c.ellipse([554, 700, 724, 884], GOLD_L)
    # hind paws poking forward out of the fluff
    for cx in (330, 694):
        c.ellipse([cx - 66, 838, cx + 66, 912], GOLD_L, GOLD_D, 5)
        for dx in (-34, 0, 34):
            c.line([(cx + dx, 856), (cx + dx, 890)], GOLD_D, 6)

    # torso: tall chest-out trapezoid
    c.poly([(392, 470), (632, 470), (700, 860), (324, 860)], GOLD)
    c.ellipse([380, 430, 644, 620], GOLD)
    # cream chest bib
    c.poly([(452, 500), (572, 500), (612, 850), (412, 850)], CHEST)
    c.ellipse([442, 470, 582, 640], CHEST)
    # chest fur zigzags
    for i, y in enumerate(range(600, 830, 46)):
        c.poly([(470, y), (512, y + 34), (554, y), (554, y + 16),
                (512, y + 48), (470, y + 16)], GOLD_L)

    # left front leg planted straight down, paw in the fluff
    c.rrect([404, 640, 478, 872], 34, GOLD, GOLD_D, 5)
    c.ellipse([388, 838, 496, 912], GOLD_L, GOLD_D, 5)
    for dx in (-30, 2, 34):
        c.line([(442 + dx, 858), (442 + dx, 892)], GOLD_D, 6)

    # right front leg reaching sideways, paw shoving the torn flap behind
    # the torn teal flap being hidden, in front of the cushion half
    c.poly([(736, 688), (896, 648), (912, 846), (748, 856)], TEAL, TEAL_D, 6)
    c.poly([(760, 712), (874, 680), (886, 822), (770, 828)], TEAL_L)
    for cx, cy in ((748, 736), (754, 804)):
        c.blob(cx, cy, 36, CREAM, rng)
    c.poly([(584, 648), (644, 624), (772, 688), (750, 754), (612, 722)], GOLD,
           GOLD_D, 5)
    # paw pressed flat on top of the flap, casual as anything
    c.ellipse([712, 664, 822, 744], GOLD_L, GOLD_D, 5)
    for dx in (-28, 2, 32):
        c.line([(767 + dx, 686), (767 + dx, 720)], GOLD_D, 6)

    # ---- head: big, chin up, turned slightly away (to viewer left) ----
    hx, hy = 496, 322
    # ears: long darker floppy, flung out a little
    c.poly([(hx - 128, hy - 96), (hx - 218, hy - 30), (hx - 196, hy + 168),
            (hx - 118, hy + 196), (hx - 92, hy + 30)], GOLD_D)
    c.poly([(hx + 128, hy - 96), (hx + 222, hy - 22), (hx + 204, hy + 176),
            (hx + 122, hy + 200), (hx + 94, hy + 30)], GOLD_D)
    c.poly([(hx - 140, hy - 40), (hx - 188, hy + 10), (hx - 172, hy + 140),
            (hx - 124, hy + 150)], (178, 104, 30))
    c.poly([(hx + 142, hy - 36), (hx + 192, hy + 16), (hx + 178, hy + 146),
            (hx + 128, hy + 152)], (178, 104, 30))
    # skull
    c.ellipse([hx - 168, hy - 168, hx + 168, hy + 158], GOLD)
    c.ellipse([hx - 150, hy - 158, hx + 120, hy + 60], GOLD_L)
    # forehead tuft
    c.jagged(hx - 10, hy - 158, 74, 34, 7, GOLD_L, rng)
    # cheeks
    c.circle(hx - 104, hy + 84, 62, GOLD_L)
    c.circle(hx + 108, hy + 84, 62, GOLD_L)
    c.circle(hx - 118, hy + 66, 30, (246, 176, 120))
    c.circle(hx + 122, hy + 66, 30, (246, 176, 120))

    # muzzle shifted left = head turned away, whistling
    mx, my = hx - 42, hy + 92
    c.ellipse([mx - 104, my - 62, mx + 104, my + 82], CHEST)
    c.ellipse([mx - 88, my - 54, mx + 70, my + 30], (255, 238, 196))
    # nose
    c.ellipse([mx - 46, my - 66, mx + 46, my - 6], NOSE)
    c.ellipse([mx - 30, my - 58, mx + 2, my - 34], (110, 88, 84))
    # INCRIMINATING fluff stuck on the nose
    c.blob(mx + 44, my - 52, 30, CREAM, rng)
    c.blob(mx + 58, my - 30, 20, CREAM, rng)
    # philtrum + puckered whistling mouth (small o, off to the side)
    c.line([(mx - 4, my - 6), (mx - 10, my + 26)], INK, 7)
    c.circle(mx - 34, my + 44, 21, (120, 52, 48), INK, 6)
    c.circle(mx - 34, my + 44, 9, (66, 26, 26))
    # blissful grin crease sweeping from the pucker
    c.arc([mx - 6, my + 6, mx + 118, my + 96], 8, 96, INK, 8)
    c.arc([mx - 118, my + 2, mx - 44, my + 76], 96, 168, INK, 7)
    # tongue tip peeking, smug
    c.ellipse([mx + 34, my + 52, mx + 84, my + 92], PINK, INK, 5)
    c.line([(mx + 59, my + 60), (mx + 59, my + 84)], (214, 96, 104), 5)

    # eyes squeezed shut in bliss: fat happy arcs + raised brows
    for ex in (hx - 86, hx + 78):
        c.arc([ex - 46, hy - 52, ex + 46, hy + 34], 12, 168, INK, 13)
        c.arc([ex - 44, hy - 104, ex + 44, hy - 40], 196, 344, GOLD_D, 11)
    # crow's-feet of pure innocence
    for sx, sgn in ((hx - 140, -1), (hx + 132, 1)):
        c.line([(sx, hy - 18), (sx + 26 * sgn, hy - 30)], INK, 6)
        c.line([(sx, hy + 2), (sx + 28 * sgn, hy + 2)], INK, 6)

    # fluff stuck on the right ear, too
    c.blob(hx + 186, hy + 96, 34, CREAM, rng)
    c.blob(hx + 160, hy + 140, 24, CREAM, rng)
    c.blob(hx - 176, hy - 66, 22, CREAM, rng)

    # whistle puffs drifting from the pucker: solid little breath clouds
    for cx, cy, r in ((mx - 112, my + 36, 15), (mx - 158, my + 10, 20),
                      (mx - 214, my - 24, 26)):
        c.blob(cx, cy, r, (255, 248, 226), rng)

    # ---- foreground fluff sea + paw-print trail of evidence ----
    for cx, cy, r in ((150, 880, 92), (330, 922, 104), (540, 936, 112),
                      (750, 922, 104), (900, 876, 92), (240, 842, 70),
                      (800, 842, 72), (512, 884, 96)):
        c.blob(cx, cy, r, CREAM_D, rng)
    for cx, cy, r in ((170, 862, 78), (352, 900, 90), (556, 914, 96),
                      (742, 900, 88), (884, 856, 76), (452, 866, 74),
                      (648, 862, 72)):
        c.blob(cx, cy, r, CREAM, rng)
    # paws peeking out of the fluff sea: planted front paw + hind paw
    c.ellipse([388, 842, 498, 918], GOLD_L, GOLD_D, 5)
    for dx in (-30, 2, 34):
        c.line([(443 + dx, 864), (443 + dx, 898)], GOLD_D, 6)
    c.ellipse([256, 856, 368, 926], GOLD_L, GOLD_D, 5)
    for dx in (-30, 2, 34):
        c.line([(312 + dx, 876), (312 + dx, 906)], GOLD_D, 6)
    # prints marching from bottom-left straight to the culprit
    trail = [(128, 968, 40, 28), (232, 928, 42, 18), (322, 972, 44, 30),
             (420, 930, 46, 14), (512, 966, 48, 24)]
    for cx, cy, size, ang in trail:
        paw_print(c, cx, cy, size, ang, (224, 198, 150))
    # a few loose feathers of fluff in the air, foreground
    for cx, cy, r in ((96, 640, 26), (932, 610, 24), (210, 760, 22),
                      (828, 782, 20), (512, 66, 24)):
        c.blob(cx, cy, r, CREAM, rng)

    return c.img.resize((W, W), Image.LANCZOS)


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = draw()
    img.save(os.path.join(out_dir, "entry.png"), "PNG", optimize=True)


if __name__ == "__main__":
    main()
