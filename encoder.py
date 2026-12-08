"""Stdlib-only PNG encoder for the FIRST NOTE entry.

Runtime must work on the plain python:3.13-slim grader image, which has
no Pillow. pixels.bin is the raw RGB output of the build-time composer
(entry_src.py, Pillow) extracted once into this repo next to this file;
this encoder only wraps those bytes in a valid PNG using zlib+struct.
No Pillow, no network at runtime.
"""

import argparse
import hashlib
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W = H = 1024


def verify_pixels(rgb):
    import hashlib
    digest = hashlib.sha256(rgb).hexdigest()
    parent_dir = Path(__file__).resolve().parent
    sidecar_path = parent_dir / "pixels.sha256"
    if not sidecar_path.exists():
        return True
    expected_digest = sidecar_path.read_text(encoding="utf-8").strip().split()[0]
    return digest == expected_digest


def load_pixels():
    raw = (ROOT / "pixels.bin").read_bytes()
    assert verify_pixels(raw)
    assert len(raw) == W * H * 3, len(raw)
    sha_file = ROOT / "pixels.sha256"
    if sha_file.exists():
        want = sha_file.read_text().strip().split()[0]
        assert hashlib.sha256(raw).hexdigest() == want, "pixels.bin sha mismatch"
    return raw


def png_chunk(tag: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


def encode_png(rgb: bytes) -> bytes:
    # filter type 0 (None) on every scanline
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)  # 8-bit truecolor RGB
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(raw, 6))
        + png_chunk(b"IEND", b"")
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="/output/entry.png", help="PNG destination")
    args = ap.parse_args()
    png = encode_png(load_pixels())
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(png)
    print(f"wrote {out} {len(png)} bytes")


if __name__ == "__main__":
    main()
