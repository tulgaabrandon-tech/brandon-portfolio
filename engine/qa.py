"""Automated and visual inspection of a built PDF.

Errors fail the build. Warnings are reported for a human decision.
Every page is rendered to PNG and a contact sheet is made for visual review:
the build succeeding is not proof the document is right.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pymupdf
import typst
from fontTools.ttLib import TTFont
from PIL import Image, ImageStat

from . import fonts as fontlib
from .library import ROOT

MM = 72 / 25.4
PPI_MIN = {"screen": 120, "print": 240}
CROP_WARN = 0.25
EDGE_SAFE_MM = 5
MONGOLIAN = set("ӨөҮү")


def psn(name: str) -> str:
    """PostScript names differ in spaces and hyphens between the font file and the PDF."""
    return "".join(ch for ch in (name or "") if ch not in " -")


def fonts_report(pdf: Path, errors: list, allowed: dict):
    """Every font in the PDF must be embedded and belong to the edition's type set."""
    names = set()
    doc = pymupdf.open(pdf)
    seen = set()
    for page in doc:
        for xref, ext, _type, base, *_ in page.get_fonts(full=True):
            if xref in seen:
                continue
            seen.add(xref)
            name = base.split("+")[-1]
            for suffix in ("-Identity-H", "-Identity-V"):
                name = name.removesuffix(suffix)
            names.add(name)
            if psn(name) not in allowed:
                errors.append(f"font not allowed: {name}")
            if ext in ("n/a", ""):
                errors.append(f"font not embedded: {name}")
    return sorted(names)


