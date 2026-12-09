"""One-colour client logos.

Each colour logo in library/clients/logos/ becomes an ink-on-transparent PNG in
build/logos/, trimmed to its ink and upscaled 4x so edges stay smooth at print
size. Originals are never changed. Small rasters stay small rasters: QA reports
logos under 600 px wide so they can be replaced with vector files.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from PIL import Image, ImageChops, ImageOps

from .library import LIB, ROOT

SRC = LIB / "clients/logos"
OUT = ROOT / "build/logos"
SMALL_PX = 600


def mono(path: Path, mode: str = "ink") -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(path.read_bytes() + mode.encode() + b"v3").hexdigest()[:16]
    out = OUT / f"{path.stem}-{key}.png"
    with Image.open(path) as im:
        src_w = im.width
        if not out.exists():
            rgba = im.convert("RGBA")
            flat = Image.new("RGBA", rgba.size, "white")
            flat.alpha_composite(rgba)
            r, g, b, _ = flat.split()
            if mode == "luma":
                dark = ImageOps.invert(flat.convert("L"))
            else:   # distance from white in the darkest channel: colour and black both read as ink
                dark = ImageOps.invert(ImageChops.darker(ImageChops.darker(r, g), b))
            alpha = dark.point(lambda v: max(0, min(255, int((v - 18) * 1.5))))
            alpha = ImageChops.multiply(alpha, rgba.split()[3])
            box = alpha.getbbox() or (0, 0, *alpha.size)
            alpha = alpha.crop(box)
            alpha = alpha.resize((alpha.width * 4, alpha.height * 4), Image.LANCZOS)
            res = Image.new("RGBA", alpha.size, (17, 17, 17, 0))
            res.putalpha(alpha)
            res.save(out, optimize=True)
        with Image.open(out) as o:
            w, h = o.size
            # ink density: share of the logo's bounding box that is ink. A solid block
            # logo reads much heavier than a thin wordmark of the same size.
            a = o.split()[3].resize((max(1, w // 8), max(1, h // 8)))
            density = sum(a.getdata()) / (255 * a.width * a.height)
    return {"src": "/" + out.relative_to(ROOT).as_posix(), "w": w, "h": h, "density": round(density, 3),
            "small": src_w < SMALL_PX, "orig": path.relative_to(ROOT).as_posix()}
