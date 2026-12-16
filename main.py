#!/usr/bin/env python3
"""Sofa Fluff Denial — a program-drawn editorial cartoon.

A golden retriever sits proudly on a teal sofa, one paw raised in a solemn
oath of innocence, wearing a halo and a moustache made of cushion stuffing,
while the exploded cushion behind it is still erupting fluff.  No text:
the denial has to read at thumbnail size.

Rendered with Pillow at 2x and downscaled to exactly 1024x1024 so the
outlines stay smooth.  Writes entry.png into $MAKEFUN_OUTPUT_DIR
(default /output), which is where the grader looks for it.
"""

import math
import os
import random

from PIL import Image, ImageDraw

S = 2  # supersampling factor; final image is 1024x1024
W = 1024 * S

# Palette — warm room, teal sofa, golden dog, white stuffing.
INK = (74, 44, 28)
WALL = (246, 231, 200)
WALL_SHADE = (238, 216, 178)
FLOOR = (176, 118, 74)
FLOOR_DARK = (146, 94, 56)
RUG = (176, 72, 56)
RUG_EDGE = (43, 110, 102)
SOFA = (46, 125, 116)
SOFA_DARK = (32, 94, 88)
SOFA_LIGHT = (74, 152, 141)
CUSHION = (58, 140, 129)
GOLD = (232, 169, 78)
GOLD_DARK = (196, 123, 45)
GOLD_LIGHT = (246, 199, 116)
CREAM = (252, 238, 205)
FLUFF = (255, 252, 244)
FLUFF_SHADE = (233, 224, 205)
NOSE = (62, 40, 34)
PAD = (178, 96, 84)
BLUSH = (240, 160, 120)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W, W), WALL)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # -- primitives ------------------------------------------------------
    def ellipse(self, x0, y0, x1, y1, fill, outline=INK, width=5):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=sc(width) if outline else 1)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=INK, width=5):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                                 outline=outline,
                                 width=sc(width) if outline else 1)

    def poly(self, coords, fill, outline=INK, width=5):
        self.d.polygon(pts(coords), fill=fill)
        if outline:
            self.d.line(pts(coords + [coords[0]]), fill=outline,
                        width=sc(width), joint="curve")

    def line(self, coords, fill=INK, width=5):
        self.d.line(pts(coords), fill=fill, width=sc(width), joint="curve")

    def arc(self, x0, y0, x1, y1, start, end, fill=INK, width=5):
        self.d.arc(box(x0, y0, x1, y1), start, end, fill=fill, width=sc(width))

    def limb(self, coords, width, fill):
        """A thick outlined limb: dark pass underneath, colour pass on top."""
        self.line(coords, fill=INK, width=width + 10)
        for x, y in coords:
            r = (width + 10) / 2
            self.ellipse(x - r, y - r, x + r, y + r, INK, outline=None)
        self.line(coords, fill=fill, width=width)
        for x, y in coords:
            r = width / 2
            self.ellipse(x - r, y - r, x + r, y + r, fill, outline=None)

    def rotated_ellipse(self, cx, cy, rx, ry, angle, fill, outline=INK, width=5):
        pad = int(max(rx, ry) * S) + sc(12)
        layer = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse([pad - sc(rx), pad - sc(ry), pad + sc(rx), pad + sc(ry)],
                   fill=fill + (255,),
                   outline=(outline + (255,)) if outline else None,
                   width=sc(width) if outline else 1)
        layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
        self.img.paste(layer, (sc(cx) - pad, sc(cy) - pad), layer)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def puff(self, cx, cy, r, seed=0):
        """One cloud of cushion stuffing: overlapping lobes, soft outline."""
        rng = random.Random(seed)
        lobes = [(0, 0, 1.0)]
        for i in range(7):
            a = i * (2 * math.pi / 7) + rng.uniform(-0.25, 0.25)
            lobes.append((math.cos(a) * r * 0.62, math.sin(a) * r * 0.5,
                          rng.uniform(0.5, 0.72)))
        for dx, dy, k in lobes:  # outline pass
            rr = r * k
            self.ellipse(cx + dx - rr, cy + dy - rr * 0.82,
                         cx + dx + rr, cy + dy + rr * 0.82,
                         FLUFF, outline=FLUFF_SHADE, width=3)
        for dx, dy, k in lobes:  # fill pass hides the inner seams
            rr = r * k * 0.9
            self.ellipse(cx + dx - rr, cy + dy - rr * 0.82,
                         cx + dx + rr, cy + dy + rr * 0.82,
                         FLUFF, outline=None)
        # a couple of shaded curls so the fluff reads as stuffing, not snow
        self.arc(cx - r * 0.55, cy - r * 0.4, cx + r * 0.1, cy + r * 0.25,
                 200, 340, fill=FLUFF_SHADE, width=3)
        self.arc(cx + r * 0.05, cy - r * 0.15, cx + r * 0.65, cy + r * 0.45,
                 180, 320, fill=FLUFF_SHADE, width=3)


