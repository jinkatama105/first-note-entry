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

    shear = 0.0  # deterministic layout; reserved for a subtle perspective pass

    # The earned passport stamp anchors the left; the original FIRST NOTE
    # badge medallion is the complementary visual on the right. Both are
    # official source assets, each captioned so they are not conflated.
    panel(draw, (48, 94, 976, 548), radius=24)

    stamp = passport.crop((74, 1124, 311, 1340))
    stamp = sharpen(contain(stamp, (440, 410)))
    stamp_x = 64 + (480 - stamp.width) // 2
    stamp_y = 116 + (410 - stamp.height) // 2
    canvas.paste(stamp, (stamp_x, stamp_y))
    draw.ellipse(
        (stamp_x + 18, stamp_y + 8, stamp_x + stamp.width - 17, stamp_y + stamp.height - 9),
        outline=(110, 92, 45), width=1,
    )

    badge_path = ROOT / "badge-first-note.webp"
    badge_asset = Image.open(badge_path).convert("RGB")
    badge = badge_asset.crop((10, 10, 352, 352))
    badge = sharpen(badge.resize((300, 300), Image.Resampling.LANCZOS))
    badge_mask = Image.new("L", badge.size, 0)
    ImageDraw.Draw(badge_mask).ellipse((1, 1, 298, 298), fill=255)
    badge.putalpha(badge_mask)
    canvas.paste(badge, (620, 136), badge)
    draw.ellipse((619, 135, 921, 437), outline=(151, 126, 60), width=2)

    for text, center in (("OFFICIAL PASSPORT EVIDENCE", 304), ("FIRST NOTE BADGE", 770)):
        cf = font(14, True)
        cw = sum(draw.textlength(c, font=cf) + 1 for c in text) - 1
        tracked(draw, (center - cw / 2, 508), text, cf, PALE_GOLD, 1)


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

    # This crop starts above both A5 ledger notes and ends below the
    # complete pitch caption; no evidence glyph is clipped.
    staff = passport.crop((64, 276, 1162, 371))
    staff = sharpen(contain(staff, (900, 90)))
    canvas.paste(staff, (62 + (900 - staff.width) // 2, 790 + (90 - staff.height) // 2))

    pitches = passport.crop((76, 402, 490, 433))
    pitches = sharpen(pitches.resize((621, 47), Image.Resampling.LANCZOS))
    canvas.paste(pitches, ((W - pitches.width) // 2, 885))

    draw.line((48, 958, 976, 958), fill=(42, 58, 95), width=1)
    footer = "SYMPHONY  ·  BNB SMART CHAIN  ·  DAY 1 EARNED"
    ff = font(14, True)
    fw = sum(draw.textlength(c, font=ff) + 1 for c in footer) - 1
    tracked(draw, ((W - fw) / 2, 972), footer, ff, PALE_GOLD, 1)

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
