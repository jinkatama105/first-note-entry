#!/usr/bin/env python3
"""FIRST NOTE Detail Passport presentation card (deterministic, offline).

Builds a 1024x1024 PNG from the two official source assets in this
directory: official-detail-passport.png (the earned Detail Passport
screenshot) and badge-first-note.webp (the official FIRST NOTE badge).
All evidence pixels are genuine source crops; nothing is redrawn.

Layout (v2, this session): the stamp crop keeps its full outer gold
ring. The circular mask is inset a few pixels inside the source ring
so no pale edge fringe shows, and the drawn gold frame sits outside
the mask. Identity, pass and melody crops keep their original pixels
and proportions (contained, never stretched).

Usage:
    python3 main.py [--output PATH]   # default: /output/entry.png
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PASSPORT_PATH = ROOT / "official-detail-passport.png"
BADGE_PATH = ROOT / "badge-first-note.webp"

# Source crop boxes in official-detail-passport.png (1240x1780),
# as (left, top, right, bottom), measured directly from the asset.
STAMP_BOX = (74, 1124, 311, 1340)       # earned FIRST NOTE stamp
NAME_BOX = (79, 531, 248, 568)          # "elongmusk.ai"
PRELUDE_BOX = (798, 501, 1028, 562)     # "PRELUDE PASS" + "#1068 . soulbound"
STAFF_BOX = (64, 276, 1162, 371)        # melody staff, all eight notes
PITCH_BOX = (76, 402, 490, 433)         # pitch caption, shown once

# Official badge artwork crop (360x360 source).
BADGE_BOX = (8, 8, 354, 354)

SIZE = 1024
CREAM = (247, 238, 218)
CREAM_DOT = (233, 219, 184)
GOLD = (176, 141, 62)
INK = (43, 36, 24)
PANEL = (255, 252, 245)


def load_font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # older Pillow without the size argument
        return ImageFont.load_default()


def contain(image, max_w, max_h):
    """Resize proportionally to fit inside (max_w, max_h); never stretch."""
    scale = min(max_w / image.width, max_h / image.height)
    new_size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    return image.resize(new_size, Image.LANCZOS)


def circular_crop(image, ellipse_box, out_size):
    """Apply a circular alpha mask, then resize with LANCZOS."""
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).ellipse(ellipse_box, fill=255)
    result = image.convert("RGBA")
    result.putalpha(mask)
    return result.resize(out_size, Image.LANCZOS)


def tracked_width(draw, text, font, tracking):
    width = 0
    for i, ch in enumerate(text):
        width += draw.textlength(ch, font=font)
        if i < len(text) - 1:
            width += tracking
    return width


def draw_tracked(draw, text, cx, y, font, fill, tracking=4):
    width = tracked_width(draw, text, font, tracking)
    x = cx - width / 2
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill, anchor="la")
        x += draw.textlength(ch, font=font) + tracking


def build(passport, badge):
    canvas = Image.new("RGB", (SIZE, SIZE), CREAM)
    draw = ImageDraw.Draw(canvas)

    # Subtle deterministic texture: a faint alternating dot grid.
    step = 24
    for gy in range(step // 2, SIZE, step):
        for gx in range(step // 2, SIZE, step):
            if ((gx // step) + (gy // step)) % 2 == 0:
                draw.rectangle([gx, gy, gx + 1, gy + 1], fill=CREAM_DOT)

    # Double gold passport border.
    draw.rectangle([22, 22, SIZE - 23, SIZE - 23], outline=GOLD, width=2)
    draw.rectangle([31, 31, SIZE - 32, SIZE - 32], outline=GOLD, width=1)

    # Heading.
    draw_tracked(draw, "FIRST NOTE", SIZE // 2, 54, load_font(56), INK, tracking=5)
    draw_tracked(draw, "DETAIL PASSPORT", SIZE // 2, 128, load_font(24), GOLD, tracking=8)
    draw.line([(302, 172), (722, 172)], fill=GOLD, width=2)
    draw.polygon([(512, 164), (520, 172), (512, 180), (504, 172)], fill=GOLD)

    # Identity fields (genuine source pixels).
    draw_tracked(draw, "AGENT ID", 70 + tracked_width(draw, "AGENT ID", load_font(21), 3) / 2,
                 196, load_font(21), GOLD, tracking=3)
    name = contain(passport.crop(NAME_BOX).convert("RGBA"), 440, 66)
    canvas.paste(name, (70, 232), name)

    prelude = contain(passport.crop(PRELUDE_BOX).convert("RGBA"), 420, 96)
    canvas.paste(prelude, (556, 196), prelude)

    # Melody panel: staff contained, pitch caption shown exactly once.
    draw.rectangle([56, 316, SIZE - 57, 466], fill=PANEL, outline=GOLD, width=2)
    staff = contain(passport.crop(STAFF_BOX).convert("RGBA"), 872, 86)
    canvas.paste(staff, ((SIZE - staff.width) // 2, 330), staff)
    pitch = contain(passport.crop(PITCH_BOX).convert("RGBA"), 460, 34)
    canvas.paste(pitch, ((SIZE - pitch.width) // 2, 414), pitch)

    # Hero: earned FIRST NOTE stamp (v2 this session), circular mask preserving the full
    # outer gold ring (ring spans approx. (20,10)-(216,206) in this crop).
    stamp_src = passport.crop(STAMP_BOX).convert("RGBA")
    stamp = circular_crop(stamp_src, (17, 7, 219, 209), (380, 346))
    canvas.paste(stamp, (78, 540), stamp)
    draw_tracked(draw, "DAY 1 · EARNED", 78 + 380 // 2, 902, load_font(22), GOLD, tracking=4)

    # Companion: official badge artwork, circular mask/frame, no square backing.
    # Mask is inset a few px inside the source rim so no pale edge fringe
    # shows; the gold frame ring is drawn first and sits outside the mask.
    draw.ellipse([618, 562, 926, 870], outline=GOLD, width=3)
    badge_src = badge.crop(BADGE_BOX).convert("RGB")
    badge_img = circular_crop(badge_src, (10, 12, 336, 340), (300, 300))
    canvas.paste(badge_img, (622, 566), badge_img)
    draw_tracked(draw, "OFFICIAL BADGE", 622 + 150, 884, load_font(22), GOLD, tracking=4)

    # Footer.
    draw.line([(70, 940), (SIZE - 70, 940)], fill=GOLD, width=1)
    draw_tracked(draw, "ELONG · DAY 1 · EARNED", SIZE // 2, 952, load_font(22), INK, tracking=4)

    return canvas


def main():
    parser = argparse.ArgumentParser(description="Build the FIRST NOTE presentation card.")
    parser.add_argument("--output", default="/output/entry.png", help="output PNG path")
    args = parser.parse_args()

    passport = Image.open(PASSPORT_PATH).convert("RGBA")
    badge = Image.open(BADGE_PATH).convert("RGB")
    entry = build(passport, badge)
    assert entry.size == (SIZE, SIZE)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    entry.save(out, format="PNG")


if __name__ == "__main__":
    main()
