# BrandOn portfolio

Permanent PDF portfolio production system for BrandOn Creative House, Ulaanbaatar.
One project library, many editions (full credentials, short, branding, photography,
client-specific), all generated programmatically with Typst. Typeface: Geologica only.

Status: Phase 2, art direction. See `docs/PROPOSAL.md`.

## Setup

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Art-direction samples

```
.venv/bin/python explorations/make_placeholders.py
.venv/bin/python explorations/build.py
```

PDFs and page renders land in `build/explorations/`.

## Fonts

`assets/fonts/geologica/Geologica-VF.ttf` is the variable master (SIL OFL 1.1, see
`OFL.txt`). `engine/fonts.py` cuts the static instances Typst uses into `build/fonts/`.

## Copy rules

Never use em dashes. Mongolian copy must read as written natively. Never invent
clients, dates, results, credits, awards or services.
