# BrandOn portfolio

Permanent PDF portfolio production system for BrandOn Creative House, Ulaanbaatar.
One project library, many editions (full credentials, short, branding, photography,
client-specific), generated programmatically with Typst. Typefaces: Geologica, with Architects Daughter as a handwritten accent.
Design direction: "Volume" (black grounds, full-bleed images, poster-scale type, BrandOn red).

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m engine.build editions/full.yaml
```

- How to add projects, build editions and change the design: `docs/WORKFLOW.md`
- Rules for working on this repository (including for Claude): `CLAUDE.md`
- Brand notes from the brandbook: `brand/BRAND.md`
- Design exploration and decisions: `docs/PROPOSAL.md`, `explorations/`

Geologica and Architects Daughter are licensed under the SIL Open Font License 1.1 (`OFL.txt` beside each font).
