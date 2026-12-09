"""Ingest raw project material into a draft project.

    .venv/bin/python -m engine.ingest <file-or-folder> [...] --id <project-id> [--name "Title"]

Accepts PDFs, images (jpg, png, webp, tif), videos (mp4, mov, m4v, webm),
plain text (txt, md) and folders of any mix. It:
  - copies every input unchanged into library/projects/<id>/source/
  - copies images to assets/ at original resolution (duplicates skipped)
  - from PDFs: extracts text, metadata and embedded images (small ones skipped),
    and renders each page for review in build/ingest/<id>/pages/
  - from videos: records them and grabs a poster frame into assets/
  - writes project.yaml with status: draft and only what the files prove,
    and notes.md with an inventory, extracted text and the open questions

It never writes descriptions, dates, clients or credits it cannot read from
the material. The editorial step (choosing images, writing text, approval)
comes after, by a person or by Claude following CLAUDE.md.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
from pathlib import Path

import pymupdf
import yaml
from PIL import Image, ImageOps

from .library import PROJECTS, ROOT, IMAGE_EXT
from .qa import contact_sheet

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm"}
TEXT_EXT = {".txt", ".md"}
MIN_PDF_IMAGE_PX = 800        # embedded images smaller than this are icons or logos
# Likely frame (mm, incl. bleed) per image shape, for the resolution estimate:
# landscape fills the page, portrait takes half a page (pair), square the large
# trio frame.
PLACEMENT_MM = {"landscape": (306, 206), "portrait": (153, 206), "square": (198, 206)}


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "project"


def sha(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()


def walk(inputs):
    for i in inputs:
        p = Path(i)
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and not f.name.startswith("."):
                    yield f, f.relative_to(p.parent)
        elif p.is_file():
            yield p, Path(p.name)
        else:
            raise SystemExit(f"not found: {i}")


def image_info(path: Path) -> dict:
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im)
        w, h = im.size
    r = w / h
    shape = "landscape" if r >= 1.3 else "portrait" if r < 0.85 else "square"
    fw, fh = PLACEMENT_MM[shape]
    mm_per_px = max(fw / w, fh / h)          # cover fit
    return {"w": w, "h": h, "ratio": round(r, 3), "shape": shape, "ppi": round(25.4 / mm_per_px)}


def ingest(inputs, pid: str, name: str | None = None) -> Path:
    proj = PROJECTS / pid
    src_dir, assets = proj / "source", proj / "assets"
    review = ROOT / "build/ingest" / pid
    for d in (src_dir, assets, review / "pages"):
        d.mkdir(parents=True, exist_ok=True)

    seen = {sha(f) for f in assets.glob("*") if f.is_file()}
    inventory, texts, pdf_notes, videos, new_assets = [], [], [], [], []

    for f, rel in walk(inputs):
        dest = src_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            shutil.copy2(f, dest)
        ext = f.suffix.lower()

        if ext in IMAGE_EXT:
            h = sha(f)
            if h in seen:
                inventory.append((rel.as_posix(), "image (duplicate, skipped)", ""))
                continue
            seen.add(h)
            target = assets / f"{slug(f.stem)}{ext}"
            n = 2
            while target.exists():
                target = assets / f"{slug(f.stem)}-{n}{ext}"; n += 1
            shutil.copy2(f, target)
            info = image_info(target)
            new_assets.append((target, info))
            inventory.append((rel.as_posix(), "image", f"{info['w']} x {info['h']} px, {info['shape']}, "
                              f"{info['ppi']} ppi as placed"))

        elif ext == ".pdf":
            doc = pymupdf.open(f)
            meta = {k: v for k, v in (doc.metadata or {}).items() if v}
            pdf_notes.append(f"### {rel.as_posix()}\n\n{len(doc)} pages, "
                             f"{doc[0].rect.width:.0f} x {doc[0].rect.height:.0f} pt. "
                             f"Metadata: {meta or 'none'}\n")
            for pno, page in enumerate(doc, 1):
                t = page.get_text().strip()
                if t:
                    pdf_notes.append(f"**Page {pno}**\n\n" + "\n".join(f"> {line}" for line in t.splitlines() if line.strip()) + "\n")
                page.get_pixmap(dpi=60).save(review / "pages" / f"{slug(f.stem)}-p{pno:03d}.png")
                for k, img in enumerate(page.get_images(full=True), 1):
                    xref = img[0]
                    try:
                        pix = pymupdf.Pixmap(doc, xref)
                    except Exception:
                        continue
                    if max(pix.width, pix.height) < MIN_PDF_IMAGE_PX:
                        continue
                    if pix.n - pix.alpha >= 4:
                        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                    data = pix.tobytes("png")
                    h = hashlib.sha1(data).hexdigest()
                    if h in seen:
                        continue
                    seen.add(h)
                    target = assets / f"{slug(f.stem)}-p{pno:03d}-{k}.png"
                    target.write_bytes(data)
                    info = image_info(target)
                    new_assets.append((target, info))
            inventory.append((rel.as_posix(), "pdf", f"{len(doc)} pages, page renders in build/ingest/{pid}/pages/"))

        elif ext in VIDEO_EXT:
            poster = assets / f"{slug(f.stem)}-poster.jpg"
            if shutil.which("ffmpeg") and not poster.exists():
                subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "1", "-i", str(f), "-frames:v", "1",
                                "-q:v", "2", str(poster)], check=False)
            dur = ""
            if shutil.which("ffprobe"):
                r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                    "-of", "csv=p=0", str(f)], capture_output=True, text=True)
                dur = f"{float(r.stdout.strip() or 0):.0f} s"
            videos.append({"file": f"source/{rel.as_posix()}", "url": None, "caption": None})
            if poster.exists():
                new_assets.append((poster, image_info(poster)))
            inventory.append((rel.as_posix(), "video", dur + (", poster frame saved" if poster.exists() else "")))

        elif ext in TEXT_EXT:
            texts.append(f"### {rel.as_posix()}\n\n" + f.read_text(encoding="utf-8", errors="replace").strip() + "\n")
            inventory.append((rel.as_posix(), "text", ""))
        else:
            inventory.append((rel.as_posix(), "other (kept in source)", ""))

    # project.yaml: only what the files prove; never overwrite an existing record
    y = proj / "project.yaml"
    if not y.exists():
        ranked = sorted(new_assets, key=lambda a: a[1]["w"] * a[1]["h"], reverse=True)
        cover = next((a for a in ranked if a[1]["shape"] == "landscape"), ranked[0] if ranked else None)
        gallery = [a for a in new_assets if a is not cover]
        record = {
            "name": {"en": name, "mn": None},
            "client": None, "year": None, "category": None, "services": [],
            "summary": {"en": None, "mn": None},
            "description": {"en": None, "mn": None},
            "credits": [],
            "cover": cover[0].relative_to(proj).as_posix() if cover else None,
            "gallery": [{"file": a[0].relative_to(proj).as_posix()} for a in gallery],
            "video": videos,
            "source_pdf": next((f"source/{r}" for r, kind, _ in inventory if kind == "pdf"), None),
            "priority": 50, "status": "draft", "tags": [], "layout": "auto",
        }
        y.write_text("# Draft from engine/ingest.py. Fill only from confirmed information.\n"
                     + yaml.safe_dump(record, allow_unicode=True, sort_keys=False, width=100), encoding="utf-8")

    low = [a for a in new_assets if a[1]["ppi"] < 240]
    notes = [f"# {pid}: ingestion notes", "",
             "## Inventory", "", "| File | Type | Details |", "| --- | --- | --- |",
             *[f"| {a} | {b} | {c} |" for a, b, c in inventory], ""]
    if low:
        notes += ["## Low resolution", "", "Under 240 ppi in their likely frame: fine on screen, soft in print:", "",
                  *[f"- assets/{a[0].name}: {a[1]['w']} x {a[1]['h']} px" for a in low], ""]
    notes += ["## Open questions", "",
              "- Project name, client, year, category, services, credits: confirm",
              "- Summary and description: to be written from confirmed facts, then approved",
              "- Image selection and order: review build/ingest/" + pid + "/assets.png", ""]
    if texts:
        notes += ["## Provided text", "", *texts]
    if pdf_notes:
        notes += ["## Text extracted from PDFs", "", *pdf_notes]
    nf = proj / "notes.md"
    if nf.exists():
        nf.write_text(nf.read_text(encoding="utf-8") + "\n\n---\n\n" + "\n".join(notes), encoding="utf-8")
    else:
        nf.write_text("\n".join(notes) + "\n", encoding="utf-8")

    # contact sheet of all assets for selection
    thumbs = []
    for a in sorted(assets.glob("*")):
        if a.suffix.lower() in IMAGE_EXT:
            t = review / "thumbs" / (a.stem + ".png")
            t.parent.mkdir(exist_ok=True)
            with Image.open(a) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((360, 240))
                canvas = Image.new("RGB", (360, 240), (30, 30, 30))
                canvas.paste(im, ((360 - im.width) // 2, (240 - im.height) // 2))
                canvas.save(t)
            thumbs.append(t)
    if thumbs:
        contact_sheet(thumbs, review / "assets.png", per_row=6)

    print(f"ingested into {proj.relative_to(ROOT)}: {len(new_assets)} new images, {len(videos)} videos, "
          f"{len(texts)} text files")
    print(f"  review: {(proj / 'notes.md').relative_to(ROOT)}, build/ingest/{pid}/assets.png")
    return proj


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--id", required=True, help="project id: <year>-<client>-<project>, lowercase, hyphens")
    ap.add_argument("--name", help="project name, if known")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.id):
        raise SystemExit("id must be lowercase letters, digits and hyphens")
    ingest(a.inputs, a.id, a.name)


if __name__ == "__main__":
    main()