def draw_room(c):
    d = c.d
    d.rectangle(box(0, 0, 1024, 712), fill=WALL)
    # subtle wall panels
    for x in (330, 700):
        c.rrect(x, 60, x + 170, 300, 10, (242, 224, 188), outline=None)
    d.rectangle(box(0, 688, 1024, 716), fill=WALL_SHADE)  # skirting
    c.line([(0, 688), (1024, 688)], fill=INK, width=4)
    # floorboards in shallow perspective
    d.rectangle(box(0, 716, 1024, 1024), fill=FLOOR)
    for i, y in enumerate((760, 820, 895, 985)):
        c.line([(0, y), (1024, y)], fill=FLOOR_DARK, width=4)
    for x in (-200, 60, 320, 580, 840, 1100):
        c.line([(512 + (x - 512) * 0.55, 716), (x, 1024)],
               fill=FLOOR_DARK, width=4)
    # rug
    c.ellipse(70, 800, 954, 1010, RUG_EDGE, width=5)
    c.ellipse(110, 820, 914, 992, RUG, width=4)
    c.ellipse(180, 845, 844, 968, (190, 88, 66), outline=None)
    for x in range(230, 820, 74):
        c.ellipse(x, 892, x + 16, 908, (240, 205, 150), outline=None)


def draw_frame(c):
    """Crooked picture frame on the left wall — collateral damage."""
    # frame as a tilted quad, paw print inside
    outer = [(96, 118), (252, 92), (272, 252), (116, 282)]
    inner = [(118, 138), (238, 116), (254, 236), (134, 258)]
    c.poly(outer, (150, 96, 54), width=5)
    c.poly(inner, (250, 243, 222), width=4)
    # paw print, tilted with the frame
    c.rotated_ellipse(186, 205, 30, 24, 10, GOLD_DARK, outline=None)
    for cx, cy, r in ((148, 168, 11), (176, 152, 12), (206, 154, 12),
                      (230, 172, 11)):
        c.ellipse(cx - r, cy - r, cx + r, cy + r, GOLD_DARK, outline=None)


def draw_sofa(c):
    # backrest
    c.rrect(118, 318, 906, 648, 56, SOFA, width=6)
    c.rrect(150, 348, 874, 620, 44, SOFA_LIGHT, outline=None)
    # back cushions: left intact, right is the crime scene (drawn later)
    c.rrect(168, 372, 500, 618, 36, CUSHION, width=5)
    for cx, cy in ((250, 450), (420, 450), (250, 545), (420, 545)):
        c.ellipse(cx - 9, cy - 9, cx + 9, cy + 9, SOFA_DARK, outline=None)
    # seat cushions
    c.rrect(150, 606, 512, 736, 30, CUSHION, width=5)
    c.rrect(512, 606, 874, 736, 30, (64, 148, 137), width=5)
    # base + legs
    c.rrect(128, 716, 896, 796, 22, SOFA_DARK, width=6)
    for x in (176, 812):
        c.poly([(x, 792), (x + 36, 792), (x + 28, 842), (x + 8, 842)],
               (110, 70, 42), width=4)
    # armrests
    c.rrect(74, 478, 208, 778, 48, SOFA, width=6)
    c.rrect(816, 478, 950, 778, 48, SOFA, width=6)
    c.ellipse(88, 478, 196, 548, SOFA_LIGHT, outline=None)
    c.ellipse(830, 478, 938, 548, SOFA_LIGHT, outline=None)
    c.arc(88, 478, 196, 548, 180, 360, width=5)
    c.arc(830, 478, 938, 548, 180, 360, width=5)


