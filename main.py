#!/usr/bin/env python3
"""Compose a deterministic FIRST NOTE entry from the official Detail Passport.

The evidence pixels are cropped from the downloaded passport and badge assets;
this program only arranges them on a clean presentation card.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import argparse

ROOT = Path(__file__).resolve().parent
W = H = 1024
NAVY = (11, 18, 38)
PANEL = (14, 26, 54)
GOLD = (212, 176, 76)
PALE_GOLD = (232, 200, 122)
WHITE = (238, 241, 247)
MUTED = (169, 180, 214)
LINE = (87, 98, 111)


def font(size, bold=False, serif=False):
    if serif:
        path = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    else:
        path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(path, size)


def tracked(draw, xy, text, fnt, fill, tracking=2):
    x, y = xy
    for char in text:
        draw.text((x, y), char, font=fnt, fill=fill)
        x += draw.textlength(char, font=fnt) + tracking


def panel(draw, box, radius=20, outline=LINE, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=PANEL, outline=outline, width=width)


def contain(image, size, resample=Image.Resampling.LANCZOS):
    copy = image.copy()
    copy.thumbnail(size, resample)
    return copy


def sharpen(image):
    return image.filter(ImageFilter.UnsharpMask(radius=1.2, percent=115, threshold=2))


def compose():
    passport = Image.open(ROOT / "official-detail-passport.png").convert("RGB")
    canvas = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(canvas)

    # A quiet double-rule frame, with all critical evidence inside the safe area.
    draw.rounded_rectangle((22, 22, 1002, 1002), radius=30, outline=(154, 132, 63), width=2)
    draw.rounded_rectangle((30, 30, 994, 994), radius=25, outline=(42, 58, 95), width=1)

    tracked(draw, (50, 48), "SYMPHONY IDENTITY", font(18, True), GOLD, 2)
    tracked(draw, (50, 74), "OFFICIAL DETAIL PASSPORT", font(13), MUTED, 2)
    right = "SOUNDCHECK  /  DAY 1"
    rf = font(16, True)
    rw = sum(draw.textlength(c, font=rf) + 2 for c in right) - 2
    tracked(draw, (974 - rw, 62), right, rf, PALE_GOLD, 2)

    # The earned stamp is the hero. The crop contains only the official stamp
    # on its original navy field, with no neighboring unearned stamp.
    stamp = passport.crop((66, 1086, 324, 1344))
    stamp = sharpen(stamp.resize((440, 440), Image.Resampling.LANCZOS))
    canvas.paste(stamp, (292, 96))

    # Identity and pass: original pixels, labels included, enlarged uniformly.
    panel(draw, (48, 574, 492, 724))
    panel(draw, (532, 574, 976, 724))
    agent = passport.crop((70, 496, 257, 575))
    pass_crop = passport.crop((790, 496, 1040, 575))
    agent = sharpen(contain(agent, (420, 126)))
    pass_crop = sharpen(contain(pass_crop, (420, 126)))
    canvas.paste(agent, (48 + (444 - agent.width) // 2, 574 + (150 - agent.height) // 2))
    canvas.paste(pass_crop, (532 + (444 - pass_crop.width) // 2, 574 + (150 - pass_crop.height) // 2))

    # The staff and pitch line are separate only to keep every note name large;
    # both come directly from the same official passport, in their original order.
    panel(draw, (48, 748, 976, 950))
    label = "PERSONAL MELODY  /  8 NOTES"
    lf = font(16, True)
    lw = sum(draw.textlength(c, font=lf) + 2 for c in label) - 2
    tracked(draw, ((W - lw) / 2, 765), label, lf, GOLD, 2)

    staff = passport.crop((76, 320, 1150, 432))
    staff = sharpen(staff.resize((904, 94), Image.Resampling.LANCZOS))
    canvas.paste(staff, (60, 797))

    pitches = passport.crop((76, 433, 484, 472))
    pitches = sharpen(pitches.resize((612, 59), Image.Resampling.LANCZOS))
    canvas.paste(pitches, ((W - pitches.width) // 2, 887))

    draw.line((48, 974, 976, 974), fill=(42, 58, 95), width=1)
    tracked(draw, (50, 987), "SYMPHONY  /  BNB SMART CHAIN", font(13, True), MUTED, 1)
    earned = "DAY 1  /  EARNED"
    ef = font(13, True)
    ew = sum(draw.textlength(c, font=ef) + 1 for c in earned) - 1
    tracked(draw, (974 - ew, 987), earned, ef, PALE_GOLD, 1)

    return canvas


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="/output/entry.png")
    args = parser.parse_args()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    image = compose()
    image.save(out, format="PNG", optimize=True)
    print(f"wrote {out} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
