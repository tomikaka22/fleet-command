#!/usr/bin/env python3
"""Generate clean, original Material You Orbital Teal PNG icons for Pocket Fleet Launcher.

Zero external dependencies (Python 3 stdlib struct + zlib only).
"""

from __future__ import annotations

import math
import os
import struct
import sys
import zlib


def write_png(path: str, width: int, height: int, rgba: bytes) -> None:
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


def render_icon(size: int) -> bytes:
    buf = bytearray(size * size * 4)
    cx = cy = (size - 1) * 0.5
    rad = size * 0.44
    corner = size * 0.24

    for y in range(size):
        for x in range(size):
            # Rounded squircle background (#00504b -> #0e1514 gradient)
            dx = max(abs(x - cx) - (rad - corner), 0.0)
            dy = max(abs(y - cy) - (rad - corner), 0.0)
            dist = math.hypot(dx, dy) - corner

            idx = (y * size + x) * 4
            if dist > 1.0:
                buf[idx : idx + 4] = b"\x00\x00\x00\x00"
                continue

            alpha = 255 if dist <= 0 else int(max(0.0, min(1.0, 1.0 - dist)) * 255)
            # Subtle Orbital Teal gradient
            t = (x + y) / (2.0 * size)
            r = int(0 + 18 * (1 - t))
            g = int(42 + 54 * (1 - t))
            b = int(42 + 48 * (1 - t))

            # Clean geometric starship chevron emblem in Orbital Teal (#6fd7d0 / #95f4ec)
            nx = (x - cx) / (size * 0.34)
            ny = (y - cy) / (size * 0.34)
            # Upward-pointing sleek delta wing with notch
            in_outer = (ny >= -0.82) and (ny <= 0.68) and (abs(nx) <= (ny + 0.85) * 0.58)
            in_notch = (ny > 0.22) and (abs(nx) < (ny - 0.12) * 0.72)
            in_ring = abs(math.hypot(nx, ny) - 0.94) < 0.09
            if (in_outer and not in_notch) or in_ring:
                r, g, b = (149, 244, 236) if in_outer else (111, 215, 208)

            buf[idx] = r
            buf[idx + 1] = g
            buf[idx + 2] = b
            buf[idx + 3] = alpha

    return bytes(buf)


def main() -> None:
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "build", "icons")
    os.makedirs(out_dir, exist_ok=True)
    for sz in (36, 48, 72, 96, 144, 192):
        write_png(os.path.join(out_dir, f"icon{sz}.png"), sz, sz, render_icon(sz))
    print(f"Generated 6 original Material You launcher icons -> {out_dir}")


if __name__ == "__main__":
    main()
