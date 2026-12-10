"""Turn a project into a sequence of page records.

Automatic plan (layout: auto):
  1. opener   full-bleed landscape cover with the title (panel style if the
              image is light where the title sits); a portrait-only project
              opens with an info page instead
  2. info     image + number, summary and metadata, when there is text to show
  3. images   sequenced by aspect ratio so crops stay small:
                landscape 1.3 to 1.9   -> full
                panorama  > 1.9        -> framed (never cropped)
                portrait  < 0.85       -> pair (two at a time)
                square-ish             -> trio (three) or row (two)
                leftovers              -> row (natural ratios, no crop) or framed
              an image marked `fit: contain` always gets framed
  4. text     extended description, when present
The project never grows past max_pages, and a small project stays small.

Manual plan: project.yaml `layout:` as a list of pages, e.g.
  - { layout: opener, image: assets/hero.jpg }
  - { layout: pair, images: [assets/a.jpg, assets/b.jpg] }
  - { layout: framed, image: assets/logo.png, ground: white }
"""
from __future__ import annotations

from .compose import Geo, collage, film
from .library import Project, text

LANDSCAPE, PANORAMA, PORTRAIT = 1.3, 1.9, 0.85


def ratio(im):
    return im["w"] / im["h"]


def kind(im):
    r = ratio(im)
    if im.get("fit") == "contain":
        return "framed"
    if r > PANORAMA:
        return "panorama"
    if r >= LANDSCAPE:
        return "landscape"
    if r < PORTRAIT:
        return "portrait"
    return "square"


def meta_rows(p: Project, labels: dict, lang: str):
    d = p.data
    rows = []
    if d.get("client"):
        rows.append((labels["client"], str(d["client"])))
    if d.get("year"):
        rows.append((labels["year"], str(d["year"])))
    if d.get("services"):
        rows.append((labels["services"], ", ".join(text(s, lang) for s in d["services"])))
    if d.get("credits"):
        rows.append((labels["credits"], ", ".join(
            f"{text(c.get('role'), lang)}: {c.get('name')}" if isinstance(c, dict) else str(c)
            for c in d["credits"])))
    return rows


def plan_project(p: Project, images: dict, no: str, lang: str, labels: dict, max_pages: int,
                 fmt: dict | None = None) -> list[dict]:
    """images: file -> derived image record (with caption/fit merged in)."""
    d = p.data
    name = text(d.get("name"), lang)
    cat = labels["categories"].get(d.get("category"), d.get("category")) if d.get("category") else None
    running = f"{no}  {name}"
    base = {"no": no, "name": name, "client": d.get("client"), "category": cat,
            "year": d.get("year"), "running": running}

    if isinstance(d.get("layout"), list):
        if any(item.get("layout") in CASE_LAYOUTS for item in d["layout"]):
            return case_pages(p, images, base, Geo.of(fmt), lang, labels)[:max_pages]
        return manual(d["layout"], images, base)[:max_pages]

    pool = [images[i["file"]] for i in p.images() if i["file"] in images]
    pages: list[dict] = []
    summary = text(d.get("summary"), lang)
    rows = meta_rows(p, labels, lang)

    # 1 opener
    land = next((im for im in pool if kind(im) == "landscape"), None)
    if land:
        pool.remove(land)
        style = "panel" if land["lum"] > 0.62 else "overlay"
        pages.append({**base, "layout": "opener", "image": land, "style": style})
        if summary or rows:
            portrait = next((im for im in pool if kind(im) in ("portrait", "square")), None)
            if portrait:
                pool.remove(portrait)
            pages.append({**base, "layout": "info", "image": portrait, "title": None,
                          "summary": summary, "meta": rows})
    else:
        first = pool.pop(0) if pool else None
        pages.append({**base, "layout": "info", "image": first, "title": name,
                      "summary": summary, "meta": rows})

    # 3 images by aspect
    desc = text(d.get("description"), lang)
    reserve = 1 if desc else 0
    image_pages = sequence(pool, base)
    room = max(0, max_pages - len(pages) - reserve)
    pages += image_pages[:room]

    # 4 text
    if desc and len(pages) < max_pages:
        paras = desc if isinstance(desc, list) else [x for x in str(desc).split("\n\n") if x.strip()]
        pages.append({**base, "layout": "text", "label": cat, "title": name, "paragraphs": paras})
    return pages


def sequence(pool: list[dict], base: dict) -> list[dict]:
    groups = {"landscape": [], "panorama": [], "portrait": [], "square": [], "framed": []}
    order = []
    for im in pool:
        groups[kind(im)].append(im)
        order.append(im)
    out = []
    # walk in gallery order, consuming groups so the designer's order mostly survives
    used = set()

    def take(k, n):
        got = [im for im in groups[k] if id(im) not in used][:n]
        for im in got:
            used.add(id(im))
        return got

    for im in order:
        if id(im) in used:
            continue
        k = kind(im)
        if k == "landscape":
            out.append({**base, "layout": "full", "image": take(k, 1)[0],
                        "caption": im.get("caption")})
        elif k in ("panorama", "framed"):
            got = take(k, 1)[0]
            out.append({**base, "layout": "framed", "image": got,
                        "ground": got.get("ground", "black"), "caption": got.get("caption")})
        elif k == "portrait":
            got = take(k, 2)
            if len(got) == 2:
                out.append({**base, "layout": "pair", "images": got})
            else:
                extra = take("square", 1)
                out.append({**base, "layout": "row", "images": got + extra} if extra
                           else {**base, "layout": "framed", "image": got[0], "ground": "black"})
        else:
            got = take(k, 3)
            if len(got) == 3:
                out.append({**base, "layout": "trio", "images": got})
            elif len(got) == 2:
                out.append({**base, "layout": "row", "images": got})
            else:
                extra = take("portrait", 1)
                out.append({**base, "layout": "row", "images": got + extra} if extra
                           else {**base, "layout": "framed", "image": got[0], "ground": "black"})
    return out


