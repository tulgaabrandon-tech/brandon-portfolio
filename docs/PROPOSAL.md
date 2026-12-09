# BrandOn portfolio system: Phase 1 and 2 proposal

Status: **Direction C, "Volume", approved on 9 December 2026.** Detailed
customisation deferred. The sections below are the original proposal.

## 1. Discovery

| Item | Finding |
| --- | --- |
| Repository | New and empty, kept apart from BrandOn Studio. Lives at `brandon-portfolio/`. |
| Brandbook | Received: 17 pages, analysed in `brand/BRAND.md`. Red `#DA1F34`, black, white. Ring mark built on the golden ratio, logotype, lockup with grey `#414042`. Slogan "Creativity thrives only in freedom." Type signature: Black against ExtraLight. Logo artwork extracted as vectors into `brand/logo/`. |
| Typeface | Geologica v1.010, SIL Open Font License 1.1 (free to embed and redistribute). Variable master with four axes: weight 100 to 900, Sharpness 0 to 100, Cursive 0 to 1, Slant 0 to -12. Full Mongolian Cyrillic including Өө Үү, plus ₮, №, « ». Embedding allowed (fsType 0). |
| Project material | None yet. The samples use abstract placeholder images marked "PLACEHOLDER IMAGE" and placeholder project text. The only real copy is the brandbook's own: slogan and About text. No clients, projects or facts are invented. |
| Design references | The seven studio sites could not be reached from this cloud session: its network allowlist blocks them. The directions draw on what I already know of that work (Collins' confident type, Koto's systematic identity presentation, JKR's case-study rhythm, Studio Freight's and Locomotive's type-led layouts, Instrument's and Unseen's image scale), not on a fresh study. If you want a proper study, allow those hosts or send screenshots or PDFs. |
| Tooling | Python 3.13, Typst 0.15 (installed through pip, no system install), PyMuPDF, Pillow, fontTools, poppler (`pdffonts`, `pdftoppm`, `pdfimages`). |

### Brandbook gaps to close

1. The logotype in the brandbook is live text in **Gramatika Trial**, not
   outlined artwork, and trial fonts are usually licensed for testing only. I
   converted it to outlines from the PDF for interim use. Please get the
   designer's master logo files (AI, PDF or SVG) and confirm the Gramatika licence.
2. No CMYK or Pantone values for the red. Needed for print.
3. No clear space, minimum size or misuse rules. Interim values are in `design/tokens.yaml`.

## 2. Editorial directions

All of them use the same page (300 × 200 mm), the same 12-column grid and Geologica
only. They differ in their design language. Sample PDFs are in
`build/explorations/`, sources in `explorations/`.

### A. Horizon

One fixed horizon line on every page, at the golden section (124 mm from the top).
Images stand on the horizon and text hangs below it. Light weights (200 to 300)
at large sizes, warm paper, a lot of space. The device is ownable and fits the
place: the long line of the steppe, a calm surface that lets the work speak.

- Strengths: scales from a single logo to a large campaign without padding, and
  gives a consistent rhythm across very different projects. Looks premium with
  modest photography.
- Risks: it can feel too quiet for loud campaign work unless full-bleed spreads
  break the rhythm on purpose.

### B. Index

The portfolio as a catalogue raisonné. A running data head on every page, works
numbered (No. 004), figures numbered (Fig. 4.2), metadata in hairline tables,
numerals cut on Geologica's Sharp axis.

- Strengths: very clear information hierarchy. Excellent for credentials, client
  lists and capabilities. Easy to generate automatically from structured data.
- Risks: archival and dry for photography and campaigns. Can feel like a
  catalogue rather than a creative agency.

### C. Volume

Campaign energy. Black grounds, full-bleed images, Geologica Black at poster scale
cropped by the page edge, very few words. Once the brandbook arrives, its accent
colour becomes the single colour field.

- Strengths: maximum impact on screen, memorable cover.
- Risks: depends on strong, high-resolution imagery for every project. Gets
  repetitive over 40 pages. Small logo projects look thin. Dates faster.

### D. Recommended (sample: `d-recommended.pdf`)

Seeing the brandbook changed one thing. Horizon's light weights are elegant, but
BrandOn's own typographic signature is **Black against ExtraLight**, and its
colour is a bold full-field red. D keeps Horizon's structure and takes the
brand's voice:

- The horizon sits at the golden section, the same proportion the brandbook uses
  to construct the mark. On the cover, the mark rises on the horizon.
- Titles and statements in Geologica Black, summaries and body in ExtraLight.
- Full red pages for the introduction and section openers, carrying the slogan.
- Numbered works, Sharp numerals and hairline data tables from Index.
- Full-bleed image pages as deliberate breaks, from Volume.

### Recommendation: D

Use **Horizon** as the base language. Borrow from **Index** the data discipline:
numbered works, hairline metadata tables, Sharp numerals for numbers and folios.
Keep **Volume**'s full-bleed images and poster-scale type for section openers
and for projects with strong imagery, as deliberate breaks in the rhythm.

The reason is range. BrandOn's work spans photography, campaigns, identities and
small logo jobs, and quality of source imagery will vary. Horizon gives every
project the same dignified frame and lets the strongest ones break out. Index
alone is too dry, and Volume alone cannot carry weaker material.

## 3. Document format

**300 × 200 mm landscape (3:2)**, 12 mm margins, 12 columns with 4 mm gutters,
3 mm bleed on print editions.

- 3:2 is the native ratio of most camera photography, so full-bleed heroes need
  almost no cropping.
- On 16:10 laptop screens it fills the window with only thin bars, much better
  than A4's 1.41:1.
- Prints on A3 or SRA3 sheets with bleed and crop marks, and trims to a
  portfolio box or binding.
- Page size, margins and grid are tokens, so 16:9 screen, A4 landscape or a
  square edition are a setting, not a redesign.

## 4. Technical architecture

**Python orchestrates, Typst typesets.** Typst is a modern typesetting engine
with precise absolute and flowing layout, OpenType shaping (Cyrillic, tabular
and lining numerals), vector output and subset font embedding. It installs
through pip with no system dependencies, and the same inputs always give the
same PDF. No browsers, no screenshots, no manual exports.

```
brandon-portfolio/
  brand/                 brandbook PDF, extracted notes, official logo files
  design/
    tokens.yaml          colours, type scale, grid, page formats: the one place to restyle
  library/
    agency.yaml          introduction, capabilities, team, contact (bilingual fields)
    clients.yaml         client list
    projects/<year>-<client>-<slug>/
      project.yaml       name, client, year, category, services, descriptions,
                         credits, cover, gallery, video refs, priority, status
      source/            originals exactly as received (never modified)
      assets/            selected images, original resolution
      notes.md           ingestion notes, open questions, approval log
  editions/              output configurations: full.yaml, short.yaml, branding.yaml,
                         photography.yaml, client-<name>.yaml
  templates/             Typst layouts: cover, intro, capabilities, project opener,
                         hero, grid, asymmetric, comparison, before-after, logo,
                         campaign, text, metadata, clients, contact, closing
  engine/
    fonts.py             cuts static Geologica instances from the variable master
    images.py            derived images per edition (size, ppi, quality), cached by hash
    plan.py              chooses layouts per project from image count and aspect ratios,
                         unless project.yaml sets the sequence
    build.py             edition config + library -> Typst data -> PDF
    ingest.py            PDF, image, folder, video and text intake into draft projects
    qa.py                automated checks, page renders, contact sheet, report
  inbox/                 drop zone for new raw material
  build/                 generated files (not committed)
  output/                finished PDFs, named <edition>-<date>.pdf
  docs/                  workflow documentation
```

Content never lives in templates. Templates read one JSON file per build. An
edition picks projects (by status, category, client, tags or explicit list),
order, page format, cover variant, image quality (screen 150 ppi or print
300 ppi), compression and numbering.

### Project record (draft)

```yaml
name: { en: "", mn: "" }
client: ""
year: null
category: branding        # branding | campaign | photography | video | logo | ...
services: []
summary: { en: "", mn: "" }
description: { en: "", mn: "" }
credits: []
cover: assets/cover.jpg
gallery: [ { file: assets/01.jpg, caption: "" } ]
video: []
source_pdf: source/presentation.pdf
priority: 50              # higher comes first
status: draft             # draft -> review -> approved -> archived
layout: auto              # or an explicit list of spreads
missing: []               # fields ingestion could not confirm
```

Only `approved` projects reach a client-facing edition. Ingestion writes
`draft` and lists what is missing. It never fills gaps with guesses.

### Quality control on every build

1. Fonts: every font embedded and subsetted, and only Geologica present.
2. Text: overflow measured in Typst against each frame, and any overflow fails
   the build.
3. Images: effective ppi at placed size (warn below 200 for print, below 120
   for screen), crop percentage, aspect ratio drift, missing files.
4. Pages: count, size, empty pages, folio sequence.
5. Content: required fields per layout, unapproved projects in a client edition.
6. Mongolian: Өө Үү and ₮ present in the text layer and covered by embedded glyphs.
7. Visual: every page rendered to PNG and a contact sheet produced. I inspect
   the pages myself after every build and fix what looks wrong.

## 5. Implementation plan

| Phase | Work | Needs from you |
| --- | --- | --- |
| 3 Design system | Tokens from the brandbook, type scale, grid, spacing, colour, logo rules | Brandbook |
| 4 PDF engine | Templates and build pipeline, edition configs | Direction approval |
| 5 Library | Project storage, schema validation, image derivatives | |
| 6 Ingestion | PDF, image, folder, video, text intake into draft projects | First project materials |
| 7 Production | First full portfolio from real material | Approved project texts |
| 8 QA | Page-by-page review and refinement | Your review |
| 9 Docs | How to add projects, edit content, change templates, build editions | |

## 6. Open questions

1. Brandbook: please send it. It decides colour, logo use and image treatment.
2. Language: English only, Mongolian only, or both? The data model is bilingual
   either way.
3. GitHub: this session could not create a new repository (the Claude GitHub App
   has no permission to create repos). Create an empty private repo, for example
   `brandon-portfolio`, and I will push the local history to it.
4. Large files: originals will grow over the years. I recommend Git LFS for
   `library/**/source` and `library/**/assets`.
5. Print: if you have a printer, their spec (PDF/X, CMYK profile, bleed) shapes
   the print export.
