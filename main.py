#!/usr/bin/env python3
"""Wordless picture: Santa's reindeer asleep on the job, harness half on,
sleigh waiting behind. Drawn entirely with PIL vector shapes."""
import math
import os
import random

from PIL import Image, ImageDraw

S = 2  # supersample, downscaled to 1024 for smooth edges
W = 1024 * S
img = Image.new("RGB", (W, W), (16, 24, 64))
d = ImageDraw.Draw(img, "RGBA")


def p(x, y):
    return (x * S, y * S)


def pts(seq):
    return [p(x, y) for x, y in seq]


def ell(box, fill, outline=None, width=1):
    d.ellipse([box[0] * S, box[1] * S, box[2] * S, box[3] * S],
              fill=fill, outline=outline, width=int(width * S))


def poly(seq, fill, outline=None, width=1):
    d.polygon(pts(seq), fill=fill)
    if outline:
        d.line(pts(seq) + [p(*seq[0])], fill=outline, width=int(width * S),
               joint="curve")


def line(seq, fill, width=4):
    d.line(pts(seq), fill=fill, width=int(width * S), joint="curve")
    for x, y in (seq[0], seq[-1]):
        r = width / 2
        ell([x - r, y - r, x + r, y + r], fill)


def arc(box, a0, a1, fill, width=5):
    d.arc([box[0] * S, box[1] * S, box[2] * S, box[3] * S], a0, a1,
          fill=fill, width=int(width * S))


def rrect(box, rad, fill, outline=None, width=1):
    d.rounded_rectangle([box[0] * S, box[1] * S, box[2] * S, box[3] * S],
                        radius=rad * S, fill=fill, outline=outline,
                        width=int(width * S))


def rot_ell(cx, cy, rx, ry, deg, fill, outline=None, width=1):
    a = math.radians(deg)
    seq = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        seq.append((cx + ex * math.cos(a) - ey * math.sin(a),
                    cy + ex * math.sin(a) + ey * math.cos(a)))
    poly(seq, fill, outline, width)
    return seq


