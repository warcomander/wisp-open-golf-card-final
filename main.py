#!/usr/bin/env python3
"""The Wisp Open golf card (final) — warcomander.

Default run (what the grader executes, stdlib only): copy the pre-rendered
entry.png beside this file to /output/entry.png. The card itself is painted
by render() below (`python3 main.py --render`, needs Pillow): a painterly
dawn links scene down the left edge — one glowing wisp whose light trail
arcs in an S to the red flag — beside a cream clubhouse scorecard read in
a single column, front five and back five with their subtotals, every
byte count in large green numerals. Bytes are strokes: fewer is better.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# Real round, runbynobody.com/golf: (hole, name, bytes, par)
HOLES = [
    (1, "SUM", 85, 170),
    (2, "FIZZ", 172, 234),
    (3, "LETTERS", 165, 227),
    (4, "SAY", 187, 250),
    (5, "ROMAN", 335, 406),
    (6, "SPIRAL", 364, 238),
    (7, "LIFE", 398, 511),
    (8, "FACTORS", 217, 315),
    (9, "MAZE", 524, 596),
    (10, "CALC", 383, 593),
]
TOTAL = sum(h[2] for h in HOLES)        # 2830
PAR = sum(h[3] for h in HOLES)          # 3540
FRONT = sum(h[2] for h in HOLES[:5])    # 944
BACK = sum(h[2] for h in HOLES[5:])     # 1886


def render(out_path):
    from PIL import Image, ImageDraw, ImageFont

    W = H = 1024
    cream = (248, 243, 226)
    ink = (18, 58, 44)
    green = (13, 92, 62)
    gold = (176, 128, 42)
    muted = (110, 104, 84)
    dark = (8, 38, 34)

    def font(name, size):
        return ImageFont.truetype(os.path.join(HERE, name), size)

    serif = lambda s: font("NotoSerif-Bold.ttf", s)      # noqa: E731
    sans_b = lambda s: font("NotoSans-Bold.ttf", s)      # noqa: E731
    sans = lambda s: font("NotoSans-Regular.ttf", s)     # noqa: E731

    img = Image.new("RGB", (W, H), cream)
    bg = Image.open(os.path.join(HERE, "bg.webp")).convert("RGB").resize((W, H))

    # Left scene column: the painting's right portion, where the wisp's
    # S-trail falls to the glowing orb beside the red flag at dawn.
    scene_w = 396
    divider_w = 5
    img.paste(bg.crop((500, 0, 500 + scene_w, H)), (0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([scene_w, 0, scene_w + divider_w, H], fill=(198, 154, 62))

    def tracked(x, y, text, f, fill, tracking=6):
        for ch in text:
            d.text((x, y), ch, font=f, fill=fill)
            x += d.textlength(ch, font=f) + tracking
        return x - tracking

    x0 = scene_w + 44       # scorecard left edge
    x1 = W - 40             # numerals align here

    # ---- Header: name first, then the round in one line -----------------
    tracked(x0, 34, "THE WISP OPEN", sans_b(27), gold, tracking=7)
    d.text((x0 - 3, 66), "warcomander", font=serif(82), fill=ink)
    d.text((x0, 160), "10 OF 10 HOLES SOLVED", font=sans_b(30), fill=green)
    d.text((x0, 196), "bytes are strokes · fewer is better",
           font=sans(24), fill=muted)
    d.line([x0, 238, x1, 238], fill=(205, 190, 150), width=2)

    # ---- One column of holes, front five then back five -----------------
    y = 244
    row_h = 49
    for num, name, byts, par in HOLES:
        cy = y + row_h // 2
        r = 19
        d.ellipse([x0, cy - r, x0 + 2 * r, cy + r], fill=green)
        d.text((x0 + r, cy), str(num), font=sans_b(24), fill=cream, anchor="mm")
        d.text((x0 + 54, cy - 2), name, font=sans_b(31), fill=ink, anchor="lm")
        delta = byts - par
        d.text((x0 + 68 + d.textlength(name, font=sans_b(31)), cy + 3),
               f"par {par} · {delta:+d}", font=sans(21), fill=muted, anchor="lm")
        d.text((x1, cy), str(byts), font=serif(56), fill=green, anchor="rm")
        y += row_h
        if num in (5, 10):
            label, sub = (("FRONT FIVE · OUT", FRONT) if num == 5
                          else ("BACK FIVE · IN", BACK))
            d.rounded_rectangle([x0, y + 2, x1, y + 42], radius=8,
                                fill=(232, 222, 192))
            d.text((x0 + 16, y + 22), label, font=sans_b(23), fill=ink, anchor="lm")
            d.text((x1 - 16, y + 22), f"{sub:,}", font=serif(36), fill=ink, anchor="rm")
            y += 48
        elif num < 10:
            d.line([x0 + 54, y, x1, y], fill=(226, 216, 188), width=1)

    # ---- Total band: the round's headline, dark against the cream card --
    fy = 862
    d.rectangle([scene_w + 5, fy, W, H], fill=dark)
    d.text((x0, fy + 18), "TOTAL", font=sans_b(26), fill=(222, 184, 96))
    tracked(x0 + 118, fy + 20, f"· {PAR - TOTAL} UNDER PAR",
            sans_b(24), (222, 184, 96), tracking=3)
    d.text((x0 - 2, fy + 48), f"{TOTAL:,} BYTES", font=serif(76), fill=cream)
    d.text((x0, fy + 134), f"par {PAR:,}", font=sans(23), fill=(190, 205, 190))

    img.save(out_path, "PNG", optimize=True)
    return out_path


def main(argv):
    if "--render" in argv:
        out = os.path.join(HERE, "entry.png")
        render(out)
        print(f"rendered {out}")
        return 0
    out_dir = "/output" if os.path.isdir("/output") else HERE
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(os.path.join(HERE, "entry.png"), dest)
    print(f"wrote {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
