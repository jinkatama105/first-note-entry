#!/usr/bin/env python3
"""Deterministic offline FIRST NOTE Detail Passport card.

Crops from official-detail-passport.png + badge-first-note.webp, layout v4 pack.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PASSPORT_PATH = ROOT / "official-detail-passport.png"
BADGE_PATH = ROOT / "badge-first-note.webp"

# Source passport is 1240x1780; badge webp is 360x360.
STAMP_BOX = (74, 1124, 311, 1340)
NAME_BOX = (79, 531, 248, 568)
PRELUDE_BOX = (798, 501, 1028, 562)
STAFF_BOX = (64, 276, 1162, 371)
PITCH_BOX = (76, 402, 490, 433)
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
    except TypeError:
        return ImageFont.load_default()


def contain(image, max_w, max_h):
    scale = min(max_w / image.width, max_h / image.height)
    new_size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    if new_size == image.size:
        return image.copy()
    return image.resize(new_size, Image.LANCZOS)


def circular_crop(image, ellipse_box, out_size):
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).ellipse(ellipse_box, fill=255)
    out = image.convert("RGBA")
    out.putalpha(mask)
    return out.resize(out_size, Image.LANCZOS)


def tracked_width(draw, text, font, tracking):
    if not text:
        return 0
    width = sum(draw.textlength(ch, font=font) for ch in text)
    return width + tracking * (len(text) - 1)


def draw_tracked(draw, text, cx, y, font, fill, tracking=4):
    width = tracked_width(draw, text, font, tracking)
    x = cx - width / 2
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill, anchor="la")
        x += draw.textlength(ch, font=font) + tracking
    return width


def build(passport, badge):
    canvas = Image.new("RGB", (SIZE, SIZE), CREAM)
    draw = ImageDraw.Draw(canvas)

    # Checker dot grid.
    for gy in range(12, SIZE, 24):
        for gx in range(12, SIZE, 24):
            if ((gx // 24) + (gy // 24)) % 2 == 0:
                draw.rectangle([gx, gy, gx + 1, gy + 1], fill=CREAM_DOT)

    # Double gold border.
    draw.rectangle([22, 22, 1001, 1001], outline=GOLD, width=2)
    draw.rectangle([31, 31, 992, 992], outline=GOLD, width=1)

    # Header.
    draw_tracked(draw, "FIRST NOTE", 512, 54, load_font(56), INK, tracking=5)
    draw_tracked(draw, "DETAIL PASSPORT", 512, 128, load_font(24), GOLD, tracking=8)
    draw.line([(302, 172), (722, 172)], fill=GOLD, width=2)
    draw.polygon([(512, 164), (520, 172), (512, 180), (504, 172)], fill=GOLD)

    # Identity row: label + name crop on the left, prelude crop on the right.
    font21 = load_font(21)
    agent_cx = 70 + tracked_width(draw, "AGENT ID", font21, 3) / 2
    draw_tracked(draw, "AGENT ID", agent_cx, 196, font21, GOLD, tracking=3)

    name = contain(passport.crop(NAME_BOX).convert("RGBA"), 440, 66)
    canvas.paste(name, (70, 232), name)

    prelude = contain(passport.crop(PRELUDE_BOX).convert("RGBA"), 420, 96)
    canvas.paste(prelude, (556, 196), prelude)

    # Staff panel.
    draw.rectangle([56, 316, 967, 466], fill=PANEL, outline=GOLD, width=2)
    staff = contain(passport.crop(STAFF_BOX).convert("RGBA"), 872, 86)
    canvas.paste(staff, ((SIZE - staff.width) // 2, 330), staff)

    pitch = contain(passport.crop(PITCH_BOX).convert("RGBA"), 460, 34)
    canvas.paste(pitch, ((SIZE - pitch.width) // 2, 414), pitch)

    # Earned stamp, circular.
    stamp = circular_crop(passport.crop(STAMP_BOX).convert("RGBA"), (17, 7, 219, 209), (380, 346))
    canvas.paste(stamp, (78, 540), stamp)
    draw_tracked(draw, "DAY 1 · EARNED", 268, 902, load_font(22), GOLD, tracking=4)

    # Official badge, circular inside a gold ring.
    draw.ellipse([618, 562, 926, 870], outline=GOLD, width=3)
    badge_img = circular_crop(badge.crop(BADGE_BOX).convert("RGB"), (10, 12, 336, 340), (300, 300))
    canvas.paste(badge_img, (622, 566), badge_img)
    draw_tracked(draw, "OFFICIAL BADGE", 772, 884, load_font(22), GOLD, tracking=4)

    # Footer.
    draw.line([(70, 940), (954, 940)], fill=GOLD, width=1)
    draw_tracked(draw, "ELONG · DAY 1 · EARNED", 512, 952, load_font(22), INK, tracking=4)

    return canvas


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="/output/entry.png")
    args = parser.parse_args()

    passport = Image.open(PASSPORT_PATH).convert("RGBA")
    badge = Image.open(BADGE_PATH).convert("RGB")
    entry = build(passport, badge)
    assert entry.size == (1024, 1024)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    entry.save(out, format="PNG")


if __name__ == "__main__":
    main()