def draw_explosion(c):
    """The burst cushion on the viewer's right, still erupting."""
    # torn cushion shell on the viewer's right, lighter than the sofa so
    # the crime scene reads even where the dog overlaps it
    c.poly([(648, 632), (664, 420), (770, 388), (878, 428), (896, 624),
            (780, 652), (700, 646)], (96, 172, 158), width=6)
    # burst seam: a wide jagged tear with stuffing spilling out of it
    tear = [(772, 404), (736, 462), (786, 482), (742, 544), (796, 564),
            (762, 640), (838, 612), (800, 548), (852, 518), (806, 456),
            (848, 424)]
    c.poly(tear, FLUFF, outline=FLUFF_SHADE, width=3)
    c.puff(796, 520, 44, seed=19)
    c.puff(776, 448, 36, seed=20)
    c.puff(806, 592, 38, seed=22)
    c.puff(762, 408, 30, seed=23)
    # ripped stitching along the seam edges
    for x, y in ((748, 436), (756, 508), (770, 588), (820, 468), (816, 548)):
        c.line([(x - 13, y), (x + 13, y + 9)], fill=SOFA_DARK, width=4)
    # stuffing volcano rising out of the tear, kept right of the halo
    for cx, cy, r, seed in ((798, 340, 66, 11), (868, 272, 74, 12),
                            (776, 238, 56, 13), (862, 170, 62, 14),
                            (922, 330, 50, 15), (796, 128, 44, 16)):
        c.puff(cx, cy, r, seed=seed)
    # irregular fabric scraps flying off, stitching still attached
    for coords in ([(902, 150), (948, 168), (930, 204), (896, 192)],
                   [(936, 428), (972, 452), (944, 484), (924, 458)]):
        c.poly(coords, SOFA, width=4)
        x0, y0 = coords[0]
        c.line([(x0 + 8, y0 + 10), (x0 + 30, y0 + 22)], fill=CREAM, width=3)


