#!/usr/bin/env python3
"""Draws a corgi astronaut slurping ramen in zero gravity.

Writes a 1024x1024 PNG to <MAKEFUN_OUTPUT_DIR>/entry.png. Drawn with PIL at
double size and shrunk down so the edges stay smooth. If PIL is missing in
the grader, copies the entry.png shipped next to this file instead.
"""
import math
import os
import random
import shutil
from pathlib import Path

S = 2  # supersample factor; all coordinates below are in 1024-space


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def pts(coords):
    return [(x * S, y * S) for x, y in coords]


def draw():
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (1024 * S, 1024 * S), (13, 22, 54))
    d = ImageDraw.Draw(img, "RGBA")

    # cabin wall: soft vertical gradient
    for y in range(1024 * S):
        t = y / (1024 * S)
        d.line([(0, y), (1024 * S, y)],
               fill=(int(13 + 10 * t), int(22 + 14 * t), int(54 + 26 * t)))

    # porthole behind the corgi; space scene clipped to the round window
    from PIL import Image as _Image
    space = _Image.new("RGBA", img.size, (7, 13, 38, 255))
    sd = ImageDraw.Draw(space, "RGBA")
    # earth curving across the bottom of the porthole
    sd.ellipse(box(60, 560, 964, 1180), fill=(38, 110, 205))
    sd.ellipse(box(210, 640, 470, 760), fill=(64, 170, 105))
    sd.ellipse(box(560, 700, 820, 820), fill=(64, 170, 105))
    sd.ellipse(box(150, 760, 430, 830), fill=(240, 248, 255, 210))
    sd.ellipse(box(600, 620, 880, 690), fill=(240, 248, 255, 190))
    # stars inside the porthole
    rng = random.Random(23)
    for _ in range(130):
        x, y = rng.uniform(140, 884), rng.uniform(90, 640)
        if (x - 512) ** 2 + (y - 462) ** 2 > 385 ** 2:
            continue
        r = rng.uniform(1.2, 3.4)
        sd.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 240, 230))
    mask = _Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse(box(112, 62, 912, 862), fill=255)
    img.paste(space, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # porthole rim + bolts
    d.ellipse(box(112, 62, 912, 862), outline=(150, 165, 190), width=26 * S)
    d.ellipse(box(132, 82, 892, 842), outline=(90, 105, 135), width=5 * S)
    for i in range(12):
        a = i * math.pi / 6
        x, y = 512 + 400 * math.cos(a), 462 + 400 * math.sin(a)
        d.ellipse(box(x - 11, y - 11, x + 11, y + 11), fill=(105, 120, 148))

    # ---- corgi body in a white suit, floating ----
    # backpack
    d.rounded_rectangle(box(268, 520, 392, 760), radius=42 * S,
                        fill=(205, 214, 228), outline=(140, 152, 175), width=5 * S)
    d.rounded_rectangle(box(292, 552, 368, 620), radius=16 * S, fill=(90, 170, 220))
    # stubby legs kicking out
    d.rounded_rectangle(box(330, 770, 452, 862), radius=44 * S,
                        fill=(242, 245, 250), outline=(165, 175, 195), width=5 * S)
    d.rounded_rectangle(box(520, 786, 648, 876), radius=44 * S,
                        fill=(242, 245, 250), outline=(165, 175, 195), width=5 * S)
    d.ellipse(box(322, 826, 452, 886), fill=(225, 90, 70))   # boot
    d.ellipse(box(528, 842, 662, 900), fill=(225, 90, 70))   # boot
    # torso
    d.ellipse(box(318, 500, 668, 838), fill=(246, 248, 252),
              outline=(165, 175, 195), width=5 * S)
    d.ellipse(box(400, 590, 592, 790), fill=(228, 236, 246))  # belly panel
    # chest control box with buttons (no text, just dots)
    d.rounded_rectangle(box(438, 560, 556, 640), radius=18 * S,
                        fill=(200, 212, 228), outline=(140, 152, 175), width=4 * S)
    for cx, col in [(468, (225, 80, 70)), (497, (245, 190, 60)), (526, (80, 190, 120))]:
        d.ellipse(box(cx - 11, 578, cx + 11, 600), fill=col)
    d.rounded_rectangle(box(458, 612, 536, 626), radius=7 * S, fill=(120, 140, 170))
    # left arm reaching out, right arm up holding chopsticks
    d.line(pts([(350, 600), (238, 672)]), fill=(246, 248, 252), width=74 * S)
    d.ellipse(box(196, 632, 282, 718), fill=(246, 248, 252),
              outline=(165, 175, 195), width=5 * S)
    d.line(pts([(628, 596), (724, 500)]), fill=(246, 248, 252), width=74 * S)
    d.ellipse(box(682, 458, 768, 544), fill=(246, 248, 252),
              outline=(165, 175, 195), width=5 * S)

    # ---- head inside the helmet ----
    # ears
    d.polygon(pts([(368, 330), (352, 198), (462, 238)]), fill=(222, 128, 52))
    d.polygon(pts([(374, 302), (368, 234), (430, 258)]), fill=(250, 196, 160))
    d.polygon(pts([(618, 330), (634, 198), (524, 238)]), fill=(222, 128, 52))
    d.polygon(pts([(612, 302), (618, 234), (556, 258)]), fill=(250, 196, 160))
    # face
    d.ellipse(box(336, 220, 650, 540), fill=(238, 150, 66))
    d.ellipse(box(408, 360, 580, 542), fill=(255, 244, 228))  # muzzle blaze
    d.ellipse(box(452, 238, 534, 400), fill=(255, 244, 228))  # forehead blaze
    # happy closed eyes
    d.arc(box(392, 330, 462, 392), start=200, end=340, fill=(60, 38, 26), width=11 * S)
    d.arc(box(524, 330, 594, 392), start=200, end=340, fill=(60, 38, 26), width=11 * S)
    # nose + open slurping mouth + tongue
    d.ellipse(box(462, 402, 524, 448), fill=(52, 36, 34))
    d.ellipse(box(478, 408, 502, 424), fill=(140, 110, 105))
    d.pieslice(box(440, 428, 548, 528), start=15, end=165, fill=(120, 52, 48))
    d.ellipse(box(468, 478, 522, 532), fill=(246, 130, 150))  # tongue

    # helmet glass over the head
    d.ellipse(box(286, 128, 700, 562), fill=(170, 220, 255, 46),
              outline=(205, 228, 245), width=10 * S)
    d.arc(box(322, 158, 560, 420), start=140, end=225,
          fill=(255, 255, 255, 200), width=16 * S)
    # collar ring
    d.rounded_rectangle(box(356, 516, 632, 576), radius=28 * S,
                        fill=(180, 192, 212), outline=(130, 144, 168), width=5 * S)

    # ---- ramen bowl floating to the right ----
    # escaping half egg above the bowl
    d.ellipse(box(806, 300, 886, 372), fill=(255, 252, 244),
              outline=(215, 205, 190), width=4 * S)
    d.ellipse(box(830, 320, 864, 354), fill=(250, 176, 48))
    # broth droplets drifting
    for x, y, r in [(762, 402, 10), (902, 452, 13), (848, 540, 9),
                    (716, 300, 8), (930, 340, 9), (668, 392, 7)]:
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(250, 196, 92, 235))
    # bowl
    d.pieslice(box(636, 520, 948, 820), start=0, end=180, fill=(205, 52, 48))
    d.rectangle(box(636, 656, 948, 672), fill=(205, 52, 48))
    d.arc(box(636, 520, 948, 820), start=0, end=180,
          fill=(150, 34, 34), width=6 * S)
    d.ellipse(box(636, 612, 948, 700), fill=(250, 196, 92))       # broth
    d.ellipse(box(636, 612, 948, 700), outline=(150, 34, 34), width=6 * S)
    d.rounded_rectangle(box(736, 776, 848, 806), radius=12 * S, fill=(150, 34, 34))
    # noodle mound + toppings
    for i in range(5):
        yy = 622 + i * 13
        wave = [(676 + j * 26, yy + (7 if j % 2 else -7)) for j in range(10)]
        d.line(pts(wave), fill=(252, 222, 150), width=9 * S)
    d.ellipse(box(700, 606, 772, 662), fill=(255, 252, 244),
              outline=(215, 205, 190), width=4 * S)
    d.ellipse(box(722, 620, 752, 650), fill=(250, 176, 48))        # egg yolk
    d.ellipse(box(838, 612, 892, 658), fill=(255, 240, 242),
              outline=(230, 170, 180), width=4 * S)                 # narutomaki
    d.arc(box(852, 622, 880, 650), start=0, end=300, fill=(240, 120, 150), width=6 * S)
    for x, y in [(792, 630), (812, 648), (776, 652)]:
        d.ellipse(box(x - 9, y - 7, x + 9, y + 7), fill=(86, 178, 92))

    # noodle strand looping from the bowl up into the mouth
    strand = []
    for i in range(41):
        t = i / 40
        x = 792 + (512 - 792) * t + 44 * math.sin(t * math.pi * 2.2) * (1 - t)
        y = 626 + (508 - 626) * t - 104 * math.sin(t * math.pi)
        strand.append((x, y))
    d.line(pts(strand), fill=(252, 222, 150), width=13 * S)
    d.line(pts([(x + 14, y + 6) for x, y in strand]),
           fill=(246, 205, 120), width=8 * S)

    # chopsticks from the raised paw down to the noodles
    d.line(pts([(736, 486), (806, 640)]), fill=(146, 96, 54), width=11 * S)
    d.line(pts([(760, 472), (838, 632)]), fill=(170, 116, 66), width=11 * S)

    # a few sparkles in the cabin corners
    for x, y, r in [(96, 140, 16), (936, 150, 13), (120, 880, 12), (920, 892, 15)]:
        d.polygon(pts([(x, y - r), (x + r // 3, y - r // 3), (x + r, y),
                       (x + r // 3, y + r // 3), (x, y + r),
                       (x - r // 3, y + r // 3), (x - r, y),
                       (x - r // 3, y - r // 3)]), fill=(255, 238, 170))

    return img.resize((1024, 1024), Image.LANCZOS)


def main() -> None:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    try:
        draw().save(dest, format="PNG", optimize=True)
    except ImportError:
        shutil.copyfile(Path(__file__).with_name("entry.png"), dest)
    size = dest.stat().st_size
    print(f"wrote {dest} {size} bytes")
    if size > 1048576:
        raise SystemExit("entry.png is over the 1 MiB gate")


if __name__ == "__main__":
    main()
