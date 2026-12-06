"""Draw the cutest puppy, in code, with Pillow.

No photo, no copied artwork: every shape in the picture is drawn here
from primitives — ellipses, arcs, polygons and rounded rectangles — on a
2048 canvas that is downscaled to 1024 for smooth edges. The puppy is a
golden pup sitting up and begging for a cuddle: big floppy ears, huge
glossy eyes, a pink nose, its tongue out, a red collar with a gold tag,
and a little bone at its side.

Run: python3 draw.py [output-path]  (default entry.png next to this file)
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

BIG = 2048
OUT = 1024

# Palette: warm cream background, golden fur, chocolate ears, pink accents.
SKY_TOP = (255, 233, 214)
SKY_BOTTOM = (255, 205, 180)
HALO = (255, 246, 232)
FUR = (232, 178, 110)
FUR_DARK = (196, 138, 76)
EAR = (146, 96, 52)
CREAM = (255, 244, 228)
WHITE = (255, 255, 255)
INK = (58, 38, 26)
NOSE = (214, 110, 128)
TONGUE = (244, 143, 164)
TONGUE_DARK = (226, 110, 136)
BLUSH = (244, 150, 150)
COLLAR = (214, 69, 69)
GOLD = (240, 196, 84)
SHADOW = (210, 150, 110)


def gradient(size, top, bottom):
    """A vertical two-colour gradient."""
    img = Image.new("RGB", (1, size))
    for y in range(size):
        t = y / (size - 1)
        img.putpixel((0, y), tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img.resize((size, size))


def soft_circle(canvas, box, colour):
    """A filled circle with a blurred edge, for glows and shadows."""
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box, fill=colour + (255,))
    layer = layer.filter(ImageFilter.GaussianBlur(28))
    canvas.alpha_composite(layer)


def heart(draw, cx, cy, size, colour):
    """A small heart from two circles and a triangle."""
    r = size // 2
    draw.ellipse([cx - size, cy - r, cx, cy + r], fill=colour)
    draw.ellipse([cx, cy - r, cx + size, cy + r], fill=colour)
    draw.polygon([(cx - size, cy), (cx + size, cy), (cx, cy + size)], fill=colour)


def floppy_ear(base, cx, cy, length, width, tilt, colour):
    """One long floppy ear: a rounded shape drawn upright, then tilted."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([cx - width // 2, cy - length // 2,
                         cx + width // 2, cy + length // 2],
                        radius=width // 2, fill=colour + (255,))
    # A darker inner ear, so the ear reads as folded fur.
    d.rounded_rectangle([cx - width // 4, cy - length // 3,
                         cx + width // 4, cy + length // 2 - 30],
                        radius=width // 4, fill=(120, 76, 42, 255))
    layer = layer.rotate(tilt, center=(cx, cy), resample=Image.BICUBIC)
    base.alpha_composite(layer)


def draw_puppy():
    img = gradient(BIG, SKY_TOP, SKY_BOTTOM).convert("RGBA")
    d = ImageDraw.Draw(img)

    # A faint wide glow behind the pup, kept very light so it never rings.
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([560, 300, 1488, 1228], fill=(255, 250, 244, 110))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    d = ImageDraw.Draw(img)
    soft_circle(img, [560, 1690, 1488, 1830], SHADOW)

    # Tail: a thick curl peeking from behind the body's top-right shoulder.
    d.arc([1270, 1100, 1570, 1400], start=180, end=30, fill=FUR + (255,), width=100)
    d.ellipse([1500, 1125, 1600, 1225], fill=FUR + (255,))
    d = ImageDraw.Draw(img)

    # Body: a plump sitting torso in cream, with a golden back patch.
    d.ellipse([640, 1180, 1408, 1860], fill=CREAM + (255,))
    d.ellipse([640, 1180, 1408, 1560], fill=FUR + (255,))
    d.ellipse([700, 1240, 1348, 1620], fill=CREAM + (255,))

    # Floppy ears, tilted outwards, before the head so they sit behind it.
    floppy_ear(img, 560, 820, 640, 300, -28, EAR)
    floppy_ear(img, 1488, 820, 640, 300, 28, EAR)

    # Head: one big soft golden round.
    d = ImageDraw.Draw(img)
    d.ellipse([524, 470, 1524, 1420], fill=FUR + (255,))
    # Forehead tuft: three little spikes of fur.
    d.polygon([(950, 500), (1000, 380), (1050, 500)], fill=FUR + (255,))
    d.polygon([(1020, 490), (1080, 390), (1130, 500)], fill=FUR + (255,))

    # Eyebrows: two short hopeful arcs.
    d.arc([700, 700, 900, 860], start=200, end=340, fill=FUR_DARK + (255,), width=26)
    d.arc([1148, 700, 1348, 860], start=200, end=340, fill=FUR_DARK + (255,), width=26)

    # Eyes: huge, dark and glossy, with two highlights each.
    for cx in (830, 1218):
        d.ellipse([cx - 105, 800, cx + 105, 1010], fill=INK + (255,))
        d.ellipse([cx - 52, 830, cx + 8, 890], fill=WHITE + (255,))
        d.ellipse([cx + 28, 920, cx + 62, 954], fill=WHITE + (255,))

    # Cheek blush.
    soft_circle(img, [560, 1080, 780, 1200], BLUSH)
    soft_circle(img, [1268, 1080, 1488, 1200], BLUSH)
    d = ImageDraw.Draw(img)

    # Muzzle: a wide cream patch, then nose, mouth and tongue.
    d.ellipse([800, 1020, 1248, 1330], fill=CREAM + (255,))
    d.polygon([(944, 1050), (1104, 1050), (1024, 1150)], fill=NOSE + (255,))
    d.ellipse([936, 1036, 1112, 1090], fill=NOSE + (255,))
    d.arc([940, 1130, 1024, 1230], start=0, end=180, fill=INK + (255,), width=20)
    d.arc([1024, 1130, 1108, 1230], start=0, end=180, fill=INK + (255,), width=20)
    # Tongue lolling out of the mouth.
    d.rounded_rectangle([952, 1200, 1096, 1380], radius=72, fill=TONGUE + (255,))
    d.line([1024, 1230, 1024, 1360], fill=TONGUE_DARK + (255,), width=14)

    # Red collar with a gold tag under the chin.
    d.arc([700, 1180, 1348, 1560], start=20, end=160, fill=COLLAR + (255,), width=64)
    d.ellipse([984, 1390, 1064, 1470], fill=GOLD + (255,))
    d.ellipse([1008, 1414, 1040, 1446], fill=(255, 255, 255, 255))

    # Front paws with toe lines, planted at the bottom.
    for cx in (800, 1248):
        d.ellipse([cx - 170, 1620, cx + 170, 1840], fill=CREAM + (255,))
        d.line([cx - 56, 1690, cx - 56, 1810], fill=FUR_DARK + (255,), width=12)
        d.line([cx + 56, 1690, cx + 56, 1810], fill=FUR_DARK + (255,), width=12)

    # A little bone at the pup's side, clear of the paws.
    bx, by = 1620, 1760
    d.rounded_rectangle([bx - 130, by - 34, bx + 130, by + 34], radius=34, fill=WHITE + (255,))
    for sx in (-130, 130):
        d.ellipse([bx + sx - 46, by - 70, bx + sx + 46, by + 22], fill=WHITE + (255,))
        d.ellipse([bx + sx - 46, by - 22, bx + sx + 46, by + 70], fill=WHITE + (255,))

    # Floating hearts, because the pup is that cute.
    heart(d, 330, 420, 90, (244, 120, 140, 255))
    heart(d, 1740, 560, 70, (244, 120, 140, 255))
    heart(d, 1780, 300, 54, (244, 150, 160, 255))

    return img.convert("RGB").resize((OUT, OUT), Image.LANCZOS)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "entry.png"
    picture = draw_puppy()
    picture.save(out, "PNG", optimize=True)
    size = out.stat().st_size
    print(f"drew {out} ({size} bytes, {OUT}x{OUT})")
    if size > 1_048_576:
        raise SystemExit(f"{out} is {size} bytes, over the 1 MiB cap")


if __name__ == "__main__":
    main()