def draw_dog(c):
    # tail sweeping out to the left across the rug, fluffy tip, mid-wag —
    # the one part of the dog that has not learned to lie
    c.limb([(392, 742), (286, 792), (196, 762)], 46, GOLD)
    c.puff(182, 752, 36, seed=21)
    c.arc(120, 664, 252, 772, 200, 320, width=4)
    c.arc(96, 636, 262, 772, 205, 310, width=4)

    # haunches either side of the seat
    c.rotated_ellipse(352, 692, 96, 118, -18, GOLD, width=6)
    c.rotated_ellipse(656, 692, 96, 118, 18, GOLD, width=6)
    # hind paws planted proudly on the rug edge of the seat
    c.ellipse(272, 788, 420, 856, GOLD_LIGHT, width=6)
    c.ellipse(604, 788, 752, 856, GOLD_LIGHT, width=6)
    for x in (322, 362, 654, 694):
        c.line([(x, 806), (x, 838)], width=4)

    # body
    c.ellipse(340, 452, 684, 826, GOLD, width=6)
    c.ellipse(372, 486, 470, 760, GOLD_LIGHT, outline=None)
    # cream chest with a zigzag fur edge
    chest = [(512, 520)]
    for i in range(9):
        y = 560 + i * 34
        chest.append((512 - 96 + (18 if i % 2 else 0), y))
    chest.append((512, 806))
    for i in range(8, -1, -1):
        y = 560 + i * 34
        chest.append((512 + 96 - (18 if i % 2 else 0), y))
    c.poly(chest, CREAM, outline=None)

    # front leg planted straight down (viewer's left)
    c.limb([(438, 640), (432, 788)], 62, GOLD)
    c.ellipse(384, 782, 484, 850, GOLD_LIGHT, width=6)
    for x in (416, 448):
        c.line([(x, 800), (x, 832)], width=4)

    # raised oath paw (viewer's right): elbow bent, pad to the viewer
    c.limb([(612, 580), (712, 648), (748, 520)], 58, GOLD)
    c.rotated_ellipse(752, 462, 56, 68, -12, GOLD_LIGHT, width=6)
    # paw pad + toe beans
    c.rotated_ellipse(752, 484, 26, 20, -12, PAD, outline=None)
    for cx, cy in ((714, 438), (744, 424), (776, 430), (796, 456)):
        c.ellipse(cx - 13, cy - 16, cx + 13, cy + 16, PAD, outline=None)

    # ears behind the head
    c.rotated_ellipse(350, 412, 60, 142, 14, GOLD_DARK, width=6)
    c.rotated_ellipse(674, 412, 60, 142, -14, GOLD_DARK, width=6)
    c.rotated_ellipse(356, 436, 32, 98, 14, (170, 102, 38), outline=None)
    c.rotated_ellipse(668, 436, 32, 98, -14, (170, 102, 38), outline=None)

    # head
    c.ellipse(340, 214, 684, 540, GOLD, width=6)
    c.ellipse(376, 244, 520, 420, GOLD_LIGHT, outline=None)
    # cheek fluff tufts
    for cx, cy, seed in ((356, 486, 31), (668, 486, 32)):
        c.puff(cx, cy, 30, seed=seed)

    # muzzle
    c.ellipse(414, 404, 610, 528, CREAM, width=5)
    # nose
    c.ellipse(474, 398, 550, 452, NOSE, width=4)
    c.ellipse(488, 406, 516, 424, (120, 92, 84), outline=None)
    # smug closed mouth: a calm line curling up on one side only
    c.line([(512, 452), (512, 476)], width=5)
    c.arc(448, 440, 518, 500, 20, 120, width=6)
    c.arc(506, 440, 584, 494, 55, 155, width=6)
    # blush of pure innocence
    c.ellipse(386, 440, 448, 478, BLUSH + (110,), outline=None)
    c.ellipse(578, 440, 640, 478, BLUSH + (110,), outline=None)

    # eyes: half-lidded, pupils slid hard away from the exploded cushion
    for cx in (442, 582):
        c.ellipse(cx - 42, 330, cx + 42, 392, (255, 255, 255), width=5)
        c.ellipse(cx - 34, 340, cx - 2, 386, NOSE, outline=None)  # pupil left
        c.ellipse(cx - 28, 346, cx - 16, 360, (255, 255, 255), outline=None)
        # heavy smug eyelid
        c.arc(cx - 46, 316, cx + 46, 392, 180, 360, width=9)
        c.line([(cx - 44, 344), (cx + 44, 338)], width=6)
    # raised innocent eyebrows
    c.arc(396, 282, 492, 336, 195, 335, width=8)
    c.arc(536, 282, 632, 336, 205, 345, width=8)

    # fluff moustache: two wings of stuffing worn with total confidence,
    # mouth still visible underneath doing its calm little smile
    for cx, cy, r, seed in ((448, 466, 27, 41), (486, 478, 26, 42),
                            (540, 478, 26, 43), (578, 466, 27, 44),
                            (416, 448, 20, 45), (612, 448, 20, 46)):
        c.puff(cx, cy, r, seed=seed)
    # one incriminating puff balanced on the nose
    c.puff(528, 392, 20, seed=47)

    # halo of fluff: a tilted ring floating clear of the head (and clear
    # of the explosion cloud), like it was placed there by fate
    for i in range(9):
        a = math.radians(180 + i * 22.5)
        cx = 500 + math.cos(a) * 150
        cy = 196 + math.sin(a) * 40 - (i - 4) * 4
        c.puff(cx, cy, 27, seed=50 + i)


def draw_fluff_field(c):
    """Stuffing everywhere it should not be."""
    # drifts on the seat and floor
    for cx, cy, r, seed in ((238, 700, 52, 61), (330, 736, 40, 62),
                            (806, 724, 54, 63), (700, 762, 38, 64),
                            (196, 872, 58, 65), (846, 884, 62, 66),
                            (512, 928, 46, 67), (330, 918, 36, 68),
                            (688, 922, 38, 69)):
        c.puff(cx, cy, r, seed=seed)
    # floating puffs with little drift curves
    for cx, cy, r, seed in ((176, 560, 34, 71), (262, 380, 28, 72),
                            (120, 700, 30, 73), (918, 560, 32, 74),
                            (420, 128, 30, 75), (620, 96, 26, 76),
                            (300, 180, 24, 77)):
        c.puff(cx, cy, r, seed=seed)
        c.arc(cx - r - 26, cy + 6, cx - r + 14, cy + 40, 200, 330, width=4)
    # stray feathers of stuffing in the air
    rng = random.Random(99)
    for _ in range(26):
        x = rng.uniform(90, 940)
        y = rng.uniform(80, 760)
        if 330 < x < 700 and 200 < y < 560:
            continue  # keep the face clear
        c.ellipse(x, y, x + rng.uniform(10, 22), y + 7, FLUFF,
                  outline=FLUFF_SHADE, width=2)


def main():
    c = Canvas()
    draw_room(c)
    draw_frame(c)
    draw_sofa(c)
    draw_explosion(c)
    draw_dog(c)
    draw_fluff_field(c)
    img = c.img.resize((1024, 1024), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
