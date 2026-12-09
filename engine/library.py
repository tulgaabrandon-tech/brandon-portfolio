"""Load and validate the project library and edition configs.

The library is the single source of truth. This module never invents data:
it reports what is missing and leaves it missing.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "library"
PROJECTS = LIB / "projects"

STATUSES = {"draft", "review", "approved", "archived", "example"}
CATEGORIES = {"branding", "identity", "logo", "campaign", "advertising", "photography",
              "video", "content", "web", "packaging", "other"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}


def load_yaml(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def text(value, lang: str):
    """Pick a language from a {en, mn} field. Plain strings pass through.
    Falls back to the other language only if the asked one is empty."""
    if value is None:
        return None
    if isinstance(value, dict):
        v = value.get(lang)
        if v in (None, "", []):
            v = next((x for x in value.values() if x not in (None, "", [])), None)
        return v
    return value


@dataclass
class Project:
    id: str
    path: Path
    data: dict
    problems: list[str] = field(default_factory=list)   # errors: block the build
    missing: list[str] = field(default_factory=list)    # gaps: reported, allowed

    @property
    def status(self):
        return self.data.get("status", "draft")

    @property
    def priority(self):
        return self.data.get("priority") or 0

    def file(self, rel: str) -> Path:
        return self.path / rel

    def images(self) -> list[dict]:
        """Cover first, then gallery, without duplicates."""
        out, seen = [], set()
        cover = self.data.get("cover")
        if cover:
            out.append({"file": cover, "role": "cover"})
            seen.add(cover)
        for g in self.data.get("gallery") or []:
            g = {"file": g} if isinstance(g, str) else dict(g)
            if g.get("file") and g["file"] not in seen:
                seen.add(g["file"])
                out.append(g)
        return out


def validate(p: Project) -> None:
    d = p.data
    if not text(d.get("name"), "en") and not text(d.get("name"), "mn"):
        p.problems.append("name is required")
    if p.status not in STATUSES:
        p.problems.append(f"status '{p.status}' is not one of {sorted(STATUSES)}")
    cat = d.get("category")
    if cat and cat not in CATEGORIES:
        p.problems.append(f"category '{cat}' is not one of {sorted(CATEGORIES)}")
    for img in p.images():
        f = p.file(img["file"])
        if not f.exists():
            p.problems.append(f"image not found: {img['file']}")
        elif f.suffix.lower() not in IMAGE_EXT:
            p.problems.append(f"not an image type: {img['file']}")
    if not p.images():
        p.missing.append("images")
    for key in ("client", "year", "category", "services", "summary", "credits"):
        if d.get(key) in (None, "", [], {}):
            p.missing.append(key)


def load_projects() -> list[Project]:
    out = []
    for folder in sorted(PROJECTS.iterdir()):
        y = folder / "project.yaml"
        if folder.is_dir() and y.exists():
            p = Project(folder.name, folder, load_yaml(y))
            validate(p)
            out.append(p)
    return out


def load_agency() -> dict:
    return load_yaml(LIB / "agency.yaml")


def load_clients() -> list[dict]:
    return [c for c in load_yaml(LIB / "clients.yaml").get("clients") or [] if c.get("show", True)]


def load_edition(path: str | Path) -> dict:
    path = Path(path)
    e = load_yaml(path)
    e.setdefault("name", path.stem)
    e.setdefault("language", "en")
    e.setdefault("format", "landscape-3x2")
    e.setdefault("quality", "screen")
    e.setdefault("cover", "red")
    e.setdefault("numbering", True)
    e.setdefault("include_examples", False)
    e.setdefault("sections", ["cover", "intro", "selected-work", "contact"])
    e.setdefault("projects", {})
    return e


def select_projects(edition: dict, projects: list[Project]) -> list[Project]:
    sel = edition["projects"]
    allowed = set(sel.get("status") or ["approved"])
    if not edition.get("include_examples"):
        allowed.discard("example")
        projects = [p for p in projects if not p.id.startswith("_")]
    ids = sel.get("ids") or [i for grp in sel.get("groups") or [] for i in grp["ids"]]
    if ids:
        by_id = {p.id: p for p in projects}
        missing = [i for i in ids if i not in by_id]
        if missing:
            raise SystemExit(f"edition lists unknown projects: {missing}")
        chosen = [by_id[i] for i in ids]
        return [p for p in chosen if p.status in allowed]
    cats = set(sel.get("categories") or [])
    exclude = set(sel.get("exclude") or [])
    chosen = [p for p in projects
              if p.status in allowed and p.id not in exclude
              and (not cats or p.data.get("category") in cats)]
    chosen.sort(key=lambda p: (-p.priority, -(p.data.get("year") or 0), p.id))
    if sel.get("max_projects"):
        chosen = chosen[: sel["max_projects"]]
    return chosen
