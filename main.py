"""Compose a deterministic FIRST NOTE entry from the official Detail Passport.

All pixels in the output are cropped directly from the supplied evidence
pixels: the official passport image and the FIRST NOTE badge webp.
No network access, no generated imagery, fully reproducible.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
W = H = 1024

NAVY = (11, 18, 38)
PANEL = (14, 26, 54)
GOLD = (212, 176, 76)
PALE_GOLD = (232, 200, 122)
WHITE = (238, 241, 247)
MUTED = (169, 180, 214)
LINE = (87, 98, 111)


def font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/dejavu/DejaVuSans.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def tracked(draw: ImageDraw.ImageDraw, xy, text, fnt, fill, spacing=3, anchor_right=None):
    """Draw text with manual letter tracking. Returns total width."""
    widths = []
    for ch in text:
        bbox = draw.textbbox((0, 0), ch, font=fnt)
        widths.append(bbox[2] - bbox[0])
    total = sum(widths) + spacing * max(0, len(text) - 1)
    x = (anchor_right - total) if anchor_right is not None else xy[0]
    y = xy[1]
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + spacing
    return total


def panel(draw: ImageDraw.ImageDraw, box, fill=PANEL, outline=LINE):
    draw.rounded_rectangle(box, radius=14, fill=fill, outline=outline, width=1)


def contain(img: Image.Image, box_w: int, box_h: int) -> Image.Image:
    return ImageOps.contain(img, (box_w, box_h), method=Image.LANCZOS)


def sharpen(img: Image.Image) -> Image.Image:
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=135, threshold=2))


def paste_centered(canvas: Image.Image, img: Image.Image, cx: int, cy: int):
    canvas.paste(img, (cx - img.width // 2, cy - img.height // 2), img if img.mode == "RGBA" else None)


def compose(output: Path) -> Path:
    passport = Image.open(ROOT / "official-detail-passport.png").convert("RGB")
    badge = Image.open(ROOT / "badge-first-note.webp").convert("RGB")

    canvas = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(canvas)

    # Double frame
    draw.rectangle([22, 22, 1002, 1002], outline=(154, 132, 63), width=2)
    draw.rectangle([30, 30, 994, 994], outline=(42, 58, 95), width=1)

    f_title = font(34, bold=True)
    f_sub = font(16, bold=True)
    f_cap = font(15, bold=True)
    f_head_r = font(15, bold=True)

    # Header left
    draw.text((52, 44), "SYMPHONY IDENTITY", font=f_title, fill=WHITE)
    draw.text((52, 82), "OFFICIAL DETAIL PASSPORT", font=f_sub, fill=PALE_GOLD)
    # Header right, tracked
    tracked(draw, (0, 58), "SOUNDCHECK  /  DAY 1", f_head_r, MUTED, spacing=3, anchor_right=972)

    # Top panel: passport-evidence stamp (left) + badge (right), captions at y508
    panel(draw, (48, 94, 976, 548))

    stamp = sharpen(passport.crop((74, 1124, 311, 1340)).copy())
    stamp = contain(stamp, 440, 410)
    # Paste centered in left half: region x 64..528, y 116..526 approx
    paste_centered(canvas, stamp, 296, 321)
    sx, sy = 296 - stamp.width // 2, 321 - stamp.height // 2
    draw.ellipse([sx - 8, sy - 8, sx + stamp.width + 8, sy + stamp.height + 8], outline=(110, 92, 45), width=2)

    drew = badge.crop((10, 10, 352, 352)).resize((300, 300), Image.LANCZOS)
    mask = Image.new("L", (300, 300), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, 300, 300], fill=255)
    canvas.paste(drew, (620, 136), mask)
    draw.ellipse([619, 135, 921, 437], outline=(151, 126, 60), width=2)

    # Captions centred under each top item at y508
    for cx, label in [(304, "OFFICIAL PASSPORT EVIDENCE"), (770, "FIRST NOTE BADGE")]:
        bbox = draw.textbbox((0, 0), label, font=f_cap)
        tw = bbox[2] - bbox[0]
        draw.text((cx - tw // 2, 508), label, font=f_cap, fill=PALE_GOLD)

    # Middle panels: agent identity + pass
    panel(draw, (48, 574, 492, 724))
    panel(draw, (532, 574, 976, 724))

    agent = sharpen(passport.crop((70, 496, 257, 575)).copy())
    agent = contain(agent, 420, 126)
    paste_centered(canvas, agent, 270, 649)

    passed = sharpen(passport.crop((790, 496, 1040, 575)).copy())
    passed = contain(passed, 420, 126)
    paste_centered(canvas, passed, 754, 649)

    # Bottom panel: personal melody staff
    panel(draw, (48, 748, 976, 950))
    label = "PERSONAL MELODY  /  8 NOTES"
    lb = draw.textbbox((0, 0), label, font=f_cap)
    draw.text(((W - (lb[2] - lb[0])) // 2, 765), label, font=f_cap, fill=GOLD)

    staff = sharpen(passport.crop((64, 276, 1162, 371)).copy())
    staff = contain(staff, 900, 90)
    canvas.paste(staff, ((W - staff.width) // 2, 790))

    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, format="PNG")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="/output/entry.png")
    args = parser.parse_args()
    out = Path(args.output)
    compose(out)
    print(f"wrote {out} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
