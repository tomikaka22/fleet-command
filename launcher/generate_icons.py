#!/usr/bin/env python3
"""Generate Android launcher icons (36..192px) from launcher/assets/logo.png.

Uses Pillow for crisp Lanczos downsampling + rounded-squircle masking when installed,
with a zero-dependency pure-Python PNG fallback.
"""

from __future__ import annotations

import math
import os
import struct
import sys
import zlib

SIZES = (36, 48, 72, 96, 144, 192)
ASSET_LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo.png")


def generate_from_logo_pillow(logo_path: str, out_dir: str) -> None:
    from PIL import Image, ImageDraw

    base = Image.open(logo_path).convert("RGBA")
    for sz in SIZES:
        im = base.resize((sz, sz), Image.Resampling.LANCZOS)
        mask = Image.new("L", (sz, sz), 0)
        draw = ImageDraw.Draw(mask)
        radius = max(4, round(sz * 0.22))
        draw.rounded_rectangle((0, 0, sz - 1, sz - 1), radius=radius, fill=255)
        im.putalpha(mask)
        im.save(os.path.join(out_dir, f"icon{sz}.png"), "PNG", optimize=True)


def _write_png_stdlib(path: str, width: int, height: int, rgba: bytes) -> None:
    def chunk(ctype: bytes, data: bytes) -> bytes:
        c = ctype + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(rgba[y * stride : (y + 1) * stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def _render_fallback_icon(size: int) -> bytes:
    buf = bytearray(size * size * 4)
    cx = cy = (size - 1) * 0.5
    rad = size * 0.46
    corner = size * 0.22
    for y in range(size):
        for x in range(size):
            dx = max(abs(x - cx) - (rad - corner), 0.0)
            dy = max(abs(y - cy) - (rad - corner), 0.0)
            dist = math.hypot(dx, dy) - corner
            idx = (y * size + x) * 4
            if dist > 1.0:
                buf[idx : idx + 4] = b"\x00\x00\x00\x00"
                continue
            alpha = 255 if dist <= 0 else int(max(0.0, min(1.0, 1.0 - dist)) * 255)
            t = (x + y) / (2.0 * size)
            r, g, b = int(19 + 42 * (1 - t)), int(16 + 24 * (1 - t)), int(13 + 8 * (1 - t))
            nx, ny = (x - cx) / (size * 0.34), (y - cy) / (size * 0.34)
            in_outer = (ny >= -0.82) and (ny <= 0.68) and (abs(nx) <= (ny + 0.85) * 0.58)
            in_notch = (ny > 0.22) and (abs(nx) < (ny - 0.12) * 0.72)
            in_ring = abs(math.hypot(nx, ny) - 0.94) < 0.09
            if (in_outer and not in_notch) or in_ring:
                r, g, b = (255, 178, 72) if in_outer else (255, 159, 46)
            buf[idx : idx + 4] = bytes((r, g, b, alpha))
    return bytes(buf)


def main() -> None:
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "build", "icons")
    os.makedirs(out_dir, exist_ok=True)
    if os.path.exists(ASSET_LOGO):
        try:
            generate_from_logo_pillow(ASSET_LOGO, out_dir)
            print(f"Generated 6 Pocket Fleet Launcher icons from {ASSET_LOGO} -> {out_dir}")
            return
        except ImportError:
            pass
    for sz in SIZES:
        _write_png_stdlib(os.path.join(out_dir, f"icon{sz}.png"), sz, sz, _render_fallback_icon(sz))
    print(f"Generated 6 fallback Pocket Fleet Orange icons -> {out_dir}")


if __name__ == "__main__":
    main()
