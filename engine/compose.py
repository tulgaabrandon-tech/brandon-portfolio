"""Page geometry, image mosaics, film links and QR codes.

Everything here is computed in millimetres on the trim box, so the Typst
templates only place what they are given. Geometry mirrors templates/lib.typ.
"""
from __future__ import annotations

import hashlib
import itertools
import re
from dataclasses import dataclass
from pathlib import Path

import segno

from .library import ROOT

QR_DIR = ROOT / "build/qr"


@dataclass
class Geo:
    W: float
    H: float
    M: float
    G: float
    NC: int

    @classmethod
    def of(cls, fmt: dict) -> "Geo":
        return cls(fmt["width_mm"], fmt["height_mm"], fmt["margin_mm"], fmt["gutter_mm"], fmt["columns"])

    @property
    def colw(self) -> float:
        return (self.W - 2 * self.M - (self.NC - 1) * self.G) / self.NC

    def cx(self, n: int) -> float:
        return self.M + n * (self.colw + self.G)

    def span(self, n: int) -> float:
        return n * self.colw + (n - 1) * self.G


# ---- Mosaic ---------------------------------------------------------------------
MAX_CROP = 0.18      # a tile may lose up to this share of its image to fill the area


def _rows(ratios, w, h, gap, x0, y0):
    """Best justified-row layout of `ratios` (order kept) in a w x h box.
    Returns (score, tiles) with tiles as (index, x, y, w, h)."""
    n = len(ratios)
    best = (-9, [])
    for cuts in itertools.product((0, 1), repeat=n - 1):
        rows, cur = [], [0]
        for i, c in enumerate(cuts, 1):
            if c:
                rows.append(cur)
                cur = [i]
            else:
                cur.append(i)
        rows.append(cur)
        heights = [(w - (len(r) - 1) * gap) / sum(ratios[i] for i in r) for r in rows]
        total = sum(heights) + (len(rows) - 1) * gap
        avail = h - (len(rows) - 1) * gap
        f = avail / (total - (len(rows) - 1) * gap)        # height scale to fill exactly
        if f >= 1 - MAX_CROP and f <= 1 / (1 - MAX_CROP):  # stretch rows, crop a little
            scale_w, crop = 1.0, abs(1 - f) / max(f, 1)
            heights = [hh * f for hh in heights]
            cover = 1.0
        elif f < 1:                                         # too tall: shrink, keep top-left
            scale_w, crop = f, 0.0
            heights = [hh * f for hh in heights]
            cover = f
        else:                                               # too short: leave space
            scale_w, crop = 1.0, 0.0
            cover = 1 / f
        # anchored top-left: images start at the title line and the text gutter,
        # so any spare room falls to the outer edges, never between text and images
        tiles, y = [], y0
        for r, hh in zip(rows, heights):
            rw = w * scale_w
            nat = [ratios[i] * hh for i in r]
            k = (rw - (len(r) - 1) * gap) / sum(nat)
            x = x0
            for i, nw in zip(r, nat):
                tiles.append((i, x, y, nw * k, hh))
                x += nw * k + gap
            y += hh + gap
        smallest = min(t[3] * t[4] for t in tiles) / (w * h)
        score = cover - 1.5 * crop - (0.3 if smallest < 0.03 else 0) - 0.02 * len(rows)
        if score > best[0]:
            best = (score, tiles)
    return best


def mosaic(images: list[dict], x: float, y: float, w: float, h: float, gap: float) -> list[dict]:
    """Tiles for images in a box: justified rows, or the first image as a full-height
    hero beside rows of the rest, whichever fills the box with less cropping."""
    if not images:
        return []
    ratios = [im["w"] / im["h"] for im in images]
    options = [_rows(ratios, w, h, gap, x, y)]
    if len(images) >= 3:
        hw = min(h * ratios[0], w * 0.6)
        crop0 = max(0.0, 1 - hw / (h * ratios[0]))
        if crop0 <= MAX_CROP:
            s, rest = _rows(ratios[1:], w - hw - gap, h, gap, x + hw + gap, y)
            rest = [(i + 1, *t) for i, *t in rest]
            options.append((s - 1.5 * crop0 + 0.03, [(0, x, y, hw, h)] + rest))
    _, tiles = max(options, key=lambda o: o[0])
    return [{"image": images[i], "x": tx, "y": ty, "w": tw, "h": th} for i, tx, ty, tw, th in tiles]


# ---- Films ----------------------------------------------------------------------
def short_url(url: str) -> str:
    u = re.sub(r"^https?://(www\.)?", "", url).rstrip("/")
    u = u.replace("facebook.com/", "fb.com/").replace("youtube.com/watch?v=", "youtu.be/")
    return u


def qr(url: str) -> str:
    QR_DIR.mkdir(parents=True, exist_ok=True)
    out = QR_DIR / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".svg")
    if not out.exists():
        segno.make(url, error="m").save(out, kind="svg", dark="#111111", light=None, border=0, scale=10)
    return "/" + out.relative_to(ROOT).as_posix()


def film(entry: dict | None, title: str | None) -> dict | None:
    if entry is None:
        return None
    url = entry.get("url")
    return {"title": title, "url": url, "short": short_url(url) if url else None,
            "qr": qr(url) if url else None}
