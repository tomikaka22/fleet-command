#!/usr/bin/env python3
"""Generate Android launcher icons (legacy + Adaptive Icon) from launcher/assets/logo.png.

Outputs:
  - <out_dir>/icon{36,48,72,96,144,192}.png : full-bleed square icons for legacy Android mipmaps
  - <out_dir>/icon96_ui.png                 : rounded-squircle badge embedded in the Launcher UI
  - <res_dir>/mipmap-anydpi-v26/icon.xml    : Android 8-15 Adaptive Icon descriptor
  - <res_dir>/values/pf_icon_colors.xml     : Adaptive Icon solid dark-space background (#13100D)
  - <res_dir>/mipmap-{mdpi..xxxhdpi}/icon_fg.png : 108dp adaptive foreground layers (safe-zone padded)
"""

from __future__ import annotations

import math
import os
import struct
import sys
import zlib

SIZES = (36, 48, 72, 96, 144, 192)
ADAPTIVE_DENSITIES = (
    ("mipmap-mdpi", 108),
    ("mipmap-hdpi", 162),
    ("mipmap-xhdpi", 216),
    ("mipmap-xxhdpi", 324),
    ("mipmap-xxxhdpi", 432),
)
ASSET_LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo.png")
BG_HEX = "#13100D"
BG_RGBA = (0x13, 0x10, 0x0D, 0xFF)


def _write_adaptive_xml(res_dir: str) -> None:
    anydpi = os.path.join(res_dir, "mipmap-anydpi-v26")
    values = os.path.join(res_dir, "values")
    os.makedirs(anydpi, exist_ok=True)
    os.makedirs(values, exist_ok=True)
    with open(os.path.join(values, "pf_icon_colors.xml"), "w", encoding="utf-8") as f:
        f.write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            "<resources>\n"
            f'    <color name="pf_icon_bg">{BG_HEX}</color>\n'
            "</resources>\n"
        )
    with open(os.path.join(anydpi, "icon.xml"), "w", encoding="utf-8") as f:
        f.write(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <background android:drawable="@color/pf_icon_bg" />\n'
            '    <foreground android:drawable="@mipmap/icon_fg" />\n'
            "</adaptive-icon>\n"
        )


def generate_from_logo_pillow(logo_path: str, out_dir: str, res_dir: str | None) -> None:
    from PIL import Image, ImageDraw

    base = Image.open(logo_path).convert("RGBA")

    # Full-bleed square icons so Android/HyperOS masks them edge-to-edge without white borders
    for sz in SIZES:
        im = base.resize((sz, sz), Image.Resampling.LANCZOS)
        im.save(os.path.join(out_dir, f"icon{sz}.png"), "PNG", optimize=True)

    # Rounded squircle badge for the in-app M3 top header
    ui = base.resize((96, 96), Image.Resampling.LANCZOS)
    mask = Image.new("L", (96, 96), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 95, 95), radius=22, fill=255)
    ui.putalpha(mask)
    ui.save(os.path.join(out_dir, "icon96_ui.png"), "PNG", optimize=True)

    # Native Android 8-15 Adaptive Icon foregrounds (artwork inside 74% safe zone on matching bg)
    if res_dir:
        _write_adaptive_xml(res_dir)
        for folder, sz in ADAPTIVE_DENSITIES:
            dpath = os.path.join(res_dir, folder)
            os.makedirs(dpath, exist_ok=True)
            canvas = Image.new("RGBA", (sz, sz), BG_RGBA)
            inner = round(sz * 0.74)
            art = base.resize((inner, inner), Image.Resampling.LANCZOS)
            offset = (sz - inner) // 2
            canvas.paste(art, (offset, offset), art)
            canvas.save(os.path.join(dpath, "icon_fg.png"), "PNG", optimize=True)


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


def _render_fallback_icon(size: int, rounded: bool = False, scale: float = 0.34) -> bytes:
    buf = bytearray(size * size * 4)
    cx = cy = (size - 1) * 0.5
    rad = size * 0.48
    corner = size * 0.22
    for y in range(size):
        for x in range(size):
            idx = (y * size + x) * 4
            alpha = 255
            if rounded:
                dx = max(abs(x - cx) - (rad - corner), 0.0)
                dy = max(abs(y - cy) - (rad - corner), 0.0)
                dist = math.hypot(dx, dy) - corner
                if dist > 1.0:
                    buf[idx : idx + 4] = b"\x00\x00\x00\x00"
                    continue
                alpha = 255 if dist <= 0 else int(max(0.0, min(1.0, 1.0 - dist)) * 255)
            t = (x + y) / (2.0 * size)
            r, g, b = int(19 + 34 * (1 - t)), int(16 + 20 * (1 - t)), int(13 + 7 * (1 - t))
            nx, ny = (x - cx) / (size * scale), (y - cy) / (size * scale)
            in_outer = (ny >= -0.82) and (ny <= 0.68) and (abs(nx) <= (ny + 0.85) * 0.58)
            in_notch = (ny > 0.22) and (abs(nx) < (ny - 0.12) * 0.72)
            in_ring = abs(math.hypot(nx, ny) - 0.94) < 0.09
            if (in_outer and not in_notch) or in_ring:
                r, g, b = (255, 178, 72) if in_outer else (255, 159, 46)
            buf[idx : idx + 4] = bytes((r, g, b, alpha))
    return bytes(buf)


def main() -> None:
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "build", "icons")
    res_dir = sys.argv[2] if len(sys.argv) > 2 else None
    os.makedirs(out_dir, exist_ok=True)
    if os.path.exists(ASSET_LOGO):
        try:
            generate_from_logo_pillow(ASSET_LOGO, out_dir, res_dir)
            print(f"Generated Pocket Fleet Launcher icons (+ adaptive res) from {ASSET_LOGO} -> {out_dir}")
            return
        except ImportError:
            pass
    for sz in SIZES:
        _write_png_stdlib(os.path.join(out_dir, f"icon{sz}.png"), sz, sz, _render_fallback_icon(sz, rounded=False))
    _write_png_stdlib(os.path.join(out_dir, "icon96_ui.png"), 96, 96, _render_fallback_icon(96, rounded=True))
    if res_dir:
        _write_adaptive_xml(res_dir)
        for folder, sz in ADAPTIVE_DENSITIES:
            dpath = os.path.join(res_dir, folder)
            os.makedirs(dpath, exist_ok=True)
            _write_png_stdlib(
                os.path.join(dpath, "icon_fg.png"),
                sz,
                sz,
                _render_fallback_icon(sz, rounded=False, scale=0.25),
            )
    print(f"Generated fallback Pocket Fleet Orange icons -> {out_dir}")


if __name__ == "__main__":
    main()
