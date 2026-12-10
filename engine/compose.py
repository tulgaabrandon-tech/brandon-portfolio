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


# ---- Bento ----------------------------------------------------------------------------
# A bento is a modular grid used with intent (see docs/WORKFLOW.md, "Image layout"):
#   1. cells sit on the page's own column grid and a matching row grid, never in between
#   2. the cells fill the whole image area: one outer rectangle, no floating gaps
#   3. one uniform gutter between all cells
#   4. one hero: the first image gets the single largest cell
#   5. varied sizes for hierarchy, but every cell at least 2 x 2 modules
#   6. images fill their cell (cover); cells are matched to image shapes so crops stay small
MIN_SPAN = 2


def _parts(c: int, r: int, n: int, memo: dict) -> list[tuple]:
    """Every guillotine split of a c x r module box into n cells, as (x, y, w, h) tuples."""
    key = (c, r, n)
    if key in memo:
        return memo[key]
    out = []
    if n == 1:
        out.append(((0, 0, c, r),))
    else:
        for k in range(1, n):
            for cut in range(MIN_SPAN, c - MIN_SPAN + 1):          # vertical cut
                if cut * r < k * MIN_SPAN * MIN_SPAN or (c - cut) * r < (n - k) * MIN_SPAN * MIN_SPAN:
                    continue
                for a in _parts(cut, r, k, memo):
                    for b in _parts(c - cut, r, n - k, memo):
                        out.append(a + tuple((x + cut, y, w, h) for x, y, w, h in b))
            for cut in range(MIN_SPAN, r - MIN_SPAN + 1):          # horizontal cut
                if c * cut < k * MIN_SPAN * MIN_SPAN or c * (r - cut) < (n - k) * MIN_SPAN * MIN_SPAN:
                    continue
                for a in _parts(c, cut, k, memo):
                    for b in _parts(c, r - cut, n - k, memo):
                        out.append(a + tuple((x, y + cut, w, h) for x, y, w, h in b))
        out = list(dict.fromkeys(tuple(sorted(p)) for p in out))
    memo[key] = out
    return out


def bento(images: list[dict], x: float, y: float, w: float, h: float, gap: float,
          cols: int, unit_w: float) -> list[dict]:
    """Tiles for images on a cols x rows module grid that fills x, y, w, h exactly."""
    if not images:
        return []
    images = images[:8]
    rows = max(MIN_SPAN, round((h + gap) / (unit_w + gap)))
    uh = (h - (rows - 1) * gap) / rows
    n = len(images)
    ar = [im["w"] / im["h"] for im in images]
    best = None
    memo: dict = {}
    while n >= 1:
        cand = _parts(cols, rows, n, memo)
        if cand:
            break
        n -= 1                                   # too many images for the grid: drop the last
    import math
    for part in cand:
        cells = [(cx, cy, cw, ch, cw * unit_w + (cw - 1) * gap, ch * uh + (ch - 1) * gap) for cx, cy, cw, ch in part]
        areas = [c[4] * c[5] for c in cells]
        order = sorted(range(n), key=lambda i: -areas[i])
        hero = order[0]
        pen = 0.0
        if n >= 3:
            share = areas[hero] / sum(areas)
            if len(order) > 1 and areas[order[1]] > 0.6 * areas[hero]:
                pen += 0.5                      # no clear hero: the hero is clearly the largest
            if share < 0.3:
                pen += (0.3 - share) * 2
        if n >= 4 and len({(c[2], c[3]) for c in cells}) == 1:
            pen += 0.2                          # all the same size: a plain grid, not a bento
        rest = [i for i in range(n) if i != hero]
        # match remaining images to remaining cells by aspect ratio (rank order is optimal)
        rest_cells = sorted(rest, key=lambda i: cells[i][4] / cells[i][5])
        rest_imgs = sorted(range(1, n), key=lambda j: ar[j])
        assign = {hero: 0, **{ci: ij for ci, ij in zip(rest_cells, rest_imgs)}}
        crops = []
        for ci, ij in assign.items():
            ca = cells[ci][4] / cells[ci][5]
            crops.append(1 - min(ar[ij] / ca, ca / ar[ij]))
        cost = sum(crops) / n + 2.5 * max(0, max(crops) - 0.3) + 1.5 * crops[0] * (crops[0] > 0.2) + pen
        if best is None or cost < best[0]:
            best = (cost, cells, assign)
    _, cells, assign = best
    out = []
    for ci, ij in sorted(assign.items(), key=lambda kv: kv[1]):
        cx, cy, cw, ch, pw, ph = cells[ci]
        out.append({"image": images[ij], "x": x + cx * (unit_w + gap), "y": y + cy * (uh + gap),
                    "w": pw, "h": ph})
    return out


