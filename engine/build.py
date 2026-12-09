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

from . import fonts, images, library, plan, qa
from .library import ROOT, load_yaml, text


def format_spec(edition: dict) -> dict:
    tokens = load_yaml(ROOT / "design/tokens.yaml")
    fmt = dict(tokens["format"][edition["format"]])
    if edition["quality"] != "print":
        fmt["bleed_mm"] = 0
    return fmt


def section_pages(edition, agency, clients, labels, lang, warnings, today):
    """Pages that are not projects, in edition order. 'selected-work' is a marker."""
    pages, n_section = [], 0
    for s in edition["sections"]:
        if s == "cover":
            pages.append({"layout": "cover", "variant": edition["cover"],
                          "slogan": text(agency.get("slogan_display") or agency.get("slogan"), lang),
                          "title": f"{edition.get('title', 'Portfolio')} {today.year}",
                          "city": text(agency.get("city"), lang),
                          "prepared_for": edition.get("prepared_for")})
        elif s == "intro":
            paras = text(agency.get("intro", {}).get("body"), lang)
            if not paras:
                warnings.append("intro skipped: library/agency.yaml has no intro body")
                continue
            if lang != "en" and not (agency["intro"]["body"] or {}).get(lang):
                warnings.append(f"intro: no {lang} text, English used")
            pages.append({"layout": "intro", "headline": agency.get("name"), "body": paras,
                          "label": labels["about"]})
        elif s == "capabilities":
            items = [text(c, lang) for c in agency.get("capabilities") or []]
            if not items:
                warnings.append("capabilities skipped: none in library/agency.yaml")
                continue
            pages.append({"layout": "capabilities", "label": labels["capabilities"], "items": items})
        elif s == "selected-work":
            n_section += 1
            pages.append({"layout": "section", "no": f"{n_section:02d}",
                          "title": labels["selected_work"], "ground": "red"})
            pages.append({"layout": "@projects"})
        elif s == "clients":
            names = [c["name"] for c in clients]
            if not names:
                warnings.append("clients skipped: library/clients.yaml is empty")
                continue
            pages.append({"layout": "clients", "label": labels["clients"],
                          "title": labels["clients"], "names": names})
        elif s == "contact":
            c = agency.get("contact") or {}
            lines = []
            for key, lab in (("website", "web"), ("email", "email"), ("phone", "phone"), ("address", "address")):
                if c.get(key):
                    lines.append((labels[lab], c[key]))
            if agency.get("city"):
                lines.append((labels["city"], text(agency["city"], lang)))
            pages.append({"layout": "contact", "title": labels["contact"], "lines": lines[:4]})
        elif s == "closing":
            pages.append({"layout": "closing", "slogan": text(agency.get("slogan"), lang)})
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
        if p.missing:
            warnings.append(f"{p.id}: missing {', '.join(p.missing)}")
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
    page_long = max(fmt["width_mm"], fmt["height_mm"]) + 2 * fmt["bleed_mm"]
    pages = []
    planned = section_pages(edition, agency, clients, labels, lang, warnings, today)
    if not chosen:   # no work to show: drop the Selected work opener too
        planned = [pg for i, pg in enumerate(planned)
                   if pg["layout"] != "@projects"
                   and not (pg["layout"] == "section" and i + 1 < len(planned)
                            and planned[i + 1]["layout"] == "@projects")]
    for page in planned:
        if page["layout"] != "@projects":
            pages.append(page)
            continue
        for i, p in enumerate(chosen, 1):
            derived = {}
            for entry in p.images():
                rec = images.derive(p.file(entry["file"]), edition["quality"], page_long,
                                    placeholder=p.status == "example")
                rec["caption"] = text(entry.get("caption"), lang)
                for k in ("fit", "ground"):
                    if entry.get(k):
                        rec[k] = entry[k]
                derived[entry["file"]] = rec
            pages += plan.plan_project(p, derived, f"{i:02d}", lang, labels,
                                       edition["projects"].get("max_pages_per_project") or 8)

    name = edition["name"]
    work = ROOT / "build" / name
    work.mkdir(parents=True, exist_ok=True)
    data = {"title": f"BrandOn Creative House: {edition.get('title', 'Portfolio')}",
            "lang": lang, "numbering": edition["numbering"],
            "format": fmt, "pages": pages}
    data_path = work / "data.json"
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)
    pdf = out_dir / f"{name}-{today.isoformat()}.pdf"
    compile_args = dict(root=str(ROOT), font_paths=[str(ROOT / "build/fonts")],
                        ignore_system_fonts=True,
                        sys_inputs={"data": "/" + data_path.relative_to(ROOT).as_posix()})
    typst.compile(str(ROOT / "templates/main.typ"), output=str(pdf),
                  timestamp=int(dt.datetime.combine(today, dt.time()).timestamp()), **compile_args)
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
