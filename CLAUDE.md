# BrandOn portfolio

Permanent PDF portfolio production system for BrandOn Creative House
(Ulaanbaatar). One project library, many editions, generated with Typst.
This is a publishing system maintained over years, not a one-off document.

## Non-negotiable rules

- **Never fabricate.** No invented clients, dates, results, statistics, credits,
  awards, services or descriptions. Missing stays missing (null) and is listed in
  the project's `notes.md`. Ask the user.
- **Approval:** only `status: approved` projects reach client-facing editions.
  You may move a project to `review`; only the user approves.
- **Typefaces:** set per edition through type sets in `design/tokens.yaml`
  (`type: <set>` in the edition). `geologica`: Geologica + Mrs Saint Delafield
  (both OFL, safe to send). `brand`: Gramatika Trial + Angers Script, used by the
  English Dentsu edition at BrandOn's request; these are trial / personal-use files,
  kept out of git, and marked `licensed: false` so a final edition refuses to build
  until licensed files replace them. Script faces are Latin only: never set
  Mongolian in them (QA fails the build). QA allows only the active set's fonts.
- **The script face is used once: the accent word of the slogan** (`slogan_accent`,
  "Creativity"), on the cover and the contact page. Every other title, caption and
  call to action is set in the sans. Do not add new script uses.
- **BrandOn logo colours: three combinations only.** Red mark + black logotype on
  white, red mark + white logotype on black (`lockup-redwhite`), all white on red.
- **The agency name is set on one line or three** ("BrandOn / Creative / House"), never two.
- **Missing facts show, they don't vanish.** A `null` field renders as a red
  "Needed" note in `draft: true` editions and is listed on the closing "Open items"
  pages. A final edition (`draft: false`) refuses to build while any remain.
- **Privacy:** blur personal details on client work (phone numbers, bank accounts)
  with `redact:` boxes on the gallery entry. Originals stay untouched.
- **Brand:** `brand/BRAND.md` is the authority (red `#DA1F34`, black, white; logo
  files in `brand/logo/`). Do not invent brand elements.
- **Copy:** never use em dashes; use colons, commas or periods. Mongolian must read
  as written natively, not translated. Mongolian Cyrillic needs Өө Үү: QA checks it.
- **No content in templates.** Text and images live in `library/`; templates only arrange.
- **Preserve originals.** Never edit files in `library/projects/*/source/`.
- **Inspect, don't assume.** After every build, read `build/<edition>/qa.md` and look
  at `build/<edition>/contact.png` (and single pages at higher resolution when
  something looks off). Fix and rebuild until it looks right.

## Design direction

Direction C, "Volume", approved December 2026: black grounds, full-bleed images,
Geologica Black at poster scale, red fields for cover, section openers and contact,
the mark at giant scale cropped by the page edge. Keep this language for revisions
unless the user asks for a redesign. Earlier explorations are in `explorations/`
(history only, not used by the build).

## Case system (Dentsu edition onward)

Projects with a `layout:` list using `case`, `wall` or `brands` pages share one title
font and one title position. **Every project gets the page its material supports:
no field is required.** The case text column (columns 1 to 4) shows only what the
project has: context line, services, then whichever of Challenge / Insight /
Solution / Result exist. A single block becomes a larger statement. `highlight`
adds a big figure, `stats` adds a row of figures under the images, a film with a
url adds the QR block. Pick per project: `case` (text + mosaic), `wall` (posters
and content with one caption line), `brands` (several small identities). A
project with only a film gets `layout: []` and appears on the video page alone.
An edition can list `projects.groups: [{title, ids, films?}]`: each type of work (Campaigns,
Brand identity, Social media content, Films; `films: true` puts the video pages there)
opens with a numbered title page listing its contents.
The `videos` section (after `selected-work`) lists every film of the chosen
projects: `films: [{title, url, still}]`, empty screenshot or link slots show as
Needed in draft. `needed` lists real open asks only (links, files, confirmations).
`editions/dentsu-japan.yaml` is the reference edition.

## Commands

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # once
.venv/bin/python -m engine.build editions/dentsu-japan.yaml          # current application portfolio
.venv/bin/python -m engine.build editions/full.yaml                  # build + QA
.venv/bin/python -m engine.build editions/demo.yaml                  # all layouts, example project
.venv/bin/python -m engine.ingest <files or folders> --id <id> [--name "Title"]
.venv/bin/python -m engine.extract_logo                              # re-extract logo from brandbook
```

## Map

| Path | What |
| --- | --- |
| `library/agency.yaml` | intro, slogan, capabilities, awards, showreel, how we work, contact |
| `library/clients.yaml` | client list in display order; logos in `library/clients/logos/` (made one-colour by `engine/logos.py`) |
| `library/labels.yaml` | printed interface words, en and mn |
| `library/projects/<id>/` | `project.yaml`, `source/`, `assets/`, `notes.md` |
| `editions/*.yaml` | output configurations |
| `design/tokens.yaml` | colours, type, page formats, grid |
| `templates/` | `lib.typ` (system), `layouts.typ` (pages), `main.typ` (entry) |
| `engine/` | `build`, `plan`, `compose`, `images`, `logos`, `qa`, `ingest`, `library`, `fonts`, `extract_logo` |
| `reference/` | the previous portfolio and the CEO brief it is being rebuilt from |
| `build/` | generated (ignored): fonts, images, data.json, page renders, QA |
| `output/` | finished PDFs (ignored by git) |

## Adding a project (the usual job)

1. Ingest: `engine.ingest <material> --id <year>-<client>-<project>` (leave the year out when it is not known).
2. Read everything: `notes.md` (extracted text, inventory), the PDF page renders in
   `build/ingest/<id>/pages/`, the asset sheet `build/ingest/<id>/assets.png`, and
   look at the images themselves.
3. Curate: pick the cover (strong landscape) and gallery order in `project.yaml`;
   remove weak or duplicate images from the gallery (keep the files). Mark logos and
   artwork that must not be cropped with `fit: contain` (and `ground: white|black|red`).
4. Fill fields only from the material or from the user. Write `summary` (1 to 2
   sentences) and, if the work needs it, `description`. List open questions in
   `notes.md`.
5. Set `status: review`, build `editions/demo.yaml` or a test edition that includes
   `review`, inspect, and ask the user to approve the text and selection.
6. When approved: `status: approved`. Do not rebuild or restructure other projects.

## Changing design

- Global look: `design/tokens.yaml` first; layouts in `templates/layouts.typ`.
- New layout: add a function in `layouts.typ`, register it in `LAYOUTS`, teach
  `engine/plan.py` when to use it, and use `img()` / `frame()` so QA can see it.
- Brandbook update: replace `brand/source/`, re-run `engine.extract_logo` (or drop in
  master logo files), update `brand/BRAND.md` and the tokens.
