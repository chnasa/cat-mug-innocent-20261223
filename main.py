#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

One square picture, drawn from scratch with PIL: a grey tuxedo cat sits
under an interrogation spotlight with both front paws raised in surrender,
wide innocent eyes on the viewer, beside a big red mug lying on its side
with coffee spilled across the rug. Deterministic, no network, no assets.
Writes /output/entry.png (1024x1024, well under 1 MiB).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor: draw at 2048, downscale to 1024
W = 1024 * S


def P(*pts):
    return [(x * S, y * S) for x, y in pts]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


NAVY_TOP = (18, 24, 48)
NAVY_BOT = (38, 44, 78)
FLOOR = (52, 48, 74)
RUG = (96, 62, 84)
RUG_RING = (128, 84, 104)
GREY = (118, 124, 140)
GREY_DARK = (84, 90, 108)
GREY_LIGHT = (150, 156, 172)
CREAM = (246, 240, 228)
INK = (26, 24, 38)
PINK = (240, 150, 160)
RED = (206, 52, 58)
RED_DARK = (158, 34, 44)
COFFEE = (74, 42, 26)
COFFEE_LIGHT = (122, 78, 44)
GOLD = (250, 205, 110)


def gradient(img):
    px = img.load()
    for y in range(W):
        t = y / W
        c = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t)
                  for i in range(3))
        for x in range(0, W, 8):
            for dx in range(8):
                px[x + dx, y] = c


def blob(d, cx, cy, rx, ry, wobble, phase, fill):
    pts = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        r = 1 + wobble * math.sin(3 * a + phase) + 0.5 * wobble * math.sin(5 * a + phase * 2)
        pts.append(((cx + rx * r * math.cos(a)) * S,
                    (cy + ry * r * math.sin(a)) * S))
    d.polygon(pts, fill=fill)


