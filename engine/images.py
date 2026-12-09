"""Derived images for document production.

Originals in library/projects/*/assets are never modified. For each build
quality a derivative is written to build/images/, sized for the largest place
it can take on the page (full bleed), converted to sRGB, and cached by content.
"""
from __future__ import annotations

import hashlib
import io
from pathlib import Path

from PIL import Image, ImageCms, ImageFilter, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "build/images"

PROFILES = {
    "screen": {"ppi": 150, "jpeg_quality": 82},
    "print": {"ppi": 300, "jpeg_quality": 92},
}
SRGB = ImageCms.createProfile("sRGB")
Image.MAX_IMAGE_PIXELS = 400_000_000


def _key(path: Path, quality: str, long_px: int, extra: str = "") -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    h.update(f"{quality}:{long_px}:{extra}:v1".encode())
    return h.hexdigest()[:20]


def _to_srgb(im: Image.Image) -> Image.Image:
    icc = im.info.get("icc_profile")
    if icc and im.mode in ("RGB", "RGBA", "CMYK"):
        try:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            mode = "RGBA" if im.mode == "RGBA" else "RGB"
            return ImageCms.profileToProfile(im, src, SRGB, outputMode=mode)
        except Exception:
            pass
    if im.mode == "CMYK":
        return im.convert("RGB")
    if im.mode not in ("RGB", "RGBA"):
        return im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
    return im


def lower_left_luminance(im: Image.Image) -> float:
    """Mean luminance (0 to 1) of the lower-left area where opener titles sit."""
    w, h = im.size
    box = im.convert("L").crop((0, int(h * 0.55), int(w * 0.75), h))
    return round(ImageStat.Stat(box).mean[0] / 255, 3)


def redact(im: Image.Image, boxes: list) -> Image.Image:
    w, h = im.size
    for x0, y0, x1, y1 in boxes:
        box = (int(x0 * w), int(y0 * h), int(x1 * w + 0.999), int(y1 * h + 0.999))
        region = im.crop(box)
        bw, bh = region.size
        cell = max(4, bh // 3)
        small = region.resize((max(1, bw // cell), max(1, bh // cell)), Image.BILINEAR)
        region = small.resize((bw, bh), Image.NEAREST).filter(ImageFilter.GaussianBlur(cell / 2))
        im.paste(region, box)
    return im


def derive(path: Path, quality: str, page_long_mm: float, placeholder: bool = False,
           redact_boxes: list | None = None) -> dict:
    prof = PROFILES[quality]
    long_px = int(page_long_mm / 25.4 * prof["ppi"])
    CACHE.mkdir(parents=True, exist_ok=True)
    key = _key(path, quality, long_px, repr(redact_boxes or ""))
    with Image.open(path) as src:
        src = ImageOps.exif_transpose(src)
        ow, oh = src.size
        has_alpha = src.mode in ("RGBA", "LA", "PA") or "transparency" in src.info
        ext = ".png" if has_alpha else ".jpg"
        out = CACHE / f"{key}{ext}"
        if not out.exists():
            im = _to_srgb(src)
            if redact_boxes:
                im = redact(im.copy(), redact_boxes)
            if max(im.size) > long_px:
                im.thumbnail((long_px, long_px), Image.LANCZOS)
            if has_alpha:
                im.save(out, optimize=True)
            else:
                im.convert("RGB").save(out, quality=prof["jpeg_quality"], optimize=True,
                                       progressive=True, icc_profile=ImageCms.ImageCmsProfile(SRGB).tobytes())
        with Image.open(out) as d:
            w, h = d.size
            lum = lower_left_luminance(d)
    return {
        "src": "/" + out.relative_to(ROOT).as_posix(),
        "w": w, "h": h, "orig_w": ow, "orig_h": oh,
        "orig": path.relative_to(ROOT).as_posix(),
        "lum": lum, "placeholder": placeholder, "redacted": bool(redact_boxes),
    }