# ---- Collage (no cropping) --------------------------------------------------------------
# Every image keeps its whole frame. Images are joined in rows and columns (a guillotine
# tree) with one gutter; for each tree the exact size follows from the image shapes, so
# nothing is cut. Of all trees, the one that fills the area best wins, with a clear hero.
# The block hangs from the top-right corner of the area (title line, right margin).
def _trees(ids: tuple, ar: list, g: float, memo: dict):
    """All guillotine trees over ids in this order. Each: (p, q, tree), width = p * height + q."""
    if ids in memo:
        return memo[ids]
    if len(ids) == 1:
        out = [(ar[ids[0]], 0.0, ids[0])]
    else:
        out = []
        for k in range(1, len(ids)):
            for p1, q1, t1 in _trees(ids[:k], ar, g, memo):
                for p2, q2, t2 in _trees(ids[k:], ar, g, memo):
                    out.append((p1 + p2, q1 + q2 + g, ("row", t1, t2)))          # side by side
                    p = 1 / (1 / p1 + 1 / p2)
                    out.append((p, p * (q1 / p1 + q2 / p2 - g), ("col", t1, t2)))  # stacked
    memo[ids] = out
    return out


def _place(tree, x, y, w, ar, g, out):
    """Lay a tree out at width w; returns its height."""
    if isinstance(tree, int):
        h = w / ar[tree]
        out.append((tree, x, y, w, h))
        return h
    kind, a, b = tree
    if kind == "col":
        ha = _place(a, x, y, w, ar, g, out)
        hb = _place(b, x, y + ha + g, w, ar, g, out)
        return ha + g + hb
    # row: both children share one height H; solve from their p, q
    pa, qa = _pq(a, ar, g)
    pb, qb = _pq(b, ar, g)
    H = (w - qa - qb - g) / (pa + pb)
    wa = pa * H + qa
    _place(a, x, y, wa, ar, g, out)
    _place(b, x + wa + g, y, w - wa - g, ar, g, out)
    return H


def _pq(tree, ar, g):
    if isinstance(tree, int):
        return ar[tree], 0.0
    kind, a, b = tree
    p1, q1 = _pq(a, ar, g)
    p2, q2 = _pq(b, ar, g)
    if kind == "row":
        return p1 + p2, q1 + q2 + g
    p = 1 / (1 / p1 + 1 / p2)
    return p, p * (q1 / p1 + q2 / p2 - g)


def collage(images: list[dict], x: float, y: float, w: float, h: float, gap: float) -> list[dict]:
    if not images:
        return []
    images = images[:8]
    n = len(images)
    ar = [im["w"] / im["h"] for im in images]
    rest = list(range(1, n))
    perms = list(itertools.permutations(rest)) if n <= 6 else [tuple(rest)]
    best = None
    for perm in perms:
        for order in ((0, *perm), (*perm, 0)):            # hero first or last in the tree
            memo: dict = {}
            for p, q, tree in _trees(order, ar, gap, memo):
                H = h if p * h + q <= w else (w - q) / p
                W = p * H + q
                if H <= 0 or W <= 0:
                    continue
                cover = (W * H) / (w * h)
                tiles: list = []
                _place(tree, 0, 0, W, ar, gap, tiles)
                areas = {i: tw * th for i, _, _, tw, th in tiles}
                pen = 0.0
                if n >= 3:
                    second = max(a for i, a in areas.items() if i != 0)
                    if areas[0] < 1.3 * second:
                        pen += 0.25                          # the hero is clearly the largest
                if min(areas.values()) < 0.03 * w * h:
                    pen += 0.2                               # nothing too small to read
                score = cover - pen
                if best is None or score > best[0]:
                    best = (score, tiles)
            if n == 1:
                break
    # flush right: the block hangs from the top-right corner of the area; any spare
    # width opens up between the text and the images, not at the page edge
    used_w = max(tx + tw for _, tx, _, tw, _ in best[1])
    dx = w - used_w
    out = []
    for i, tx, ty, tw, th in sorted(best[1]):
        out.append({"image": images[i], "x": x + dx + tx, "y": y + ty, "w": tw, "h": th})
    return out