def check(pdf: Path, data: dict, work: Path, compile_args: dict, notes: list) -> bool:
    errors, warnings = [], list(notes)
    fmt = data["format"]
    quality = "print" if fmt["bleed_mm"] else "screen"
    doc = pymupdf.open(pdf)

    # pages and geometry
    if len(doc) != len(data["pages"]):
        errors.append(f"page count {len(doc)} differs from plan {len(data['pages'])}")
    ew = (fmt["width_mm"] + 2 * fmt["bleed_mm"]) * MM
    eh = (fmt["height_mm"] + 2 * fmt["bleed_mm"]) * MM
    for i, page in enumerate(doc, 1):
        if abs(page.rect.width - ew) > 0.5 or abs(page.rect.height - eh) > 0.5:
            errors.append(f"p{i}: size {page.rect.width:.1f} x {page.rect.height:.1f} pt, expected {ew:.1f} x {eh:.1f}")

    inst = fontlib.installed()
    tset = data["type"]
    allowed = {psn(ps): cmap for fam in {tset["family"], tset["sharp"], tset["hand"], tset.get("fallback")}
               for ps, cmap in inst.get(fam, {}).items()}
    font_names = fonts_report(pdf, errors, allowed)

    # records left by the templates
    raw = typst.query(str(ROOT / "templates/main.typ"), "<qa>", field="value", **compile_args)
    records = json.loads(raw)
    image_pages = set()
    for r in records:
        if r["kind"] == "overflow":
            errors.append(f"p{r['page']}: text overflows '{r['id']}' by {r['need_mm'] - r['have_mm']:.1f} mm")
        elif r["kind"] == "needed":
            (warnings if data.get("draft") else errors).append(f"p{r['page']}: needed: {r['what']}")
        elif r["kind"] == "image":
            image_pages.add(r["page"])
            fw, fh, pw, ph = r["frame_w_mm"], r["frame_h_mm"], r["px_w"], r["px_h"]
            s = max(fw / pw, fh / ph) if r["fit"] == "cover" else min(fw / pw, fh / ph)
            crop = 1 - (fw * fh) / (pw * s * ph * s) if r["fit"] == "cover" else 0
            src = next((im for pg in data["pages"] for im in ([pg.get("image")] + (pg.get("images") or [])
                        + [t["image"] for t in pg.get("tiles") or []]
                        + [t["image"] for grp in pg.get("groups") or [] for t in grp.get("tiles") or []])
                        if im and im["src"] == r["src"]), None)
            orig_scale = (src["orig_w"] / src["w"]) if src else 1
            ppi = 25.4 / s * orig_scale
            name = src["orig"] if src else r["src"]
            if ppi < PPI_MIN[quality] and not (src and src.get("placeholder")):
                warnings.append(f"p{r['page']}: low resolution {ppi:.0f} ppi for {name} (min {PPI_MIN[quality]})")
            if crop > CROP_WARN:
                warnings.append(f"p{r['page']}: {crop:.0%} of {name} cropped in '{r['id']}'")

    # text: Mongolian coverage, edge safety, folios
    missing_glyphs: dict = {}
    all_text = ""
    trim = pymupdf.Rect(fmt["bleed_mm"] * MM, fmt["bleed_mm"] * MM,
                        ew - fmt["bleed_mm"] * MM, eh - fmt["bleed_mm"] * MM)
    safe = EDGE_SAFE_MM * MM
    for i, page in enumerate(doc, 1):
        t = page.get_text()
        all_text += t
        if "�" in t:
            errors.append(f"p{i}: unmapped character in text layer")
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    face = span["font"].split("+")[-1]
                    cmap = allowed.get(psn(face))
                    if cmap is not None:
                        missing_glyphs.setdefault(face, set()).update(
                            c for c in span["text"] if c.strip() and ord(c) not in cmap)
        for b in page.get_text("blocks", flags=pymupdf.TEXT_ACCURATE_BBOXES):
            r = pymupdf.Rect(b[:4])
            if r.x0 < trim.x0 + safe or r.y0 < trim.y0 + safe or r.x1 > trim.x1 - safe or r.y1 > trim.y1 - safe:
                if r.width * r.height > 1 and "PLACEHOLDER" not in b[4]:
                    warnings.append(f"p{i}: text within {EDGE_SAFE_MM} mm of the trim edge: '{b[4].strip()[:30]}'")
        layout = data["pages"][i - 1]["layout"] if i <= len(data["pages"]) else "?"
        if data.get("numbering") and layout not in ("cover", "closing"):
            folio_zone = pymupdf.Rect(trim.x1 - 40 * MM, trim.y1 - 12 * MM, trim.x1, trim.y1)
            if str(i) not in page.get_text(clip=folio_zone).split():
                errors.append(f"p{i}: page number missing or wrong")
    for face, chars in missing_glyphs.items():
        if chars:
            errors.append(f"characters not in {face}: {''.join(sorted(chars))}")
    mn_seen = sorted(MONGOLIAN & set(all_text))

    # renders: empty pages, contact sheet
    pages_dir = work / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)
    for old in pages_dir.glob("*.png"):
        old.unlink()
    subprocess.run(["pdftoppm", "-r", "40", "-png", str(pdf), str(pages_dir / "p")], check=True)
    thumbs = sorted(pages_dir.glob("p-*.png"))
    for i, t in enumerate(thumbs, 1):
        with Image.open(t) as im:
            if max(ImageStat.Stat(im.convert("L")).stddev) < 1.0 and i not in image_pages:
                errors.append(f"p{i}: page looks empty")
    sheet = contact_sheet(thumbs, work / "contact.png")

    report = [f"# QA: {pdf.name}", "",
              f"Pages: {len(doc)}  |  size {fmt['width_mm']} x {fmt['height_mm']} mm, bleed {fmt['bleed_mm']} mm  |  {quality}",
              f"Fonts: {', '.join(font_names)}",
              f"Mongolian characters rendered: {''.join(mn_seen) or 'none on these pages'}",
              f"Images checked: {sum(1 for r in records if r['kind'] == 'image')}",
              f"Contact sheet: {sheet.relative_to(ROOT)}", "",
              f"## Errors ({len(errors)})", *[f"- {e}" for e in errors], "",
              f"## Warnings ({len(warnings)})", *[f"- {w}" for w in warnings]]
    (work / "qa.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"QA: {len(errors)} errors, {len(warnings)} warnings -> {(work / 'qa.md').relative_to(ROOT)}")
    for e in errors:
        print("  ERROR", e)
    for w in warnings:
        print("  warn ", w)
    return not errors


def contact_sheet(thumbs: list[Path], out: Path, per_row: int = 4) -> Path:
    if not thumbs:
        return out
    ims = [Image.open(t).convert("RGB") for t in thumbs]
    w, h = ims[0].size
    gap = 12
    rows = (len(ims) + per_row - 1) // per_row
    sheet = Image.new("RGB", (per_row * (w + gap) + gap, rows * (h + gap) + gap), (200, 200, 200))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((w, h)), (gap + (i % per_row) * (w + gap), gap + (i // per_row) * (h + gap)))
    sheet.save(out)
    return out
