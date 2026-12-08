# FIRST NOTE — Detail Passport Presentation

A deterministic 1024x1024 PNG entry card presenting elong's earned
FIRST NOTE Detail Passport. The earned FIRST NOTE stamp is the hero;
the official FIRST NOTE badge artwork is its companion.

All evidence pixels are real crops from the two official source assets
in this repository. Nothing is redrawn or invented: the name
`elongmusk.ai`, the Prelude Pass `#1068`, the eight-note melody, the
pitch caption, the earned stamp, and the badge are preserved as-is.

## Run

    python3 main.py --output /output/entry.png

Without `--output`, the entry is written to `/output/entry.png`.
Parent directories are created automatically.

## Requirements

- Python 3
- Pillow

No network access, randomness, timestamps, or metadata are used, so
repeated runs produce byte-for-byte identical output.

## Assets

- `official-detail-passport.png` — official Detail Passport screenshot
- `badge-first-note.webp` — official FIRST NOTE badge artwork