def manual(spec: list, images: dict, base: dict) -> list[dict]:
    out = []
    for item in spec:
        page = {**base, **{k: v for k, v in item.items() if k not in ("image", "images")}}
        if "image" in item:
            page["image"] = images[item["image"]]
        if "images" in item:
            page["images"] = [images[f] for f in item["images"]]
        out.append(page)
    return out


# ---- Case pages (one fixed text column, image mosaic beside it) ----------------------
CASE_LAYOUTS = {"case", "wall", "brands"}
BLOCKS = (("challenge", "challenge"), ("insight", "insight"), ("idea", "solution"), ("result", "result"))


def case_area(g: Geo):
    """Image area of a case page: page columns 5 to 12, margin to margin."""
    x = g.cx(4)
    return x, g.M, g.W - g.M - x, g.H - 2 * g.M


def case_pages(p: Project, images: dict, base: dict, g: Geo, lang: str, labels: dict) -> list[dict]:
    d = p.data
    L = labels["case"]
    films = d.get("films") or []
    f = film(films[0], text(films[0].get("title"), lang)) if films else None
    head = {**base, "context": text(d.get("context"), lang),
            "services": ", ".join(text(s, lang) for s in d.get("services") or []) or None,
            "needed_items": list(d.get("needed") or [])}
    pages = []
    for item in d["layout"]:
        kind = item["layout"]
        ims = [images[x] for x in item.get("images") or []]
        if kind == "case":
            # Campaigns always tell the whole story (Challenge, Insight, Solution, Result)
            # and end in a row of numbers; other work shows only what it has.
            campaign = d.get("category") == "campaign"
            case = d.get("case") or {}
            blocks = [{"label": L[lab], "key": key, "text": text(case.get(key), lang)}
                      for key, lab in BLOCKS if campaign or text(case.get(key), lang)]
            hl = d.get("highlight")
            stats = [{"figure": str(st["figure"]), "label": text(st["label"], lang)} for st in d.get("stats") or []]
            stats_needed = campaign and not stats
            x, y, w, h = case_area(g)
            band = 28 if (stats or stats_needed) else 0      # numbers row under the images
            tiles = collage(ims, x, y, w, h - band, g.G)
            page_film = f if f and f["url"] else None
            if tiles and page_film:
                big = max(tiles, key=lambda t: t["w"] * t["h"])
                big["link"] = page_film["url"]
            page = {**head, "layout": "case", "blocks": blocks, "tiles": tiles,
                    "area": {"x": x, "y": y, "w": w, "h": h - band},
                    "stats": stats, "stats_needed": stats_needed,
                    "stats_y": (max(t["y"] + t["h"] for t in tiles) if tiles else y + h - band) + 6 if band else None,
                    "stats_x": min(t["x"] for t in tiles) if tiles else x,
                    "highlight": {"figure": hl["figure"], "label": text(hl["label"], lang)} if hl else None,
                    "film": page_film}
            if campaign:
                missing = [b_["label"] for b_ in blocks if not b_["text"]]
                page["needed_items"] = list(head["needed_items"]) + \
                    ([f"Case text: {', '.join(missing).lower()}"] if missing else []) + \
                    (["Result numbers, 3 to 5 (row under the images)"] if stats_needed else [])
            pages.append(page)
        elif kind == "wall":
            top = g.M + g.H * 0.17
            tiles = collage(ims, g.M, top, g.W - 2 * g.M, g.H - top - g.M - 3, g.G)
            pages.append({**head, "layout": "wall", "caption": text(item.get("caption"), lang),
                          "tiles": tiles})
        elif kind == "brands":
            groups = d.get("groups") or []
            n = max(1, len(groups))
            cw = (g.W - 2 * g.M - (n - 1) * g.G) / n
            top = g.M + g.H * 0.31
            ch = (g.H - top - g.M - 3 - g.G) / 2
            cols = []
            for k, grp in enumerate(groups):
                x = g.M + k * (cw + g.G)
                tiles = [{"image": images[f_], "x": x, "y": top + j * (ch + g.G), "w": cw, "h": ch}
                         for j, f_ in enumerate(grp.get("images", [])[:2])]
                cols.append({"name": grp["name"], "note": text(grp.get("note"), lang), "x": x,
                             "w": cw, "tiles": tiles})
            pages.append({**head, "layout": "brands", "groups": cols, "top": top})
    for pg in pages[1:]:          # open items are listed once, on the project's first page
        pg["needed_items"] = []
    return pages
