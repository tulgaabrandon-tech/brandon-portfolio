"""Build a portfolio edition.

    .venv/bin/python -m engine.build editions/full.yaml [--no-qa]

Reads the library and the edition config, derives images, plans pages, writes
build/<edition>/data.json, compiles templates/main.typ with Typst, then runs QA.
Output: output/<edition>-<YYYY-MM-DD>.pdf
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import typst

from . import compose, fonts, images, library, logos, plan, qa
from .library import ROOT, load_yaml, text


def format_spec(edition: dict) -> dict:
    tokens = load_yaml(ROOT / "design/tokens.yaml")
    fmt = dict(tokens["format"][edition["format"]])
    if edition["quality"] != "print":
        fmt["bleed_mm"] = 0
    return fmt


def section_pages(edition, agency, clients, labels, lang, warnings, today, fmt=None):
    """Pages that are not projects, in edition order. 'selected-work' is a marker."""
    pages, n_section = [], 0
    for s in edition["sections"]:
        if s == "cover":
            pages.append({"layout": "cover", "variant": edition["cover"],
                          "slogan": text(agency.get("slogan_display") or agency.get("slogan"), lang),
                          "accent": text(agency.get("slogan_accent"), lang),
                          "title": f"{edition.get('title', 'Portfolio')} {today.year}",
                          "city": text(agency.get("city"), lang),
                          "prepared_for": edition.get("prepared_for"),
                          "prepared_label": labels["prepared_for"]})
        elif s == "intro":
            paras = text(agency.get("intro", {}).get("body"), lang)
            if not paras:
                warnings.append("intro skipped: library/agency.yaml has no intro body")
                continue
            if lang != "en" and not (agency["intro"]["body"] or {}).get(lang):
                warnings.append(f"intro: no {lang} text, English used")
            pages.append({"layout": "intro", "headline": text(agency.get("intro", {}).get("headline"), lang) or agency.get("name"), "body": paras,
                          "label": labels["about"], "items_label": labels["capabilities"],
                          "items": [text(c, lang) for c in agency.get("capabilities") or []]})
        elif s == "awards":
            aw = agency.get("awards") or []
            if not aw:
                warnings.append("awards skipped: none in library/agency.yaml")
                continue
            pages.append({"layout": "awards", "title": labels["awards"],
                          "items": [{"year": str(a["year"]), "name": a["name"],
                                     "result": text(a.get("result"), lang), "win": bool(a.get("win"))}
                                    for a in aw]})
        elif s == "showreel":
            r = agency.get("showreel") or {}
            pages.append({"layout": "showreel", "title": labels["showreel"], "watch": labels["watch_reel"],
                          "film": compose.film(r, text(r.get("title"), lang)),
                          "needed_items": [] if r.get("url") else ["Showreel link, ideally unlisted YouTube or Vimeo"]})
        elif s == "divider":
            pages.append({"layout": "divider", "text": edition.get("divider_text") or labels["selected_work"]})
        elif s == "how-we-work":
            hw = agency.get("how_we_work") or {}
            team = hw.get("team") or {}
            pages.append({"layout": "howwework", "title": labels["how_we_work"],
                          "team_label": labels["team"], "process_label": labels["process"],
                          "turnaround_label": labels["turnaround"], "tz_label": labels["time_zone"],
                          "team_size": team.get("size"), "roles": team.get("roles"),
                          "process": hw.get("process"), "turnaround": text(hw.get("turnaround"), lang),
                          "time_zone": text(hw.get("time_zone"), lang),
                          "needed_items": [n for n, v in (("Team size", team.get("size")), ("Team roles", team.get("roles")),
                                                          ("Process steps", hw.get("process")),
                                                          ("Typical turnaround", hw.get("turnaround"))) if not v]})
        elif s == "capabilities":
            items = [text(c, lang) for c in agency.get("capabilities") or []]
            if not items:
                warnings.append("capabilities skipped: none in library/agency.yaml")
                continue
            pages.append({"layout": "capabilities", "label": labels["capabilities"], "items": items})
        elif s == "selected-work":
            if "divider" not in edition["sections"] and not edition["projects"].get("groups"):
                # the divider, or the group title pages, already open the work
                n_section += 1
                pages.append({"layout": "section", "no": f"{n_section:02d}",
                              "title": labels["selected_work"], "ground": "red"})
            pages.append({"layout": "@projects"})
        elif s == "videos":
            pages.append({"layout": "@videos", "title": labels["videos"]})
        elif s == "clients":
            if not clients:
                warnings.append("clients skipped: library/clients.yaml is empty")
                continue
            groups = {"international": [], "local": []}
            small_logos = []
            for c in clients:
                rec = {"name": c["name"]}
                if c.get("logo"):
                    rec["logo"] = logos.mono(library.LIB / "clients/logos" / c["logo"], c.get("mode", "ink"))
                    if rec["logo"]["small"]:
                        small_logos.append(c["name"])
                else:
                    warnings.append(f"clients: {c['name']} has no logo, set in type")
                groups["international" if c.get("international") else "local"].append(rec)
            if small_logos:
                warnings.append(f"clients: {len(small_logos)} logos are small rasters lifted from the old "
                                f"portfolio, replace with vector files ({', '.join(small_logos)})")
            pages.append({"layout": "clients", "title": labels["clients"],
                          "groups": [{"label": labels[k], "items": v} for k, v in groups.items() if v]})
        elif s == "contact":
            c = agency.get("contact") or {}
            lines, needed = [], []
            person = c.get("person")
            for key, lab in (("person", "person"), ("email", "email"), ("phone", "phone"), ("website", "web")):
                v = c.get(key)
                if key == "person" and v:
                    v = f"{v['name']}, {v['role']}" if v.get("role") else v["name"]
                lines.append({"label": labels[lab], "value": v})
                if not v:
                    needed.append({"person": "Named contact person", "email": "Email address"}.get(key, key))
            pages.append({"layout": "contact", "title": labels["contact"], "lines": lines,
                          "slogan": text(agency.get("slogan_display") or agency.get("slogan"), lang),
                          "accent": text(agency.get("slogan_accent"), lang),
                          "city": text(agency.get("city"), lang), "needed_items": needed})
        elif s == "closing":
            pages.append({"layout": "closing", "slogan": text(agency.get("slogan"), lang), "accent": text(agency.get("slogan_accent"), lang)})
        else:
            raise SystemExit(f"unknown section '{s}' in edition")
    return pages


def build(edition_path: str, run_qa: bool = True) -> Path:
    today = dt.date.today()
    edition = library.load_edition(edition_path)
    lang = edition["language"]
    labels = load_yaml(ROOT / "library/labels.yaml")[lang]
    agency = library.load_agency()
    clients = library.load_clients()
    fmt = format_spec(edition)
    warnings: list[str] = []

    all_projects = library.load_projects()
    chosen = library.select_projects(edition, all_projects)
    errors = [f"{p.id}: {e}" for p in chosen for e in p.problems]
    if errors:
        raise SystemExit("library errors:\n  " + "\n  ".join(errors))
    for p in chosen:
        gaps = [m for m in p.missing if not (p.data.get("case") is not None and m in ("summary", "credits", "year"))]
        if gaps:
            warnings.append(f"{p.id}: missing {', '.join(gaps)}")
    if not chosen:
        warnings.append("no projects match this edition")

    if lang != "en":
        if not (agency.get("slogan") or {}).get(lang):
            warnings.append(f"slogan: no {lang} text, English used")
        if any(not (c or {}).get(lang) for c in agency.get("capabilities") or []):
            warnings.append(f"capabilities: some items have no {lang} text, English used")
        for p in chosen:
            for key in ("name", "summary", "description"):
                v = p.data.get(key)
                if isinstance(v, dict) and any(v.values()) and not v.get(lang):
                    warnings.append(f"{p.id}: {key} has no {lang} text, other language used")
    fonts.build()
    tokens = load_yaml(ROOT / "design/tokens.yaml")["type"]
    set_name = edition.get("type") or tokens["default"]
    tset = dict(tokens["sets"][set_name])
    inst = fonts.installed()
    absent = [f for f in {tset["family"], tset["sharp"], tset["hand"], tset.get("fallback") or tset["family"]}
              if f not in inst]
    if absent:
        raise SystemExit(f"type set '{set_name}': no font files for {', '.join(sorted(absent))}.\n"
                         f"  Put the .otf/.ttf files in assets/fonts/<folder>/ "
                         f"({', '.join(tset.get('folders', []))}) or choose another set with `type:`.\n"
                         f"  Families found: {', '.join(sorted(inst))}")
    if not tset.get("licensed", True):
        warnings.append(f"fonts: {tset.get('note', 'unlicensed fonts')}")
    page_long = max(fmt["width_mm"], fmt["height_mm"]) + 2 * fmt["bleed_mm"]
    pages = []
    planned = section_pages(edition, agency, clients, labels, lang, warnings, today, fmt)
    if not chosen:   # no work to show: drop the Selected work opener too
        planned = [pg for i, pg in enumerate(planned)
                   if pg["layout"] != "@projects"
                   and not (pg["layout"] == "section" and i + 1 < len(planned)
                            and planned[i + 1]["layout"] == "@projects")]
    def video_pages(videos, title):
        out = []
        for k in range(0, max(1, len(videos)), 6):
            chunk = videos[k:k + 6]
            needed = [f"{v['title']}: {what}" for v in chunk for what, ok in
                      (("screenshot", v["still"]), ("link", v["url"])) if not ok]
            out.append({"layout": "videos", "title": title, "items": chunk,
                        "name": title, "needed_items": needed})
        return out

    videos = []      # every film of the chosen projects, for the video page
    for page in planned:
        if page["layout"] == "@videos":
            pages += video_pages(videos, page["title"])
            continue
        if page["layout"] != "@projects":
            pages.append(page)
            continue
        groups = edition["projects"].get("groups") or [{"title": None, "ids": [p.id for p in chosen]}]
        group_of = {i: k for k, grp in enumerate(groups) for i in grp["ids"]}
        planned_by = {k: [] for k in range(len(groups))}     # (project, pages) per group
        for p in chosen:
            derived = {}
            for entry in p.images():
                rec = images.derive(p.file(entry["file"]).resolve(), edition["quality"], page_long,
                                    placeholder=p.status == "example", redact_boxes=entry.get("redact"))
                rec["caption"] = text(entry.get("caption"), lang)
                for k in ("fit", "ground"):
                    if entry.get(k):
                        rec[k] = entry[k]
                derived[entry["file"]] = rec
            for fl in p.data.get("films") or []:
                f = compose.film(fl, text(fl.get("title"), lang))
                still = None
                if fl.get("still"):
                    still = derived.get(fl["still"]) or images.derive(
                        p.file(fl["still"]).resolve(), edition["quality"], page_long)
                videos.append({**f, "client": p.data.get("client"), "still": still})
            planned_by[group_of[p.id]].append((p, derived))
        n = 0
        no = 0
        for k, grp in enumerate(groups):
            if grp.get("films"):           # the films part: title page, then the video pages
                if videos:
                    no += 1
                    pages.append({"layout": "divider", "text": grp["title"], "no": f"{no:02d}",
                                  "names": [v["title"] for v in videos]})
                    pages += video_pages(videos, grp["title"])
                continue
            got_all = []
            for p, derived in planned_by[k]:
                got = plan.plan_project(p, derived, f"{n + len(got_all) + 1:02d}", lang, labels,
                                        edition["projects"].get("max_pages_per_project") or 8, fmt)
                if got:      # a project with only a film appears on the video page alone
                    got_all.append((p, got))
            if not got_all:
                continue
            if grp.get("title"):          # title page for each type of work, listing its projects
                no += 1
                pages.append({"layout": "divider", "text": grp["title"], "no": f"{no:02d}",
                              "names": [text(p.data.get("name"), lang) for p, _ in got_all]})
            for p, got in got_all:
                pages += got
            n += len(got_all)

    draft = bool(edition.get("draft"))
    if not tset.get("licensed", True):
        pages[0].setdefault("needed_items", []).append(tset.get("note", "Licensed font files"))
    open_items = [{"page": n, "what": pg.get("name") or pg.get("title") or pg["layout"], "items": pg["needed_items"]}
                  for n, pg in enumerate(pages, 1) if pg.get("needed_items")]
    if draft and open_items:   # appendix: three columns per page, split so each fits
        cols, col, size = [], [], 0
        for g in open_items:
            n = len(g["items"]) + 1.8
            if size + n > 25 and col:
                cols.append(col)
                col, size = [], 0
            col.append(g)
            size += n
        cols.append(col)
        for k in range(0, len(cols), 3):
            pages.append({"layout": "openitems", "title": labels["open_items"], "columns": cols[k:k + 3]})
    elif open_items:
        raise SystemExit("final edition still has open items:\n  " + "\n  ".join(
            f"p{g['page']} {g['what']}: {'; '.join(g['items'])}" for g in open_items))
    name = edition["name"]
    work = ROOT / "build" / name
    work.mkdir(parents=True, exist_ok=True)
    data = {"title": f"BrandOn Creative House: {edition.get('title', 'Portfolio')}",
            "lang": lang, "numbering": edition["numbering"], "draft": draft,
            "type": {**{k: tset[k] for k in ("family", "sharp", "hand")}, "fallback": tset.get("fallback"),
                     "hand_scale": tset.get("hand_scale", 1.0), "hand_spacing": tset.get("hand_spacing", 1.0)},
            "labels": {"needed": labels["needed"], "draft": labels["draft"], "watch": labels["watch"],
                       "screenshot": labels["screenshot"], "link": labels["link"],
                       "services": labels["case"]["services"]},
            "format": fmt, "pages": pages}
    data_path = work / "data.json"
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)
    pdf = out_dir / f"{name}-{today.isoformat()}.pdf"
    compile_args = dict(root=str(ROOT), font_paths=[str(ROOT / "build/fonts")],
                        ignore_system_fonts=True,
                        sys_inputs={"data": "/" + data_path.relative_to(ROOT).as_posix()})
    try:
        typst.compile(str(ROOT / "templates/main.typ"), output=str(pdf),
                      timestamp=int(dt.datetime.combine(today, dt.time()).timestamp()), **compile_args)
    except typst.TypstError as e:
        raise SystemExit(f"typst: {e.diagnostic}")
    print(f"built {pdf.relative_to(ROOT)}  ({len(pages)} pages, {len(chosen)} projects)")
    for w in warnings:
        print("  note:", w)

    if run_qa:
        ok = qa.check(pdf, data, work, compile_args, warnings)
        if not ok:
            sys.exit(1)
    return pdf


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edition")
    ap.add_argument("--no-qa", action="store_true")
    a = ap.parse_args()
    build(a.edition, run_qa=not a.no_qa)


if __name__ == "__main__":
    main()
