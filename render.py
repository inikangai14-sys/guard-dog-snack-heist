#!/usr/bin/env python3
"""Render the wordless guard-dog snack heist scene (local authoring only).

The shipped entry is entry.png; main.py (stdlib only) copies it out.
Drawn fresh with Pillow at 3x and downscaled for smooth edges.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter

S = 3
W = 1024
rng = random.Random(20261220)
img = Image.new("RGB", (W * S, W * S), (250, 226, 190))
d = ImageDraw.Draw(img, "RGBA")
INK = (74, 44, 32, 255)

def c(hexs, a=255):
    h = hexs.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def grad(top, bot, y0=0, y1=W):
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        col = lerp(c(top)[:3], c(bot)[:3], t)
        d.line([(0, y * S), (W * S, y * S)], fill=col + (255,), width=S)

def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]

def ell(x0, y0, x1, y1, fill, outline=None, w=5):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=int(w * S) if outline else 1)

def circ(x, y, r, fill, outline=None, w=5):
    ell(x - r, y - r, x + r, y + r, fill, outline, w)

def rrect(x0, y0, x1, y1, r, fill, outline=None, w=5):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=r * S, fill=fill,
                        outline=outline, width=int(w * S) if outline else 1)

def poly(pts, fill, outline=None, w=5):
    p = [(x * S, y * S) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=int(w * S), joint="curve")

def line(pts, fill, w=6):
    d.line([(x * S, y * S) for x, y in pts], fill=fill,
           width=int(w * S), joint="curve")

def capsule(p1, p2, width, fill, outline=INK, ow=6):
    if outline:
        line([p1, p2], outline, width + ow * 2)
        circ(p1[0], p1[1], width / 2 + ow, outline)
        circ(p2[0], p2[1], width / 2 + ow, outline)
    line([p1, p2], fill, width)
    circ(p1[0], p1[1], width / 2, fill)
    circ(p2[0], p2[1], width / 2, fill)

def arc(x0, y0, x1, y1, a0, a1, fill, w=7):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=int(w * S))

def shadow(x, y, rx, ry, alpha=70):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=(60, 30, 20, alpha))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
              lay.filter(ImageFilter.GaussianBlur(14 * S))).convert("RGB"), (0, 0))

# ---------------- kitchen backdrop (decluttered) ----------------
grad("#f7dfba", "#eebd8d", 0, 860)          # warm wall
grad("#b97a4e", "#8a5636", 860, W)          # floor
for i, x in enumerate(range(-80, 1150, 170)):   # floor planks, perspective-ish
    line([(x, 1024), (x + 90, 860)], c("#7c4c2e", 130), 4)
line([(0, 860), (1024, 860)], c("#8a5636"), 6)
# soft wall tiles, very low contrast
for x in range(0, 1024, 128):
    line([(x, 0), (x, 850)], c("#ffffff", 26), 3)
for y in range(0, 860, 128):
    line([(0, y), (1024, y)], c("#ffffff", 22), 3)
# round window, upper left, moonlit teal (one quiet shape)
circ(150, 150, 104, c("#7fb7b2"), INK, 7)
circ(150, 150, 88, c("#a8d8d2"))
circ(185, 118, 26, c("#fff3c4"))
for sx, sy in [(105, 105), (125, 190), (200, 185), (90, 150)]:
    circ(sx, sy, 5, c("#ffffff", 220))
line([(150, 62), (150, 238)], INK, 6)
line([(62, 150), (238, 150)], INK, 6)
# (shelf removed in v2: the hoisted cookie jar owns the top-centre space)

# ---------------- counter (right) ----------------
shadow(830, 905, 300, 42, 80)
rrect(648, 392, 1024, 892, 18, c("#2e6f6a"), INK, 7)      # cabinet body
rrect(648, 392, 1024, 892, 18, c("#000000", 0))
for cx in (700, 862):                                       # cabinet doors
    rrect(cx, 452, cx + 132, 700, 16, c("#357d77"), c("#1f4f4b"), 6)
    circ(cx + 108, 575, 11, c("#f2c14e"), INK, 4)
rrect(700, 730, 994, 838, 16, c("#357d77"), c("#1f4f4b"), 6)  # drawer
line([(790, 784), (905, 784)], c("#f2c14e"), 12)
rrect(612, 352, 1024, 402, 16, c("#d99a5b"), INK, 7)        # countertop slab
line([(632, 372), (1004, 372)], c("#f0bd84", 200), 7)

# snacks still on the counter, far right so the dog's face stays focal
def cupcake(x, y, s, frosting):
    poly([(x - 34*s, y), (x + 34*s, y), (x + 24*s, y + 52*s), (x - 24*s, y + 52*s)],
         c("#e2725b"), INK, 5)
    for dx in (-18, 0, 18):
        line([(x + dx*s, y + 6*s), (x + dx*0.7*s, y + 46*s)], c("#b34a38"), 4)
    circ(x - 24*s, y - 8*s, 24*s, c(frosting), INK, 5)
    circ(x + 24*s, y - 8*s, 24*s, c(frosting), INK, 5)
    circ(x, y - 30*s, 28*s, c(frosting), INK, 5)
    circ(x, y - 62*s, 11*s, c("#d93636"), INK, 4)
    circ(x - 4*s, y - 66*s, 4*s, c("#ffffff", 200))

def cookie(x, y, r, ang=0):
    circ(x, y, r, c("#d99a5b"), INK, 5)
    circ(x, y, r * 0.82, c("#e8b478"))
    for dx, dy in [(-0.4, -0.3), (0.35, -0.45), (0.05, 0.15), (-0.45, 0.4), (0.5, 0.35)]:
        circ(x + dx * r, y + dy * r, r * 0.16, c("#5b3520"))

def cheese(x, y, s):
    poly([(x, y), (x + 110*s, y - 18*s), (x + 110*s, y + 34*s), (x, y + 52*s)],
         c("#f6c945"), INK, 5)
    for dx, dy, r in [(30, 14, 11), (72, 2, 8), (86, 26, 13), (48, 36, 7)]:
        circ(x + dx*s, y + dy*s, r*s, c("#dfa92e"), c("#b97f1e"), 3)

ell(862, 330, 1016, 362, c("#ffffff"), INK, 5)   # plate
cupcake(962, 284, 0.92, "#f49ac1")
cheese(900, 314, 0.5)

# ---------------- the dog: a living ramp, floor -> counter ----------------
GOLD, GOLD_D, CREAM = c("#e8a54b"), c("#c97f33"), c("#fbe3b8")
shadow(420, 918, 360, 46, 85)
# wagging tail (left, low) + motion arcs
for r, a in [(120, 170), (165, 125), (210, 85)]:
    arc(96 - r, 540 - r, 96 + r, 540 + r, 200, 300, c("#c97f33", a), 10)
capsule((225, 720), (150, 622), 54, GOLD, INK, 6)
capsule((150, 622), (104, 540), 48, GOLD, INK, 6)
capsule((122, 572), (104, 540), 50, CREAM, None)          # cream tail tip
# far rear leg planted on the floor, braced like a ramp support
capsule((392, 782), (424, 894), 80, GOLD_D, INK, 6)
ell(368, 882, 496, 928, c("#e8c491"), INK, 6)
# diagonal body: hindquarters low-left, shoulders up at the counter
capsule((250, 742), (688, 452), 272, GOLD, INK, 8)
ell(452, 668, 612, 764, c("#f0b968", 130))                # soft side light
for fx, fy in [(330, 596), (420, 540), (512, 484), (600, 432)]:
    poly([(fx, fy), (fx + 34, fy - 16), (fx + 12, fy + 14)], c("#c97f33", 180))
# near rear leg drawn over the body so the ramp clearly stands on legs
capsule((352, 726), (322, 884), 96, GOLD, INK, 6)
ell(248, 876, 392, 930, CREAM, INK, 6)
for px in (306, 338):
    line([(px, 890), (px, 916)], INK, 5)
# back shading stripe + spots + fur strokes along the ramp
line([(300, 640), (520, 500), (668, 428)], c("#c97f33", 160), 26)
ell(330, 640, 452, 742, c("#c97f33", 200))
ell(540, 520, 632, 600, c("#c97f33", 170))
for _ in range(90):
    t = rng.random()
    bx, by = 270 + 400 * t, 720 - 265 * t + rng.uniform(-70, 95)
    line([(bx, by), (bx + rng.uniform(14, 30), by + rng.uniform(-4, 8))],
         c("#b96f2a", 90), 4)
# front leg stretched onto the counter, paw proudly holding the plate edge
capsule((672, 500), (806, 386), 84, GOLD, INK, 6)
ell(762, 338, 892, 398, CREAM, INK, 6)
for px in (806, 838):
    line([(px, 352), (px, 380)], INK, 5)
# second front paw braced on the cabinet front
capsule((640, 560), (716, 668), 78, GOLD_D, INK, 6)
ell(668, 642, 788, 702, CREAM, INK, 6)

# ---------------- raccoon thief tiptoeing up the dog's back ----------------
GREY, GREY_D = c("#9aa3ad"), c("#6e7885")
# striped tail curling behind, down the ramp
capsule((314, 588), (222, 650), 56, GREY, INK, 6)
for tx, ty in [(284, 604), (252, 626), (224, 646)]:
    circ(tx, ty, 24, GREY_D)
# little legs mid-step on the back (one planted, one reaching up-ramp)
capsule((360, 610), (346, 668), 40, GREY_D, INK, 5)
ell(314, 654, 384, 686, c("#4c545e"), INK, 5)
capsule((404, 596), (462, 624), 40, GREY_D, INK, 5)
ell(444, 608, 514, 640, c("#4c545e"), INK, 5)
# round body leaning into the load
ell(306, 462, 470, 648, GREY, INK, 7)
ell(342, 520, 444, 634, c("#d7dde3"))
for _ in range(36):
    bx, by = rng.uniform(322, 454), rng.uniform(480, 620)
    line([(bx, by), (bx + 12, by + 5)], c("#78828e", 110), 4)
# arms straining up to grip the jar (drawn again over the jar below)
capsule((422, 510), (540, 440), 38, GREY, INK, 5)
capsule((374, 500), (392, 400), 38, GREY, INK, 5)
# head: mask, pointy ears, stuffed cheeks, smug sideways grin
poly([(320, 452), (310, 386), (364, 420)], GREY_D, INK, 6)
poly([(434, 438), (462, 378), (474, 446)], GREY_D, INK, 6)
poly([(326, 436), (322, 402), (350, 424)], c("#f2b8c6"))
poly([(446, 426), (458, 396), (464, 432)], c("#f2b8c6"))
circ(394, 470, 78, GREY, INK, 7)
circ(336, 508, 38, c("#d7dde3"), INK, 5)      # stuffed cheek L
circ(452, 500, 38, c("#d7dde3"), INK, 5)      # stuffed cheek R
# mask band
d.pieslice(box(316, 392, 472, 548), 165, 15, fill=c("#3d454f"))
ell(338, 430, 390, 478, c("#ffffff"), INK, 4)
ell(404, 424, 456, 472, c("#ffffff"), INK, 4)
circ(374, 452, 11, c("#20242a"))              # pupils glancing up at loot
circ(440, 446, 11, c("#20242a"))
circ(378, 448, 4, c("#ffffff"))
circ(444, 442, 4, c("#ffffff"))
arc(326, 402, 392, 452, 200, 320, INK, 7)     # smug brows
arc(402, 396, 468, 446, 220, 340, INK, 7)
ell(374, 486, 434, 540, c("#eef1f4"), INK, 5)  # snout
ell(390, 488, 422, 514, c("#20242a"))
arc(368, 496, 446, 552, 15, 150, INK, 7)       # grin
cookie(450, 530, 30)                           # cookie clamped in grin
for cx, cy in [(330, 540), (370, 562), (482, 566)]:
    circ(cx, cy, 6, c("#c97f33"))              # crumbs

# the prize: a cookie jar BIGGER than the raccoon, hoisted overhead
rrect(380, 108, 584, 364, 42, c("#cfe8ec", 215), INK, 7)
cookie(444, 304, 52); cookie(520, 290, 56); cookie(480, 224, 58)
cookie(424, 204, 44); cookie(536, 194, 46); cookie(482, 152, 42)
rrect(380, 108, 584, 364, 42, c("#ffffff", 0), INK, 7)
line([(416, 144), (416, 322)], c("#ffffff", 170), 16)   # glass shine
rrect(366, 70, 598, 124, 20, c("#d93636"), INK, 7)      # lid
circ(482, 62, 24, c("#d93636"), INK, 6)
circ(474, 54, 7, c("#ffffff", 190))
# arms reaching UP to the jar's bottom corners, clear of the face below
capsule((462, 548), (524, 494), 38, GREY, INK, 5)
capsule((524, 494), (556, 372), 38, GREY, INK, 5)
capsule((332, 564), (318, 444), 38, GREY, INK, 5)
capsule((318, 444), (392, 362), 38, GREY, INK, 5)
circ(560, 364, 25, c("#4c545e"), INK, 5)                # gripping paws
circ(396, 356, 25, c("#4c545e"), INK, 5)
# sparkle of triumph around the jar
for sx, sy, sr in [(338, 168, 16), (330, 318, 12), (606, 128, 11)]:
    poly([(sx, sy - sr), (sx + sr*0.32, sy - sr*0.32), (sx + sr, sy),
          (sx + sr*0.32, sy + sr*0.32), (sx, sy + sr), (sx - sr*0.32, sy + sr*0.32),
          (sx - sr, sy), (sx - sr*0.32, sy - sr*0.32)], c("#ffd94d"), INK, 4)

# ---------------- dog head: huge, dopey, beaming with pride ----------------
# floppy ears first
ell(548, 196, 656, 452, c("#a85f28"), INK, 7)
ell(806, 182, 916, 428, c("#a85f28"), INK, 7)
ell(576, 250, 628, 410, c("#8a4c1e"))
ell(834, 238, 888, 392, c("#8a4c1e"))
circ(732, 322, 168, GOLD, INK, 8)                       # head
ell(618, 352, 850, 506, CREAM, INK, 6)                  # muzzle
circ(642, 300, 44, c("#f6b8a0", 190))                   # blush
circ(828, 292, 40, c("#f6b8a0", 190))
# guard cap, tilted, gold star (no lettering anywhere)
d.pieslice(box(586, 118, 884, 330), 180, 360, fill=c("#2b4a7a"), outline=INK, width=7*S)
ell(700, 196, 920, 248, c("#1e3a63"), INK, 6)           # brim
def star(cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi/2 + i * math.pi/5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr*math.cos(ang), cy + rr*math.sin(ang)))
    poly(pts, fill, INK, 4)
star(728, 176, 34, c("#ffd94d"))
# red guard collar + star tag at the neck
arc(588, 356, 884, 580, 25, 155, c("#d93636"), 30)
star(736, 512, 30, c("#ffd94d"))
# eyes: wide, pupils rolled proudly toward the raccoon (down-left)
ell(612, 238, 700, 330, c("#ffffff"), INK, 6)
ell(748, 232, 836, 324, c("#ffffff"), INK, 6)
circ(640, 302, 20, c("#20242a"))
circ(776, 296, 20, c("#20242a"))
circ(647, 295, 7, c("#ffffff"))
circ(783, 289, 7, c("#ffffff"))
arc(600, 206, 706, 272, 195, 330, INK, 10)              # raised brows
arc(740, 200, 846, 266, 210, 345, INK, 10)
# big nose + enormous open grin + tongue
ell(682, 348, 786, 420, c("#33302e"), INK, 6)
ell(706, 360, 748, 388, c("#ffffff", 170))
d.pieslice(box(626, 386, 846, 548), 8, 172, fill=c("#7a2e2e"), outline=INK, width=7*S)
ell(686, 452, 792, 540, c("#f2829b"), INK, 5)           # tongue
line([(739, 470), (739, 524)], c("#d95f7e"), 6)
rrect(664, 404, 716, 448, 10, c("#ffffff"), INK, 4)     # two buck teeth
rrect(722, 404, 774, 448, 10, c("#ffffff"), INK, 4)
for fx, fy in [(650, 410), (636, 432), (824, 402), (838, 424)]:
    circ(fx, fy, 5, c("#a85f28"))                       # freckles

# crumb trail down the ramp + floor
for cx, cy, cr in [(560, 650, 7), (500, 700, 6), (430, 748, 7),
                   (350, 806, 6), (268, 862, 7), (640, 606, 5)]:
    circ(cx, cy, cr, c("#c97f33"), c("#8a4c1e"), 3)

# ---------------- finish: dither (anti-banding), vignette, downscale ----------------
out = img.resize((W, W), Image.LANCZOS)
px = out.load()
nrng = random.Random(7)
for y in range(W):
    for x in range(W):
        r, g, b = px[x, y]
        n = nrng.randint(-1, 1) if (x + y) % 3 == 0 else 0
        dx, dy = (x - 512) / 512, (y - 512) / 512
        v = 1 - 0.10 * max(0.0, dx*dx + dy*dy - 0.55)
        px[x, y] = (max(0, min(255, int(r * v) + n)),
                    max(0, min(255, int(g * v) + n)),
                    max(0, min(255, int(b * v) + n)))
out.save("entry.png", optimize=True)
out.resize((300, 300), Image.LANCZOS).save("/tmp/guarddog-300.png")
print("rendered entry.png", out.size)
