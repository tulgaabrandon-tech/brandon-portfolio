# BrandOn portfolio

Permanent PDF portfolio production system for BrandOn Creative House, Ulaanbaatar.
One project library, many editions (full credentials, short, branding, photography,
client-specific), generated programmatically with Typst. Typefaces: Geologica, with Mrs Saint Delafield as a handwritten accent.
Design direction: "Volume" (black grounds, full-bleed images, poster-scale type, BrandOn red).

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m engine.build editions/full.yaml
```

- How to add projects, build editions and change the design: `docs/WORKFLOW.md`
- Rules for working on this repository (including for Claude): `CLAUDE.md`
- Brand notes from the brandbook: `brand/BRAND.md`
- Design exploration and decisions: `docs/PROPOSAL.md`, `explorations/`

Geologica and Mrs Saint Delafield are licensed under the SIL Open Font License 1.1 (`OFL.txt` beside each font).

## Run it on your own computer

1. Install Python 3.11 or newer from python.org (on Windows tick "Add to PATH").
2. Download the repository (GitHub: Code, Download ZIP, or `git clone`).
3. Put the font files in place (they are not in the repository): Gramatika Trial
   `.otf` files in `assets/fonts/gramatika/`, `AngersScript.ttf` in
   `assets/fonts/angers-script/`.
4. Double-click `preview.bat` (Windows) or `preview.command` (Mac). The first run
   installs everything; then the PDF builds and opens in your browser.