def main():
    img = Image.new("RGB", (W, W), NAVY_TOP)
    gradient(img)
    d = ImageDraw.Draw(img, "RGBA")

    # wall panels + floor
    d.rectangle(box(0, 700, 1024, 1024), fill=FLOOR)
    d.line(P((0, 700), (1024, 700)), fill=(70, 66, 96), width=6 * S)
    for x in (128, 896):
        d.line(P((x, 60), (x, 700)), fill=(30, 36, 64), width=5 * S)

    # crooked framed fish picture — also "not the cat's doing"
    frame = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle(box(92, 120, 372, 400), radius=14 * S,
                         fill=(240, 228, 200), outline=(120, 84, 52), width=16 * S)
    fd.ellipse(box(150, 218, 300, 312), fill=(96, 168, 190))
    fd.polygon(P((292, 265), (348, 222), (348, 308)), fill=(70, 140, 168))
    fd.ellipse(box(182, 242, 204, 264), fill=INK)
    fd.arc(box(196, 252, 246, 302), 300, 60, fill=INK, width=6 * S)
    frame = frame.rotate(7, center=(232 * S, 260 * S), resample=Image.BICUBIC)
    img.paste(Image.alpha_composite(img.convert("RGBA"), frame).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # hanging lamp + spotlight cone
    d.line(P((600, 0), (600, 92)), fill=INK, width=7 * S)
    d.polygon(P((548, 150), (652, 150), (622, 92), (578, 92)), fill=(34, 36, 54),
              outline=INK)
    d.ellipse(box(572, 132, 628, 168), fill=GOLD)
    cone = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cone)
    cd.polygon(P((600, 150), (210, 900), (990, 900)), fill=(255, 226, 160, 88))
    cone = cone.filter(ImageFilter.GaussianBlur(18 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), cone).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # round rug under the suspect
    d.ellipse(box(190, 742, 980, 1006), fill=RUG)
    d.ellipse(box(232, 766, 938, 982), outline=RUG_RING, width=10 * S)
    d.ellipse(box(300, 796, 870, 952), outline=RUG_RING, width=6 * S)

    # ---- coffee spill (drawn before cat/mug so they sit in it) ----
    blob(d, 350, 918, 300, 66, 0.10, 1.2, COFFEE)
    blob(d, 350, 910, 268, 54, 0.10, 1.2, COFFEE_LIGHT)
    blob(d, 300, 892, 180, 36, 0.12, 2.0, COFFEE)
    for (x, y, r) in [(105, 858, 16), (620, 940, 13), (688, 905, 9), (70, 930, 11)]:
        d.ellipse(box(x - r, y - r // 2, x + r, y + r // 2), fill=COFFEE)
    d.arc(box(150, 862, 430, 946), 200, 320, fill=(255, 230, 190), width=7 * S)
    d.arc(box(380, 884, 580, 952), 210, 300, fill=(255, 230, 190), width=5 * S)

    # ---- cat: tail curled around the base ----
    d.arc(box(470, 760, 940, 985), 15, 195, fill=GREY_DARK, width=52 * S)
    d.arc(box(470, 760, 940, 985), 15, 195, fill=GREY, width=38 * S)
    for a in (40, 75, 110, 145):
        x = 705 + 235 * math.cos(math.radians(a))
        y = 872 + 112 * math.sin(math.radians(a))
        d.line(P((x - 10, y - 14), (x + 10, y + 14)), fill=GREY_DARK, width=12 * S)

    # haunches + body (sitting upright, prim)
    d.ellipse(box(492, 640, 918, 962), fill=GREY, outline=INK, width=7 * S)
    d.ellipse(box(540, 470, 870, 900), fill=GREY, outline=INK, width=7 * S)
    d.polygon(P((705, 540), (612, 700), (640, 905), (770, 905), (798, 700)),
              fill=CREAM)
    d.ellipse(box(618, 520, 792, 760), fill=CREAM)
    for cx in (575, 835):
        d.ellipse(box(cx - 72, 884, cx + 72, 958), fill=CREAM, outline=INK, width=6 * S)
        for dx in (-30, 0, 30):
            d.line(P((cx + dx, 906), (cx + dx, 936)), fill=INK, width=5 * S)

    # raised front legs (surrender!) — arms up beside the head
    for (sx, ex) in [(585, 468), (825, 942)]:
        d.line(P((sx, 620), (ex, 392)), fill=GREY, width=86 * S)
        d.line(P((sx, 620), (ex, 392)), fill=GREY_LIGHT, width=58 * S)
    for cx in (462, 948):
        d.ellipse(box(cx - 58, 306, cx + 58, 424), fill=CREAM, outline=INK, width=7 * S)
        d.ellipse(box(cx - 26, 356, cx + 26, 404), fill=PINK)
        for dx, dy in [(-38, 330), (0, 318), (38, 330)]:
            d.ellipse(box(cx + dx - 13, dy - 13, cx + dx + 13, dy + 13), fill=PINK)
    # coffee smudge on the left raised paw — the evidence
    d.ellipse(box(420, 372, 478, 416), fill=COFFEE)
    d.ellipse(box(434, 382, 462, 406), fill=COFFEE_LIGHT)

    # ---- head: big, round, devastatingly innocent ----
    d.polygon(P((560, 330), (540, 168), (672, 252)), fill=GREY, outline=INK)
    d.polygon(P((850, 330), (870, 168), (738, 252)), fill=GREY, outline=INK)
    d.polygon(P((578, 300), (568, 212), (640, 262)), fill=PINK)
    d.polygon(P((832, 300), (842, 212), (770, 262)), fill=PINK)
    d.ellipse(box(508, 220, 902, 612), fill=GREY, outline=INK, width=8 * S)
    for dx in (-72, 0, 72):
        d.line(P((705 + dx, 238), (705 + dx, 300)), fill=GREY_DARK, width=16 * S)
    d.ellipse(box(592, 428, 818, 600), fill=CREAM)
    d.arc(box(560, 300, 680, 372), 200, 335, fill=INK, width=11 * S)
    d.arc(box(730, 300, 850, 372), 205, 340, fill=INK, width=11 * S)
    for cx in (620, 790):
        d.ellipse(box(cx - 58, 340, cx + 58, 478), fill=(255, 255, 255),
                  outline=INK, width=7 * S)
        d.ellipse(box(cx - 34, 374, cx + 34, 462), fill=(46, 120, 92))
        d.ellipse(box(cx - 19, 390, cx + 19, 450), fill=INK)
        d.ellipse(box(cx - 22, 382, cx + 2, 406), fill=(255, 255, 255))
        d.ellipse(box(cx + 8, 428, cx + 22, 442), fill=(255, 255, 255))
    d.polygon(P((682, 478), (728, 478), (705, 504)), fill=(214, 96, 110),
              outline=INK)
    d.ellipse(box(684, 516, 726, 562), fill=(120, 52, 62), outline=INK, width=6 * S)
    d.ellipse(box(694, 540, 716, 558), fill=PINK)
    for (x0, y0, x1, y1) in [(600, 492, 452, 462), (600, 518, 458, 524),
                             (600, 542, 478, 584), (810, 492, 958, 462),
                             (810, 518, 952, 524), (810, 542, 932, 584)]:
        d.line(P((x0, y0), (x1, y1)), fill=CREAM, width=6 * S)
    # the one betraying coffee drop on the chin
    d.polygon(P((748, 566), (732, 606), (764, 606)), fill=COFFEE)
    d.ellipse(box(730, 594, 766, 626), fill=COFFEE)
    d.ellipse(box(738, 600, 750, 614), fill=COFFEE_LIGHT)

    # tilted golden halo — innocence, obviously
    halo = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse(box(588, 128, 822, 196), outline=(250, 205, 110, 255), width=17 * S)
    hd.ellipse(box(588, 128, 822, 196), outline=(255, 236, 180, 255), width=7 * S)
    halo = halo.rotate(9, center=(705 * S, 162 * S), resample=Image.BICUBIC)
    img.paste(Image.alpha_composite(img.convert("RGBA"), halo).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- the mug: big, red, unmistakably knocked over (foreground left) ----
    # body lying on its side, mouth facing right toward the spill
    d.rounded_rectangle(box(96, 716, 392, 902), radius=42 * S, fill=RED,
                        outline=INK, width=8 * S)
    d.rectangle(box(96, 716, 168, 902), fill=RED_DARK)
    d.ellipse(box(330, 716, 430, 902), fill=(250, 240, 230), outline=INK, width=8 * S)
    d.ellipse(box(352, 742, 414, 876), fill=COFFEE)
    d.ellipse(box(364, 762, 402, 830), fill=COFFEE_LIGHT)
    # handle sticking up
    d.arc(box(150, 618, 330, 770), 180, 360, fill=INK, width=42 * S)
    d.arc(box(150, 618, 330, 770), 180, 360, fill=RED, width=30 * S)
    # cream stripe + paw-print motif on the mug (the irony)
    d.rectangle(box(196, 716, 228, 902), fill=CREAM)
    d.ellipse(box(262, 812, 322, 862), fill=CREAM)
    for dx, dy in [(-38, -34), (-13, -48), (13, -48), (38, -34)]:
        d.ellipse(box(292 + dx - 13, 812 + dy - 13, 292 + dx + 13, 812 + dy + 13),
                  fill=CREAM)
    # shine
    d.line(P((150, 748), (150, 856)), fill=(255, 170, 170), width=14 * S)
    # last drips leaving the mug mouth
    for (x, y) in [(448, 836), (478, 868)]:
        d.polygon(P((x, y - 26), (x - 13, y + 8), (x + 13, y + 8)), fill=COFFEE)
        d.ellipse(box(x - 14, y - 2, x + 14, y + 24), fill=COFFEE)
    # steam curls — it was fresh, your honour
    for cx in (346,):
        pts = []
        for i in range(41):
            t = i / 40
            pts.append(((cx + 26 * math.sin(t * 5.2)) * S, (668 - 128 * t) * S))
        d.line(pts, fill=(220, 228, 245, 190), width=9 * S)

    img = img.resize((1024, 1024), Image.LANCZOS)
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    img.save(out, "PNG", optimize=True)
    print(out, img.size, os.path.getsize(out))


if __name__ == "__main__":
    main()
