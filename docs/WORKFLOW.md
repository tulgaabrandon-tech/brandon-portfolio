# Workflow

How to add projects, change content, change the design and make new portfolio
versions. Run all commands from the repository root.

## Setup (once per machine)

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Needs Python 3.11 or newer and poppler (`pdffonts`, `pdftoppm`) for QA. ffmpeg is
optional (video poster frames).

## Build a portfolio

```
.venv/bin/python -m engine.build editions/full.yaml
```

Output: `output/full-<date>.pdf`. The build also writes:

- `build/full/qa.md`: the QA report (errors fail the build, warnings need a decision)
- `build/full/contact.png`: every page on one sheet; always look at it
- `build/full/pages/`: each page as PNG
- `build/full/data.json`: the exact page plan that was typeset

`--no-qa` skips the checks (don't distribute those builds).

## Editions

An edition is a YAML file in `editions/`. Copy one to make a new version.

| Key | Meaning |
| --- | --- |
| `title` | shown on the cover with the year |
| `prepared_for` | client name on the cover (client editions) |
| `language` | `en` or `mn`; missing translations fall back and are reported |
| `format` | page format from `design/tokens.yaml` (`landscape-3x2`, `screen-16x9`, `a4-landscape`) |
| `quality` | `screen`: 150 ppi images, no bleed. `print`: 300 ppi, 3 mm bleed |
| `cover` | `red` or `black` |
| `numbering` | page numbers on or off |
| `sections` | order of: `cover`, `intro`, `capabilities`, `selected-work`, `clients`, `contact`, `closing` |
| `projects.status` | which statuses to include, normally `[approved]` |
| `projects.categories` | filter, empty for all |
| `projects.ids` | explicit list and order; overrides filters |
| `projects.exclude` | ids to leave out |
| `projects.max_projects` | limit, best first (priority, then year) |
| `projects.max_pages_per_project` | page budget per project |

Ready-made: `full`, `short`, `branding`, `client-template`, `demo` (example
project, every layout).

## Add a project

1. **Ingest** the material (any mix of PDFs, images, folders, videos, text):

   ```
   .venv/bin/python -m engine.ingest ~/Downloads/new-work --id 2026-client-project --name "Project name"
   ```

   Creates `library/projects/2026-client-project/` with `source/` (untouched
   originals), `assets/` (images at full resolution, PDF images extracted, video
   poster frames), a draft `project.yaml` and `notes.md` (inventory, low-resolution
   warnings, extracted text, open questions). Review sheets go to `build/ingest/<id>/`.

2. **Curate** in `project.yaml`: cover, gallery order, captions. Images that must
   not be cropped (logos, artwork): add `fit: contain` and optionally
   `ground: white`.

3. **Write** the fields from confirmed facts only. Leave unknowns as `null`.

4. **Review**: set `status: review` and build a test edition that includes
   `review`. When the text and selection are approved, set `status: approved`.

Existing projects are never rebuilt or touched when a new one is added.

## Project record

See `library/projects/_example/project.yaml` for every field. Key points:

- Text fields take `{en: ..., mn: ...}`.
- `priority`: higher numbers come first in editions.
- `layout: auto` lets the planner choose pages from the image shapes. For full
  control, give a list:

  ```yaml
  layout:
    - { layout: opener, image: assets/hero.jpg, style: overlay }
    - { layout: info, image: assets/portrait.jpg, summary: "...", meta: [[Client, X]] }
    - { layout: pair, images: [assets/a.jpg, assets/b.jpg] }
    - { layout: full, image: assets/wide.jpg, caption: "..." }
    - { layout: framed, image: assets/logo.png, ground: white }
  ```

## Layouts

| Layout | Use |
| --- | --- |
| `cover` | red or black, giant cropped mark, slogan |
| `intro` | agency name in Black, about text in ExtraLight |
| `capabilities` | numbered list on black |
| `section` | red opener with big number |
| `opener` | project title over a full-bleed image (`overlay`), or below it (`panel`) for light images |
| `info` | image left, number, summary and metadata on black |
| `full` | one full-bleed image |
| `pair` | two portraits side by side, full height |
| `trio` | one large and two small images |
| `row` | two to four images at their natural ratio, never cropped |
| `framed` | one image whole on a flat ground (logos, artwork, panoramas) |
| `text` | extended description on white |
| `clients` | client names in columns |
| `contact` | red, contact lines |
| `closing` | black, mark and slogan |

The automatic planner: landscape images become `full`, portraits pair up, squares
form `trio` or `row`, panoramas and `fit: contain` images are `framed`, leftovers
go into a `row`, which never crops. Opener style switches to `panel` when the image
is light where the title sits.

## Quality control

Every build checks:

- fonts: only Geologica and Mrs Saint Delafield, all embedded
- page count and exact page size (including bleed)
- text overflow in every text frame
- effective resolution of every placed image (from the original's pixels) and how
  much of it is cropped
- empty pages, page numbers on every numbered page
- text too close to the trim edge
- "Needed" notes: warnings in a draft edition, errors in a final one
- every character covered by the font it is set in (Mrs Saint Delafield is Latin only); which Mongolian letters (Өө Үү) appear

Then look at `contact.png` and any page that seems off. A clean report does not
mean the pages look right.

## Change the design

- Colours, page formats, grid: `design/tokens.yaml`.
- Printed words (section names, labels) in both languages: `library/labels.yaml`.
- Page compositions: `templates/layouts.typ`. Shared rules (type styles, grid,
  QA hooks): `templates/lib.typ`.
- Brandbook change: replace the file in `brand/source/`, run
  `.venv/bin/python -m engine.extract_logo` or put the designer's master logo SVGs
  into `brand/logo/` with the same names, update `brand/BRAND.md` and the tokens.

## Version history

Commit after each meaningful change (new project, design change, new edition).
Finished PDFs in `output/` are not committed; keep distributed versions elsewhere or
attach them to a tagged release.

## Image layout

Case and wall pages lay images out as a crop-free collage (`engine/compose.py`,
`collage()`), keeping the bento rules that still apply:

1. **No image is cut.** Images are joined in rows and columns; each image keeps
   its whole frame and the sizes follow from the image shapes.
2. The block hangs from the top-right corner of the image area (title line, right
   margin) and is chosen to fill as much of the area as possible. Spare width
   opens between the text and the images, never at the page edge.
3. One gutter (4 mm) between every image, one corner radius (2.5 mm) on every tile.
4. One hero: the first image in `images:` is clearly the largest (put the
   strongest image first). Nothing is too small to read.
5. To change a layout, reorder or drop images in `images:`; the build tries every
   arrangement and keeps the best one.

`bento()` (cropping to a fixed module grid) is kept for pages that must fill the
area exactly.

Campaign case pages also keep a row of result numbers (`stats:`) under the bento;
until the numbers arrive the draft shows empty slots.