def curve(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        out.append((x, y))
    return out


# ---------- sky ----------
for y in range(W):
    t = y / W
    r = int(10 + 26 * t)
    g = int(18 + 34 * t)
    b = int(58 + 52 * t)
    d.line([(0, y), (W, y)], fill=(r, g, b))

rng = random.Random(25)
for _ in range(170):
    x, y = rng.uniform(0, 1024), rng.uniform(0, 560)
    r = rng.uniform(1.2, 3.4)
    a = rng.randint(90, 255)
    ell([x - r, y - r, x + r, y + r], (255, 246, 210, a))
for x, y, r in [(120, 90, 7), (470, 70, 6), (650, 180, 7), (330, 210, 5)]:
    line([(x - r * 2, y), (x + r * 2, y)], (255, 250, 220, 220), 3)
    line([(x, y - r * 2), (x, y + r * 2)], (255, 250, 220, 220), 3)

# moon, top right, with a sleepy face echoing the gag
for r, a in [(128, 14), (102, 20)]:
    ell([858 - r, 138 - r, 858 + r, 138 + r], (255, 238, 175, a))
ell([782, 62, 934, 214], (255, 240, 190), (232, 205, 140), 4)
ell([812, 92, 848, 128], (240, 218, 158))
ell([872, 150, 900, 178], (240, 218, 158))
arc([812, 112, 852, 142], 15, 165, (150, 118, 70), 6)   # closed eye
arc([864, 112, 904, 142], 15, 165, (150, 118, 70), 6)   # closed eye
arc([838, 138, 884, 172], 25, 155, (150, 118, 70), 5)   # small smile

# distant snowy hills
poly([(0, 560), (180, 500), (380, 548), (560, 505), (760, 552),
      (1024, 512), (1024, 1024), (0, 1024)], (196, 216, 240))
poly([(0, 640), (240, 592), (520, 638), (800, 596), (1024, 640),
      (1024, 1024), (0, 1024)], (238, 246, 255))


def pine(cx, base, h, dark=(22, 92, 66), light=(34, 128, 84)):
    w = h * 0.42
    rrect([cx - 10, base - 26, cx + 10, base + 6], 6, (96, 58, 34))
    for i, f in enumerate((1.0, 0.76, 0.52)):
        ty = base - h * (0.28 + 0.30 * i)
        by = base - h * 0.30 * i
        poly([(cx - w * f / 2, by), (cx + w * f / 2, by), (cx, ty)],
             dark if i % 2 == 0 else light)
        # snow dusting
        poly([(cx - w * f * 0.30, by - h * 0.10),
              (cx + w * f * 0.30, by - h * 0.10), (cx, ty)], (240, 248, 255, 210))


pine(66, 660, 330)
pine(150, 640, 240)
pine(958, 668, 360)
pine(880, 632, 220)

# decorated tree, left, warm lights
pine(238, 652, 300, (18, 104, 70), (28, 140, 88))
for x, y, c in [(210, 520, (235, 70, 70)), (262, 500, (255, 196, 64)),
                (228, 452, (90, 180, 255)), (252, 580, (255, 130, 190)),
                (198, 585, (255, 196, 64)), (240, 398, (235, 70, 70))]:
    ell([x - 9, y - 9, x + 9, y + 9], c, (255, 255, 255, 160), 2)
line([(238, 318), (238, 348)], (255, 205, 70), 5)
poly([(238, 292), (247, 314), (270, 314), (251, 328), (258, 350),
      (238, 336), (218, 350), (225, 328), (206, 314), (229, 314)],
     (255, 205, 70), (214, 158, 30), 3)

# ---------- sleigh, waiting behind at right ----------
# warm lantern glow
for r, a in [(120, 16), (82, 24)]:
    ell([640 - r, 486 - r, 640 + r, 486 + r], (255, 190, 90, a))

# gift sack bulging behind the seat, tied neck, sagging sides
poly(curve((792, 514), (724, 448), (776, 362), 24) +
     curve((776, 362), (812, 330), (852, 338), 16) +
     curve((852, 338), (896, 330), (922, 366), 16) +
     curve((922, 366), (964, 448), (914, 516), 24) +
     curve((914, 516), (852, 538), (792, 514), 20),
     (44, 122, 78), (24, 82, 52), 6)
line(curve((800, 356), (852, 336), (904, 358), 20), (24, 82, 52), 7)
for x0, y0, x1, y1 in [(822, 380, 806, 470), (856, 372, 852, 486),
                        (888, 382, 900, 466)]:
    line(curve((x0, y0), ((x0 + x1) // 2 - 8, (y0 + y1) // 2), (x1, y1), 16),
         (34, 100, 64), 6)
poly([(796, 344), (838, 300), (866, 346), (906, 306), (918, 356),
      (850, 376), (792, 364)], (56, 142, 92), (24, 82, 52), 5)
# presents poking out of the sack
rrect([792, 272, 862, 342], 8, (226, 62, 72), (150, 30, 44), 5)
line([(827, 272), (827, 342)], (255, 205, 80), 10)
line([(792, 307), (862, 307)], (255, 205, 80), 10)
rrect([856, 292, 922, 356], 8, (66, 128, 214), (36, 82, 150), 5)
line([(889, 292), (889, 356)], (255, 240, 200), 9)
ell([816, 252, 844, 278], (255, 205, 80), (190, 132, 26), 3)
ell([846, 252, 874, 278], (255, 205, 80), (190, 132, 26), 3)

# sleigh body: curved red hull, gold trim
hull = curve((640, 500), (660, 618), (790, 632), 30) + \
    curve((790, 632), (920, 640), (968, 520), 30) + \
    [(968, 470), (900, 512), (760, 520), (664, 492)]
poly(hull, (205, 36, 48), (128, 18, 34), 7)
# seat back curling up at the rear
poly(curve((900, 520), (985, 500), (982, 400), 24) +
     curve((982, 400), (950, 350), (892, 392), 24) +
     curve((892, 392), (880, 470), (900, 520), 16),
     (222, 48, 60), (128, 18, 34), 7)
arc([902, 372, 972, 442], 90, 360, (255, 205, 80), 11)
# gold side trim + swirl + bells along the hull
line(curve((664, 516), (800, 560), (950, 512), 36), (255, 205, 80), 10)
arc([742, 520, 830, 600], 200, 520, (255, 205, 80), 8)
for x, y in [(700, 548), (786, 568), (872, 552), (936, 522)]:
    ell([x - 14, y - 14, x + 14, y + 14], (255, 196, 64), (190, 132, 26), 4)
    line([(x - 9, y + 6), (x + 9, y + 6)], (150, 96, 20), 4)
# runners and supports
line(curve((612, 668), (800, 700), (986, 656), 40), (176, 118, 52), 13)
line(curve((612, 668), (586, 640), (600, 606), 20), (176, 118, 52), 13)
line([(700, 622), (706, 682)], (176, 118, 52), 11)
line([(884, 624), (892, 676)], (176, 118, 52), 11)
# lantern hanging at the sleigh front, still lit and waiting
line([(656, 492), (640, 452)], (90, 60, 30), 6)
rrect([612, 450, 670, 522], 12, (255, 214, 110), (120, 76, 24), 6)
ell([626, 466, 656, 506], (255, 244, 190))
line([(612, 486), (670, 486)], (120, 76, 24), 5)
poly([(606, 452), (676, 452), (656, 428), (626, 428)], (150, 34, 44),
     (110, 20, 32), 4)

# sleigh tracks + hoofprints that wander and stop
for i in range(7):
    x = 600 + i * 52
    arc([x, 700 + (i % 2) * 8, x + 62, 724 + (i % 2) * 8], 0, 180,
        (190, 208, 232), 6)
for x, y, a in [(560, 716, -20), (516, 738, 15), (472, 722, -15),
                (430, 748, 20)]:
    rot_ell(x, y, 17, 10, a, (196, 214, 236))

# ---------- the reindeer, dominant in front, fast asleep ----------
# soft shadow on the snow
rot_ell(430, 876, 330, 52, -3, (178, 198, 228, 170))

# hind leg kicked up in the air, hoof flopped: deep sleep comedy
line(curve((612, 700), (700, 640), (724, 540), 24), (146, 92, 54), 58)
line(curve((612, 700), (700, 640), (724, 540), 24), (170, 110, 66), 44)
rot_ell(730, 522, 34, 24, 38, (74, 46, 34), (52, 32, 24), 5)  # hoof
line([(714, 500), (742, 544)], (240, 226, 205), 6)

# tail puff
ell([640, 588, 716, 664], (246, 236, 218), (190, 160, 128), 5)

# big body lying on its side
rot_ell(438, 712, 268, 158, -6, (170, 110, 66), (116, 70, 40), 7)
# cream belly rising with the snore
rot_ell(452, 758, 196, 104, -6, (244, 226, 196))
for x, y, r in [(560, 648, 20), (612, 700, 15), (520, 620, 13)]:
    ell([x - r, y - r, x + r, y + r], (226, 196, 160, 200))

# front leg stretched out flat on the snow, hoof up
line(curve((330, 806), (238, 852), (140, 858), 24), (146, 92, 54), 54)
line(curve((330, 806), (238, 852), (140, 858), 24), (170, 110, 66), 40)
rot_ell(122, 852, 36, 25, -18, (74, 46, 34), (52, 32, 24), 5)
line([(104, 834), (138, 870)], (240, 226, 205), 6)
# tucked hind leg along the belly
line(curve((560, 826), (640, 852), (716, 838), 20), (146, 92, 54), 48)
line(curve((560, 826), (640, 852), (716, 838), 20), (170, 110, 66), 34)
rot_ell(734, 834, 34, 23, 10, (74, 46, 34), (52, 32, 24), 5)

# pillow under the head: flat red cushion, white piping, pompom corners
rot_ell(222, 764, 164, 56, -6, (198, 40, 54), (140, 20, 36), 6)
rot_ell(222, 756, 146, 42, -6, (222, 62, 76))
arc([92, 724, 352, 806], 15, 165, (255, 246, 230), 7)
for x, y in [(64, 756), (380, 738)]:
    ell([x - 19, y - 19, x + 19, y + 19], (255, 246, 230), (196, 168, 140), 4)

# head resting sideways on the pillow
rot_ell(252, 612, 138, 104, -18, (178, 118, 72), (116, 70, 40), 7)
# muzzle
rot_ell(150, 668, 84, 56, -18, (244, 226, 196), (190, 150, 108), 5)
# glowing red nose, dimmed by sleep
for r, a in [(58, 30), (42, 42)]:
    ell([92 - r, 690 - r, 92 + r, 690 + r], (255, 90, 80, a))
ell([62, 660, 122, 720], (228, 40, 48), (150, 22, 34), 5)
ell([76, 670, 96, 688], (255, 170, 160))
# snore bubble swelling from the nose
ell([24, 576, 88, 640], (210, 236, 255, 120), (170, 210, 245), 4)
ell([42, 590, 62, 610], (255, 255, 255, 170))
# mouth: small open snore
rot_ell(168, 716, 20, 13, -18, (110, 52, 44))
# closed eye, long lashes, rosy cheek
arc([190, 572, 276, 632], 15, 165, (70, 40, 26), 11)
for x0, y0, x1, y1 in [(206, 612, 196, 628), (232, 620, 228, 638),
                       (258, 612, 266, 628)]:
    line([(x0, y0), (x1, y1)], (70, 40, 26), 6)
ell([252, 648, 306, 686], (244, 150, 140, 170))
# flopped ear
rot_ell(344, 560, 62, 30, 42, (160, 102, 60), (116, 70, 40), 6)
rot_ell(344, 560, 40, 17, 42, (240, 190, 170))

# antlers: one upright, one drooping with Santa's hat hanging off it
def antler(base, lean, droop=0):
    bx, by = base
    main = [(bx, by), (bx + 18 * lean, by - 78),
            (bx + 44 * lean, by - 150 + droop),
            (bx + 78 * lean, by - 196 + droop * 1.7)]
    line(main, (122, 84, 50), 17)
    line([(bx + 14 * lean, by - 62), (bx - 34 * lean, by - 104 + droop)],
         (122, 84, 50), 12)
    line([(bx + 36 * lean, by - 128 + droop),
          (bx + 2 * lean, by - 186 + droop * 1.4)], (122, 84, 50), 11)
    line([(bx + 58 * lean, by - 168 + droop * 1.4),
          (bx + 104 * lean, by - 210 + droop * 1.8)], (122, 84, 50), 10)


antler((286, 522), 1)
antler((340, 536), 1, droop=46)
# Santa hat slid down over the drooping antler, pompom dangling from its tip
poly(curve((344, 464), (412, 408), (476, 458), 20) +
     curve((476, 458), (466, 518), (400, 530), 20) +
     curve((400, 530), (352, 516), (344, 464), 12),
     (214, 40, 52), (140, 20, 36), 6)
rot_ell(378, 508, 60, 24, 26, (255, 248, 238), (214, 196, 170), 4)
line(curve((474, 464), (504, 498), (496, 534), 16), (214, 40, 52), 13)
ell([468, 526, 526, 584], (255, 248, 238), (214, 196, 170), 4)

# ---------- harness, clearly half on ----------
# collar strap slipped diagonally down the shoulder, curved with the body,
# bells hanging low; top end already sliding off the neck
collar = curve((322, 572), (388, 558), (442, 638), 20) + \
    curve((442, 638), (466, 718), (444, 792), 20) + \
    curve((444, 792), (408, 800), (384, 778), 12) + \
    curve((384, 778), (362, 694), (340, 620), 20) + \
    curve((340, 620), (330, 594), (322, 572), 10)
poly(collar, (205, 36, 48), (128, 18, 34), 6)
line(curve((352, 584), (404, 668), (402, 764), 24), (255, 205, 80), 6)
for x, y in [(376, 624), (398, 690), (408, 752)]:
    ell([x - 17, y - 17, x + 17, y + 17], (255, 196, 64), (190, 132, 26), 4)
    line([(x - 10, y + 7), (x + 10, y + 7)], (150, 96, 20), 4)
# belly strap slid halfway off toward the hindquarters, tilted and curved
strap = curve((554, 588), (584, 580), (614, 596), 14) + \
    curve((614, 596), (626, 706), (612, 820), 20) + \
    curve((612, 820), (582, 840), (550, 828), 14) + \
    curve((550, 828), (538, 706), (554, 588), 20)
poly(strap, (205, 36, 48), (128, 18, 34), 6)
for x, y in [(584, 662), (580, 742)]:
    ell([x - 16, y - 16, x + 16, y + 16], (255, 196, 64), (190, 132, 26), 4)
    line([(x - 9, y + 6), (x + 9, y + 6)], (150, 96, 20), 4)
# loose strap end trailing on the snow with its buckle, unfastened
line(curve((430, 770), (500, 856), (606, 884), 26), (160, 26, 40), 26)
line(curve((430, 770), (500, 856), (606, 884), 26), (205, 36, 48), 17)
rrect([600, 862, 656, 906], 9, None, (255, 196, 64), 10)
line([(628, 862), (628, 906)], (255, 196, 64), 7)
# rein sagging slack from the collar to the waiting sleigh: nobody is pulling
line(curve((436, 606), (556, 620), (656, 524), 32), (120, 74, 40), 11)
line(curve((436, 606), (556, 620), (656, 524), 32), (160, 104, 58), 5)

# ---------- Zzz, growing as the snore deepens ----------
def zzz(cx, cy, size, color):
    w, h = size, size * 1.15
    line([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
          (cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2)],
         color, max(6, size * 0.22))


zzz(128, 472, 40, (190, 220, 255))
zzz(104, 392, 56, (205, 232, 255))
zzz(92, 292, 78, (225, 242, 255))

# tipped-over alarm clock in the snow: snoozed straight past midnight
rot_ell(88, 928, 52, 52, 0, (255, 248, 238), (90, 60, 40), 8)
ell([50, 870, 88, 908], (255, 196, 64), (190, 132, 26), 5)
ell([92, 870, 130, 908], (255, 196, 64), (190, 132, 26), 5)
line([(88, 928), (88, 892)], (70, 44, 30), 8)
line([(88, 928), (116, 944)], (70, 44, 30), 8)
ell([80, 920, 96, 936], (205, 36, 48))
# untouched carrot snack beside the pillow
poly([(322, 886), (452, 914), (330, 934)], (240, 128, 44), (190, 92, 28), 4)
line([(326, 898), (292, 868)], (44, 150, 84), 11)
line([(330, 912), (294, 918)], (44, 150, 84), 11)
line([(372, 900), (380, 922)], (190, 92, 28), 5)

# falling snow, a few big soft flakes in front
for _ in range(90):
    x, y = rng.uniform(0, 1024), rng.uniform(0, 1024)
    r = rng.uniform(2.5, 6.5)
    ell([x - r, y - r, x + r, y + r], (255, 255, 255, rng.randint(120, 230)))

img = img.resize((1024, 1024), Image.LANCZOS)
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
img.save(os.path.join(out_dir, "entry.png"), optimize=True)
