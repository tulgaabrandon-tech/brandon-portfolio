"""Extract BrandOn logo artwork from the brandbook as vector PDF and SVG.

Interim source until the designer's master logo files arrive. Text in the
brandbook (the logotype is live Gramatika text) is converted to outlines.
"""
from pathlib import Path
import re
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "brand/source/brandbook-reduced.pdf"
OUT = ROOT / "brand/logo"
RED, DARK, BLACK, WHITE = "#DA1F34", "#414042", "#000000", "#FFFFFF"

# (name, page index, rough clip in pt)
ITEMS = [
    ("mark", 2, (520, 440, 716, 640)),
    ("logotype", 2, (1075, 470, 1530, 615)),
    ("lockup", 5, (625, 440, 1295, 640)),
]


def tight(src, pno, rough):
    """Shrink a rough clip to the inked area by rendering it at 8x."""
    rough = pymupdf.Rect(rough)
    pix = src[pno].get_pixmap(clip=rough, matrix=pymupdf.Matrix(8, 8), alpha=False)
    w, h, s = pix.width, pix.height, pix.samples
    xs, ys = [], []
    for y in range(0, h):
        row = s[y * w * 3:(y + 1) * w * 3]
        for x in range(0, w):
            if min(row[x * 3:x * 3 + 3]) < 245:
                xs.append(x); ys.append(y)
    k = 8
    return pymupdf.Rect(rough.x0 + min(xs) / k, rough.y0 + min(ys) / k,
                        rough.x0 + (max(xs) + 1) / k, rough.y0 + (max(ys) + 1) / k)


def recolor(svg, colour):
    """One-colour variant: every filled shape, including glyph outlines that
    rely on the default black fill, gets the given colour."""
    svg = re.sub(r'fill="#[0-9a-fA-F]{6}"', f'fill="{colour}"', svg)
    return re.sub(r'<path(?![^>]*fill=)', f'<path fill="{colour}"', svg)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    src = pymupdf.open(SRC)
    for name, pno, rough in ITEMS:
        clip = tight(src, pno, rough)
        doc = pymupdf.open()
        page = doc.new_page(width=clip.width, height=clip.height)
        page.show_pdf_page(page.rect, src, pno, clip=clip)
        svg = page.get_svg_image(text_as_path=True)
        (OUT / f"{name}-original.svg").write_text(svg)
        # colour variants: positive (as in brandbook), white (reversed), black (one colour)
        fills = set(re.findall(r'fill="(#[0-9a-fA-F]{6})"', svg))
        (OUT / f"{name}-white.svg").write_text(recolor(svg, WHITE))
        (OUT / f"{name}-black.svg").write_text(recolor(svg, BLACK))
        (OUT / f"{name}-red.svg").write_text(recolor(svg, RED))
        print(name, round(clip.width, 2), round(clip.height, 2), sorted(fills))


if __name__ == "__main__":
    main()
