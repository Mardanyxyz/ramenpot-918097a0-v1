"""Render 'Eight Arms, One Ramen Pot' at build time with Pillow.

A focused octopus chef works a glowing ramen counter with all eight arms:
straining noodles, ladling broth, serving a tray, wiping the counter,
seasoning, lifting noodles, taking an order ticket and ringing the bell.
Drawn at 2x and downscaled to a clean 1024x1024 PNG.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersampling factor
W = 1024
random.seed(9180970)

INK = (59, 29, 22)
CREAM = (255, 243, 214)
CORAL = (244, 110, 84)
CORAL_D = (205, 72, 58)
CORAL_L = (255, 156, 120)
TEAL = (24, 74, 78)
WOOD = (146, 84, 48)
WOOD_D = (104, 56, 32)
GOLD = (255, 190, 84)
RED = (196, 48, 44)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, W * S), TEAL)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, x0, y0, x1, y1, fill, outline=None, width=4):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=int(sc(width)) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=None, width=4):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def rect(self, x0, y0, x1, y1, fill, outline=None, width=4, radius=0):
        if radius:
            radius = max(1.0, min(radius, (x1 - x0) / 2 - 1,
                                  (y1 - y0) / 2 - 1))
            self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(radius),
                                     fill=fill, outline=outline,
                                     width=int(sc(width)))
        else:
            self.d.rectangle(box(x0, y0, x1, y1), fill=fill, outline=outline,
                             width=int(sc(width)))

    def poly(self, seq, fill, outline=None, width=4):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline,
                        width=int(sc(width)), joint="curve")

    def line(self, seq, fill, width=5):
        self.d.line(pts(seq), fill=fill, width=int(sc(width)), joint="curve")

    def arc(self, x0, y0, x1, y1, a0, a1, fill, width=5):
        self.d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill,
                   width=int(sc(width)))

    def text(self, x, y, s, size, fill, anchor="mm", bold=True):
        path = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
                else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
        font = ImageFont.truetype(path, int(sc(size)))
        self.d.text((sc(x), sc(y)), s, font=font, fill=fill, anchor=anchor,
                    stroke_width=int(sc(1.5)), stroke_fill=INK)


def bezier(p0, p1, p2, p3, n=42):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def tube(c, p0, p1, p2, p3, r0, r1, fill=CORAL, suckers=True):
    """A tapered octopus arm along a cubic bezier, outlined, with suckers."""
    path = bezier(p0, p1, p2, p3)
    for pass_i, (grow, col) in enumerate(((5, INK), (0, fill))):
        for i, (x, y) in enumerate(path):
            t = i / (len(path) - 1)
            r = r0 + (r1 - r0) * t + grow
            c.circle(x, y, r, col)
    # glossy highlight along the upper side
    for i in range(2, len(path) - 2, 2):
        x, y = path[i]
        t = i / (len(path) - 1)
        r = r0 + (r1 - r0) * t
        c.circle(x - r * 0.34, y - r * 0.42, max(3.0, r * 0.20),
                 CORAL_L + (150,))
    if suckers:
        for i in range(6, len(path) - 3, 6):
            x, y = path[i]
            t = i / (len(path) - 1)
            r = r0 + (r1 - r0) * t
            c.circle(x + r * 0.18, y + r * 0.52, max(3.2, r * 0.24),
                     (255, 214, 178), INK, 1.6)
    return path[-1]


def glow(c, cx, cy, r, color=(255, 176, 84), alpha=110):
    layer = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for i in range(14, 0, -1):
        rr = r * i / 14
        a = int(alpha * (1 - i / 15) ** 1.6)
        ld.ellipse(box(cx - rr, cy - rr, cx + rr, cy + rr),
                   fill=color + (a,))
    c.img.paste(Image.alpha_composite(c.img.convert("RGBA"), layer)
                .convert("RGB"), (0, 0))
    c.d = ImageDraw.Draw(c.img, "RGBA")


def steam(c, x, y, h=110, w=16, alpha=205, drift=14):
    """A curling ribbon of steam rising from (x, y)."""
    left, right = [], []
    steps = 26
    for i in range(steps + 1):
        t = i / steps
        cx = x + math.sin(t * math.pi * 2.1) * drift * (0.4 + t) + drift * t
        cy = y - h * t
        half = w * (0.45 + 0.75 * math.sin(min(1.0, t * 1.25) * math.pi))
        left.append((cx - half, cy))
        right.append((cx + half, cy))
    fade = int(alpha * 0.72)
    c.poly(left + right[::-1], (255, 250, 238, fade))
    # bright core curl
    core = [(x + math.sin((i / steps) * math.pi * 2.1) * drift *
             (0.4 + i / steps) + drift * i / steps, y - h * i / steps)
            for i in range(steps + 1)]
    c.line(core, (255, 255, 252, min(255, alpha + 30)), 4)


def sparkle(c, x, y, r=12, color=(255, 224, 140)):
    c.poly([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y),
            (x + r * 0.28, y + r * 0.28), (x, y + r),
            (x - r * 0.28, y + r * 0.28), (x - r, y),
            (x - r * 0.28, y - r * 0.28)], color + (235,))


def noodles_hanging(c, x, y_top, y_bot, width=54, strands=9):
    for i in range(strands):
        fx = x - width / 2 + width * i / max(1, strands - 1)
        sway = math.sin(i * 1.7) * 7
        seq = [(fx + math.sin(t * 5 + i) * 4 + sway * t,
                y_top + (y_bot - y_top) * t) for t in
               [j / 14 for j in range(15)]]
        c.line(seq, (196, 128, 44), 6.5)
        c.line([(a - 1.5, b) for a, b in seq], (255, 214, 120), 4)


def bowl(c, cx, cy, w=170, body=(38, 92, 110), broth=(255, 166, 66),
         toppings=True, steam_h=86):
    """A steaming ramen bowl centred at (cx, cy) on its rim."""
    h = w * 0.52
    # foot + body
    c.rect(cx - w * 0.20, cy + h * 0.86, cx + w * 0.20, cy + h * 1.02,
           body, INK, 4, radius=7)
    c.poly([(cx - w / 2, cy), (cx + w / 2, cy),
            (cx + w * 0.30, cy + h * 0.92), (cx - w * 0.30, cy + h * 0.92)],
           body, INK, 5)
    # decorative stripe + wave dots on the body
    c.line([(cx - w * 0.42, cy + h * 0.34), (cx + w * 0.42, cy + h * 0.34)],
           GOLD, 6)
    for i in range(-2, 3):
        c.circle(cx + i * w * 0.16, cy + h * 0.58, w * 0.035, CREAM)
    # rim and glowing broth
    c.ellipse(cx - w / 2, cy - w * 0.13, cx + w / 2, cy + w * 0.13,
              CREAM, INK, 5)
    c.ellipse(cx - w * 0.44, cy - w * 0.105, cx + w * 0.44, cy + w * 0.105,
              broth, (176, 92, 30), 3)
    c.ellipse(cx - w * 0.30, cy - w * 0.07, cx + w * 0.05, cy + w * 0.02,
              (255, 205, 110, 190))
    if toppings:
        # noodle swirls
        for k, (ox, oy, rr) in enumerate(((-0.20, 0.0, 0.15),
                                          (0.08, 0.03, 0.17),
                                          (0.28, -0.02, 0.11))):
            for ring in (1.0, 0.62):
                c.arc(cx + (ox - rr * ring) * w, cy + (oy - rr * 0.42 * ring) * w,
                      cx + (ox + rr * ring) * w, cy + (oy + rr * 0.42 * ring) * w,
                      15 + k * 60, 345 + k * 40, (255, 224, 140), 5)
        # halved egg
        ex, ey = cx - w * 0.30, cy - w * 0.015
        c.ellipse(ex - w * 0.10, ey - w * 0.065, ex + w * 0.10, ey + w * 0.065,
                  (255, 250, 235), INK, 3)
        c.circle(ex, ey, w * 0.045, (255, 150, 40), (190, 96, 20), 2)
        # narutomaki swirl
        nx, ny = cx + w * 0.33, cy + w * 0.02
        c.circle(nx, ny, w * 0.075, (255, 250, 245), INK, 3)
        c.arc(nx - w * 0.045, ny - w * 0.045, nx + w * 0.045, ny + w * 0.045,
              0, 300, (244, 120, 150), 5)
        # spring onion confetti
        for _ in range(11):
            gx = cx + random.uniform(-0.34, 0.34) * w
            gy = cy + random.uniform(-0.05, 0.05) * w
            c.circle(gx, gy, 3.6, (86, 178, 84), (40, 110, 48), 1.2)
    if steam_h:
        steam(c, cx - w * 0.20, cy - w * 0.12, steam_h, 13, 190, 12)
        steam(c, cx + w * 0.16, cy - w * 0.12, steam_h * 1.18, 15, 215, -10)


def lantern(c, cx, cy, r=64, label=None):
    c.line([(cx, 0), (cx, cy - r - 14)], INK, 5)
    c.rect(cx - 26, cy - r - 18, cx + 26, cy - r + 2, (70, 40, 28), INK, 4,
           radius=6)
    c.ellipse(cx - r * 0.82, cy - r, cx + r * 0.82, cy + r,
              (255, 176, 84), INK, 5)
    for f in (-0.55, -0.28, 0, 0.28, 0.55):
        c.arc(cx - r * 0.82, cy - r, cx + r * 0.82, cy + r,
              90 - f * 90, 90 - f * 90 + 0.1, INK, 1)  # anchor marks
        x = cx + f * r * 1.35
        c.line([(x, cy - r * 0.92), (x + f * 14, cy), (x, cy + r * 0.92)],
               (214, 120, 52), 3.5)
    c.ellipse(cx - r * 0.55, cy - r * 0.72, cx + r * 0.1, cy - r * 0.1,
              (255, 224, 150, 200))
    if label:
        c.text(cx, cy, label, 44, RED)
    c.rect(cx - 26, cy + r - 2, cx + 26, cy + r + 18, (70, 40, 28), INK, 4,
           radius=6)
    for i in range(-2, 3):
        c.line([(cx + i * 9, cy + r + 18), (cx + i * 11, cy + r + 52)],
               RED, 4)


def jar(c, x, y, w, h, body, lid):
    c.rect(x - w / 2, y - h, x + w / 2, y, body, INK, 4, radius=10)
    c.rect(x - w / 2 - 4, y - h - 16, x + w / 2 + 4, y - h + 4, lid, INK, 4,
           radius=7)
    c.rect(x - w * 0.28, y - h * 0.66, x + w * 0.28, y - h * 0.30, CREAM,
           INK, 3, radius=5)
    c.circle(x, y - h * 0.48, 8, RED)


def background(c):
    # warm vertical gradient: deep teal night-kitchen to ember brown
    top, mid, bot = (18, 58, 66), (64, 52, 52), (92, 50, 34)
    for y in range(W * S):
        t = y / (W * S)
        if t < 0.55:
            k = t / 0.55
            col = tuple(int(top[i] + (mid[i] - top[i]) * k) for i in range(3))
        else:
            k = (t - 0.55) / 0.45
            col = tuple(int(mid[i] + (bot[i] - mid[i]) * k) for i in range(3))
        c.d.line([(0, y), (W * S, y)], fill=col)
    # wooden wall planks
    for x in range(0, W + 1, 86):
        c.line([(x, 96), (x, 760)], (0, 0, 0, 52), 4)
        c.line([(x + 4, 96), (x + 4, 760)], (255, 210, 160, 26), 2)
    # noren curtain across the top
    for i in range(6):
        x0 = i * (W / 6)
        sway = 10 if i % 2 else -6
        c.poly([(x0 + 3, 0), (x0 + W / 6 - 3, 0),
                (x0 + W / 6 - 8 + sway, 118), (x0 + 10 + sway, 118)],
               (28, 96, 104), INK, 4)
        c.circle(x0 + W / 12 + sway * 0.5, 58, 27, CREAM)
        c.circle(x0 + W / 12 + sway * 0.5, 58, 27, (0, 0, 0, 0), RED, 5)
        c.circle(x0 + W / 12 + sway * 0.5, 58, 9, RED)
    c.rect(0, 0, W, 14, WOOD_D, INK, 3)
    # shelves with jars, left and right
    for sx, jars in ((150, [(86, 54, 78, (232, 164, 92)),
                            (152, 46, 62, (150, 196, 170)),
                            (214, 50, 88, (238, 120, 96))]),
                     (874, [(810, 50, 84, (238, 120, 96)),
                            (876, 46, 64, (232, 164, 92)),
                            (938, 54, 76, (150, 196, 170))])):
        c.rect(sx - 128, 300, sx + 128, 318, WOOD, INK, 4, radius=5)
        for jx, jw, jh, col in jars:
            jar(c, jx, 300, jw, jh, col, WOOD_D)
    # menu boards
    for bx, rows in ((118, 4), (906, 4)):
        c.rect(bx - 62, 352, bx + 62, 352 + rows * 42 + 22, (250, 236, 200),
               INK, 5, radius=8)
        c.rect(bx - 62, 352, bx + 62, 390, RED, INK, 4, radius=8)
        c.text(bx, 371, "MENU", 24, CREAM)
        for r in range(rows):
            yy = 416 + r * 42
            c.circle(bx - 38, yy, 11, (255, 190, 110), INK, 3)
            c.line([(bx - 16, yy - 6), (bx + 38, yy - 6)], (120, 84, 60), 5)
            c.line([(bx - 16, yy + 8), (bx + 22, yy + 8)], (170, 130, 96), 4)
    # hanging utensils right of the chef
    for ux, kind in ((742, "ladle"), (786, "whisk")):
        c.line([(ux, 150), (ux, 196)], INK, 5)
        if kind == "ladle":
            c.line([(ux, 196), (ux, 262)], (190, 196, 204), 8)
            c.circle(ux, 282, 24, (210, 216, 224), INK, 4)
            c.circle(ux - 6, 274, 9, (255, 255, 255, 190))
        else:
            for a in (-0.5, -0.25, 0, 0.25, 0.5):
                c.line([(ux, 196), (ux + math.sin(a) * 34, 252),
                        (ux + math.sin(a) * 12, 292)], (190, 196, 204), 4)
    glow(c, 128, 205, 210, alpha=95)
    glow(c, 896, 205, 210, alpha=95)
    lantern(c, 128, 205, 62)
    lantern(c, 896, 205, 62)


def pot(c, cx, cy):
    """The one big ramen pot, bubbling on its burner."""
    glow(c, cx, cy - 30, 230, (255, 150, 70), 80)
    # burner flames
    for i in range(-3, 4):
        fx = cx + i * 34
        c.poly([(fx - 15, cy + 118), (fx, cy + 74 + abs(i) * 6),
                (fx + 15, cy + 118)], (255, 140, 50, 230))
        c.poly([(fx - 8, cy + 118), (fx, cy + 92 + abs(i) * 5),
                (fx + 8, cy + 118)], (255, 214, 110, 240))
    c.rect(cx - 128, cy + 112, cx + 128, cy + 136, (52, 52, 60), INK, 5,
           radius=8)
    # body
    c.poly([(cx - 132, cy - 46), (cx + 132, cy - 46),
            (cx + 112, cy + 112), (cx - 112, cy + 112)],
           (74, 84, 96), INK, 6)
    c.poly([(cx - 132, cy - 46), (cx - 60, cy - 46),
            (cx - 52, cy + 112), (cx - 112, cy + 112)],
           (104, 116, 130, 200))
    c.line([(cx - 126, cy + 6), (cx + 126, cy + 6)], (52, 60, 70), 7)
    c.line([(cx - 120, cy + 58), (cx + 120, cy + 58)], (52, 60, 70), 7)
    for sgn in (-1, 1):  # side handles
        c.arc(cx + sgn * 132 - 26, cy - 26, cx + sgn * 132 + 26, cy + 34,
              270 if sgn > 0 else 90, 90 if sgn > 0 else 270, INK, 10)
    # broth surface with bubbles and floating greens, inside a steel rim
    c.ellipse(cx - 138, cy - 72, cx + 138, cy - 6, (96, 106, 118), INK, 6)
    c.ellipse(cx - 124, cy - 74, cx + 124, cy - 18, (255, 176, 78), INK, 5)
    c.ellipse(cx - 104, cy - 68, cx + 30, cy - 30, (255, 212, 124, 210))
    for _ in range(22):
        bx = cx + random.uniform(-108, 108)
        by = cy - 46 + random.uniform(-20, 20) * (1 - abs(bx - cx) / 150)
        c.circle(bx, by, random.uniform(4, 11), (255, 226, 160, 220),
                 (210, 130, 50), 2)
    for _ in range(14):
        c.circle(cx + random.uniform(-100, 100), cy - 46 + random.uniform(-16, 16),
                 4.5, (86, 178, 84))
    steam(c, cx - 66, cy - 82, 150, 19, 225, 18)
    steam(c, cx + 8, cy - 86, 185, 22, 240, -14)
    steam(c, cx + 76, cy - 80, 138, 17, 210, 12)


def counter(c):
    # counter top in shallow perspective, then the wooden front
    c.poly([(0, 768), (W, 768), (W, 824), (0, 824)], (196, 128, 76), INK, 5)
    c.poly([(0, 768), (W, 768), (W, 788), (0, 788)], (232, 168, 104))
    for x in range(40, W, 120):
        c.line([(x, 796), (x + 70, 796)], (150, 92, 52, 160), 4)
    c.rect(0, 824, W, W, WOOD, INK, 5)
    for x in range(0, W + 1, 128):
        c.line([(x, 824), (x, W)], WOOD_D, 6)
        c.line([(x + 7, 824), (x + 7, W)], (196, 128, 76, 150), 3)
    c.rect(0, 824, W, 852, WOOD_D)
    # red banner with a bowl emblem on the counter front
    c.rect(362, 866, 662, 958, RED, INK, 5, radius=12)
    c.text(512, 898, "RAMEN", 46, CREAM)
    c.arc(452, 908, 572, 958, 0, 180, CREAM, 7)
    c.line([(442, 933), (582, 933)], CREAM, 7)
    steam(c, 492, 926, 26, 7, 230, 5)
    steam(c, 532, 926, 30, 7, 230, -5)
    # clock and open sign dressing the counter front
    c.circle(292, 912, 44, CREAM, INK, 6)
    for a in range(0, 360, 30):
        c.line([(292 + 34 * math.cos(math.radians(a)),
                 912 + 34 * math.sin(math.radians(a))),
                (292 + 39 * math.cos(math.radians(a)),
                 912 + 39 * math.sin(math.radians(a)))], INK, 4)
    c.line([(292, 912), (292, 884)], INK, 6)
    c.line([(292, 912), (314, 924)], RED, 6)
    c.circle(292, 912, 6, RED, INK, 3)
    c.rect(672, 874, 788, 950, (250, 236, 200), INK, 5, radius=10)
    c.text(730, 900, "OPEN", 34, RED)
    c.line([(692, 926), (768, 926)], (150, 116, 84), 5)
    c.line([(704, 940), (756, 940)], (180, 146, 110), 4)
    # stools peeking at the bottom corners
    for sx in (118, 906):
        c.ellipse(sx - 92, 940, sx + 92, 992, (178, 64, 52), INK, 6)
        c.ellipse(sx - 92, 940, sx + 92, 978, (214, 92, 72))
        c.rect(sx - 14, 982, sx + 14, 1024, (70, 46, 34), INK, 4)


def chef_body(c):
    """Mantle, apron and face — arms are drawn separately around it."""
    # mantle with shaded sides and a glossy crown (shading clipped inside)
    shade = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse(box(292, 138, 470, 640), fill=CORAL_D + (120,))
    sd.ellipse(box(566, 150, 732, 620), fill=CORAL_D + (90,))
    sd.ellipse(box(360, 168, 560, 330), fill=CORAL_L + (170,))
    mask = Image.new("L", c.img.size, 0)
    ImageDraw.Draw(mask).ellipse(box(292, 138, 732, 640), fill=255)
    base = c.img.convert("RGBA")
    base.paste(Image.new("RGBA", c.img.size, CORAL + (255,)), (0, 0), mask)
    base.paste(shade, (0, 0), Image.composite(
        shade.split()[3], Image.new("L", c.img.size, 0), mask))
    c.img = base.convert("RGB")
    c.d = ImageDraw.Draw(c.img, "RGBA")
    c.ellipse(292, 138, 732, 640, (0, 0, 0, 0), INK, 7)
    for sx, sy, sr in ((392, 226, 13), (636, 210, 16), (668, 300, 11),
                       (352, 330, 10), (612, 168, 9)):
        c.circle(sx, sy, sr, (255, 190, 150, 160))
    # apron: narrower than the mantle, striped, pocket above the bowls
    c.poly([(414, 538), (610, 538), (640, 800), (384, 800)],
           (250, 240, 218), INK, 6)
    c.poly([(414, 538), (472, 538), (456, 800), (384, 800)],
           (232, 216, 188, 200))
    for sx in (486, 512, 538):
        c.line([(sx, 548), (sx - 6, 796)], (226, 204, 172, 170), 5)
    c.line([(414, 538), (610, 538)], RED, 10)
    c.rect(458, 606, 566, 688, (250, 240, 218), (170, 140, 104), 5, radius=10)
    c.circle(512, 642, 24, (255, 190, 110), INK, 4)
    c.arc(492, 632, 532, 656, 0, 180, INK, 5)
    c.line([(488, 644), (536, 644)], INK, 5)
    # neckerchief knot tucked above the apron bib
    c.poly([(466, 500), (558, 500), (512, 562)], TEAL, INK, 5)
    c.circle(512, 512, 16, (18, 92, 100), INK, 4)
    # ---- face: focused, glancing left at the pot ----
    for ex, sgn in ((440, -1), (584, 1)):
        c.ellipse(ex - 46, 356, ex + 46, 452, (255, 252, 244), INK, 6)
        c.circle(ex - 20, 400, 25, (52, 34, 30))
        c.circle(ex - 20, 400, 25, (0, 0, 0, 0), INK, 3)
        c.circle(ex - 28, 390, 9, (255, 255, 255))
        c.circle(ex - 9, 412, 4.5, (255, 255, 255))
        # determined brow slanting down toward the middle, below the band
        c.line([(ex - sgn * 54, 342), (ex + sgn * 42, 366)], INK, 13)
    # rosy cheeks + freckles
    for cx in (372, 652):
        c.ellipse(cx - 42, 446, cx + 42, 492, (255, 120, 104, 170))
    for fx, fy in ((398, 452), (418, 462), (606, 462), (626, 452)):
        c.circle(fx, fy, 4, CORAL_D)
    # small open mouth of concentration, tongue tip out
    c.ellipse(480, 446, 544, 498, (122, 44, 40), INK, 6)
    c.ellipse(494, 472, 530, 500, (250, 130, 130), INK, 3)
    c.rect(488, 446, 536, 462, (255, 252, 244), INK, 3, radius=6)
    # sweat drop of effort
    c.poly([(694, 330), (716, 376), (672, 376)], (150, 216, 240), INK, 4)
    c.circle(694, 368, 13, (150, 216, 240))
    c.circle(688, 362, 4.5, (255, 255, 255))
    # ---- hachimaki headband with knot and flying tails ----
    c.poly([(324, 288), (700, 258), (708, 322), (332, 354)],
           (252, 248, 238), INK, 6)
    c.poly([(324, 288), (700, 258), (704, 288), (328, 318)],
           (255, 255, 255, 190))
    c.circle(512, 302, 33, RED, INK, 5)
    c.circle(500, 290, 11, (255, 160, 140, 220))
    # short ribbon tails fluttering right of the knot
    c.poly([(698, 282), (786, 252), (772, 306), (702, 316)],
           (252, 248, 238), INK, 5)
    c.poly([(702, 312), (792, 322), (758, 366), (698, 338)],
           (240, 232, 216), INK, 5)
    c.circle(698, 300, 21, (252, 248, 238), INK, 5)


def arms_and_tools(c):
    """Eight arms, eight jobs.  Drawn back-to-front around the body."""
    # 7 (back right): order ticket held high
    tube(c, (650, 470), (800, 380), (884, 420), (902, 512), 34, 20)
    c.poly([(866, 420), (946, 438), (932, 540), (852, 522)],
           (255, 252, 240), INK, 5)
    for i in range(4):
        yy = 458 + i * 20
        c.line([(872, yy), (922 - (i % 2) * 18, yy + 4)], (150, 120, 92), 5)
    c.circle(902, 512, 21, CORAL, INK, 5)
    sparkle(c, 962, 410, 14)

    # 1 (back left): strainer of noodles lifted from the pot
    tube(c, (372, 460), (250, 380), (196, 420), (196, 500), 34, 20)
    noodles_hanging(c, 196, 512, 600, 66, 10)
    c.arc(140, 470, 252, 548, 0, 180, (190, 196, 204), 9)
    for i in range(-2, 3):
        c.line([(196 + i * 20, 512), (196 + i * 15, 540)], (160, 168, 178), 3.5)
    c.line([(196, 500), (196, 470)], WOOD_D, 13)
    c.circle(196, 500, 21, CORAL, INK, 5)
    for dx, dy in ((-38, 566), (30, 590), (52, 548)):
        c.poly([(196 + dx, dy), (204 + dx, dy + 20), (188 + dx, dy + 20)],
               (255, 196, 110, 235))

    # 5 (right): seasoning shaker sprinkling a bowl
    tube(c, (668, 540), (790, 500), (742, 560), (700, 596), 32, 19)
    c.rect(676, 548, 724, 612, (240, 240, 244), INK, 5, radius=10)
    c.rect(676, 548, 724, 572, RED, INK, 4, radius=8)
    for i in range(3):
        c.circle(688 + i * 12, 560, 3.2, INK)
    c.circle(700, 596, 20, CORAL, INK, 5)
    for i in range(14):
        sx = 700 + random.uniform(-46, 46)
        sy = 622 + random.uniform(0, 52)
        c.circle(sx, sy, 3.4, (70, 60, 54))
        c.circle(sx + 9, sy + 12, 2.6, (196, 70, 50))

    # 2 (left): ladle pouring broth in a golden stream
    tube(c, (356, 540), (268, 540), (300, 620), (348, 632), 32, 19)
    c.line([(348, 632), (392, 592)], WOOD_D, 12)
    c.circle(404, 586, 30, (120, 74, 44), INK, 5)
    c.ellipse(380, 562, 428, 592, (255, 190, 92), INK, 4)
    c.circle(348, 632, 20, CORAL, INK, 5)
    stream = [(424 + math.sin(t * 9) * 3, 596 + t * 92)
              for t in [i / 12 for i in range(13)]]
    c.line(stream, (255, 176, 78, 235), 11)
    c.line(stream, (255, 222, 140, 235), 5)
    for dx in (-16, 0, 16):
        c.circle(424 + dx, 694, 5, (255, 196, 110))

    # 6 (right): chopsticks lifting a tall noodle pull
    tube(c, (664, 612), (800, 620), (838, 560), (846, 492), 32, 19)
    noodles_hanging(c, 846, 492, 660, 58, 9)
    c.line([(846, 492), (916, 414)], WOOD_D, 9)
    c.line([(858, 500), (938, 440)], WOOD_D, 9)
    c.circle(846, 492, 20, CORAL, INK, 5)
    steam(c, 818, 640, 90, 13, 200, -12)

    # 3 (left): tray with a finished bowl, served toward the viewer
    tube(c, (366, 626), (250, 680), (176, 700), (128, 742), 32, 19)
    c.ellipse(28, 726, 238, 762, (90, 58, 40), INK, 5)
    c.ellipse(40, 728, 226, 754, (128, 84, 54))
    bowl(c, 133, 700, 150, body=(196, 64, 56), steam_h=74)
    c.circle(128, 742, 20, CORAL, INK, 5)

    # 8 (right): ringing the service bell
    tube(c, (656, 686), (780, 730), (852, 716), (892, 742), 32, 19)
    c.ellipse(852, 756, 952, 782, (120, 84, 40), INK, 5)
    c.arc(862, 700, 942, 782, 180, 360, GOLD, 8)
    c.poly([(862, 756), (942, 756), (928, 706), (876, 706)], GOLD, INK, 5)
    c.ellipse(878, 712, 916, 744, (255, 226, 150, 220))
    c.circle(902, 700, 11, (150, 100, 44), INK, 4)
    c.circle(892, 742, 20, CORAL, INK, 5)
    for r in (34, 52):
        c.arc(902 - r, 716 - r, 902 + r, 716 + r, 215, 325,
              (255, 224, 140, 230), 6)

    # 4 (front left): towel wiping the counter in a swirl
    tube(c, (420, 716), (330, 770), (300, 800), (268, 796), 30, 18)
    c.poly([(214, 772), (322, 764), (330, 820), (222, 828)],
           (168, 216, 228), INK, 5)
    c.line([(226, 790), (322, 782)], (110, 170, 196), 6)
    c.line([(230, 808), (326, 800)], (110, 170, 196), 6)
    c.circle(268, 796, 19, CORAL, INK, 5)
    c.arc(196, 748, 344, 848, 200, 330, (255, 255, 255, 170), 6)


def front_tools(c):
    """Arms 2, 4, 5 and 8 redrawn in front of apron and counter so all
    eight jobs read at a glance."""
    # 2: ladle arm across the apron's left edge, broth streaming down
    tube(c, (404, 596), (322, 612), (318, 662), (356, 656), 30, 18)
    c.line([(356, 656), (398, 606)], WOOD_D, 12)
    c.circle(410, 598, 29, (120, 74, 44), INK, 5)
    c.ellipse(387, 576, 433, 604, (255, 190, 92), INK, 4)
    c.circle(356, 656, 19, CORAL, INK, 5)
    stream = [(430 + math.sin(t * 9) * 3, 610 + t * 80)
              for t in [i / 12 for i in range(13)]]
    c.line(stream, (255, 176, 78, 235), 11)
    c.line(stream, (255, 222, 140, 235), 5)
    for dx in (-15, 0, 15):
        c.circle(430 + dx, 696, 5, (255, 196, 110))
    # 5: seasoning arm across the apron's right edge
    tube(c, (624, 592), (716, 566), (726, 612), (700, 622), 30, 18)
    c.rect(676, 556, 726, 624, (240, 240, 244), INK, 5, radius=12)
    c.rect(682, 592, 720, 618, (96, 66, 50), None, 1, radius=8)
    c.rect(676, 556, 726, 582, RED, INK, 4, radius=8)
    for i in range(3):
        c.circle(689 + i * 12, 569, 3.2, INK)
    c.circle(701, 600, 7, GOLD, INK, 2)
    c.circle(700, 622, 19, CORAL, INK, 5)
    for i in range(16):
        sx = 700 + random.uniform(-48, 48)
        sy = 634 + random.uniform(0, 50)
        c.circle(sx, sy, 3.4, (70, 60, 54))
        c.circle(sx + 9, sy + 12, 2.6, (196, 70, 50))
    # 4: towel arm reaching onto the counter top, mid-wipe swirl
    tube(c, (420, 756), (348, 798), (308, 810), (272, 800), 23, 15)
    c.poly([(216, 776), (326, 768), (334, 822), (224, 830)],
           (168, 216, 228), INK, 5)
    c.line([(228, 794), (326, 786)], (110, 170, 196), 6)
    c.line([(232, 812), (330, 804)], (110, 170, 196), 6)
    c.circle(272, 800, 18, CORAL, INK, 5)
    c.arc(198, 752, 348, 852, 200, 330, (255, 255, 255, 170), 6)
    # 8: bell at the counter's right end, ringing (arm drawn earlier,
    # behind the bowls, so only hand and bell sit in front)
    c.ellipse(906, 762, 992, 786, (120, 84, 40), INK, 5)
    c.poly([(916, 764), (982, 764), (968, 716), (930, 716)], GOLD, INK, 5)
    c.ellipse(932, 722, 962, 750, (255, 226, 150, 220))
    c.circle(949, 710, 10, (150, 100, 44), INK, 4)
    c.circle(928, 752, 18, CORAL, INK, 5)
    for r in (32, 50):
        c.arc(949 - r, 728 - r, 949 + r, 728 + r, 215, 325,
              (255, 224, 140, 230), 6)


def counter_props(c):
    # bowls waiting on the counter (broth stream lands in the left one)
    bowl(c, 424, 700, 168, body=(38, 92, 110), steam_h=64)
    bowl(c, 700, 702, 176, body=(196, 64, 56), steam_h=58)
    bowl(c, 846, 690, 164, body=(52, 128, 92), steam_h=0)
    # stacked spare bowls + chopstick cup + soy bottle
    for i in range(3):
        yy = 742 - i * 26
        c.poly([(566, yy), (646, yy), (630, yy + 30), (582, yy + 30)],
               (240, 236, 224), INK, 4)
        c.line([(574, yy + 12), (638, yy + 12)], RED, 5)
    c.rect(286, 706, 326, 766, TEAL, INK, 5, radius=8)
    for i, tilt in enumerate((-14, -5, 5, 14)):
        c.line([(306, 712), (306 + tilt, 646)], WOOD_D, 6)
    c.rect(606, 692, 640, 766, (70, 40, 34), INK, 5, radius=9)
    c.rect(616, 668, 630, 694, RED, INK, 4, radius=4)
    c.rect(612, 716, 634, 744, CREAM, INK, 3, radius=4)
    # scattered spring onions and a lemon half for colour pops
    for _ in range(10):
        c.circle(random.uniform(300, 760), random.uniform(776, 806), 4.5,
                 (86, 178, 84), (40, 110, 48), 1.2)
    c.circle(782, 792, 20, (255, 226, 110), INK, 4)
    c.circle(782, 792, 13, (255, 244, 170))
    for a in range(0, 360, 60):
        c.line([(782, 792),
                (782 + 12 * math.cos(math.radians(a)),
                 792 + 12 * math.sin(math.radians(a)))], (240, 200, 90), 3)


def customers(c):
    """Two small regulars at the counter corners, seen from behind."""
    # cat, bottom left, ears up over the counter front
    c.poly([(40, 946), (58, 856), (116, 916)], (250, 168, 84), INK, 6)
    c.poly([(182, 946), (164, 856), (106, 916)], (250, 168, 84), INK, 6)
    c.poly([(58, 926), (68, 884), (100, 916)], (255, 170, 170))
    c.poly([(164, 926), (154, 884), (122, 916)], (255, 170, 170))
    c.ellipse(26, 902, 198, 1044, (250, 168, 84), INK, 6)
    for sx in (74, 111, 148):
        c.line([(sx, 910), (sx, 944)], (214, 120, 52), 9)
    c.poly([(48, 1024), (176, 1024), (160, 966), (64, 966)], (52, 128, 92), INK, 5)
    # frog, bottom right, one arm raised for another bowl
    c.ellipse(828, 896, 992, 1040, (104, 196, 110), INK, 6)
    for ex in (872, 948):
        c.circle(ex, 894, 26, (104, 196, 110), INK, 5)
        c.circle(ex, 894, 12, (255, 252, 244), INK, 3)
        c.circle(ex, 894, 5, INK)
    c.ellipse(872, 946, 948, 996, (190, 232, 170, 200))
    tube(c, (842, 962), (806, 928), (798, 896), (806, 866), 19, 12,
         fill=(104, 196, 110), suckers=False)
    c.circle(807, 862, 14, (104, 196, 110), INK, 4)
    sparkle(c, 778, 842, 13)


def motion_marks(c):
    for (x, y, r) in ((286, 300, 13), (742, 356, 11), (330, 640, 10),
                      (700, 300, 9), (150, 640, 10)):
        sparkle(c, x, y, r)
    # dashed swoosh arcs tracing the busiest arms
    for (x0, y0, x1, y1, a0, a1) in ((120, 380, 330, 560, 120, 215),
                                     (690, 380, 920, 600, -35, 55),
                                     (90, 620, 330, 820, 150, 235)):
        for a in range(a0, a1, 14):
            c.arc(x0, y0, x1, y1, a, a + 7, (255, 236, 190, 190), 6)


def main():
    c = Canvas()
    background(c)
    pot(c, 196, 612)
    # back arms first, then body, then the front arms over the apron edge
    arms_and_tools(c)
    chef_body(c)
    # redraw the two front-most hands/tools so they sit over the apron
    c.circle(268, 796, 19, CORAL, INK, 5)
    counter(c)
    # bell arm slips behind the counter bowls toward the bell
    tube(c, (640, 724), (782, 752), (882, 746), (928, 752), 23, 15)
    counter_props(c)
    front_tools(c)
    # serving tray and bell sit on the counter: redraw their bowls/bell tops
    bowl(c, 133, 700, 150, body=(196, 64, 56), steam_h=74)
    c.ellipse(28, 726, 238, 762, (90, 58, 40), INK, 5)
    c.circle(128, 742, 20, CORAL, INK, 5)
    customers(c)
    motion_marks(c)
    glow(c, 512, 430, 470, (255, 170, 90), 42)
    # gentle vignette to focus the chef
    vig = Image.new("L", c.img.size, 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -260, W + 260, W + 260), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(sc(90)))
    dark = Image.new("RGBA", c.img.size, (26, 10, 8, 120))
    c.img = Image.composite(c.img.convert("RGBA"), dark, vig).convert("RGB")
    out = c.img.resize((W, W), Image.LANCZOS)
    out.save("entry.png", optimize=True)
    print("wrote entry.png", out.size)


if __name__ == "__main__":
    main()
