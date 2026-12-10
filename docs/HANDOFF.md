# Handoff: where the Dentsu Japan portfolio stands (10 December 2026)

Read `CLAUDE.md` first (rules), then this file, then `docs/WORKFLOW.md`.

## Build
`python -m engine.build editions/dentsu-japan.yaml` (or double-click `preview.bat` /
`preview.command`). Output in `output/`. Draft edition: missing facts show as red
"Needed" notes and are listed on the last "Open items" pages.

## Decisions already made by the agency (do not undo)
- English only for this edition. Slogan "Your partner in Creativity": only the word
  "Creativity" is in the script face (Angers), on the cover and contact page.
- Type: Gramatika Trial + Angers Script, unlicensed, internal preview only. The font
  files are not in git: put them in `assets/fonts/gramatika/` and `assets/fonts/angers-script/`.
- BrandOn logo: red + black on white, red + white on black, all white on red.
- "BrandOn Creative House" on one line or three, never two.
- Four parts, each with a title page: Campaigns, Brand identity, Social media
  content, Films (`projects.groups` in the edition).
- Campaign pages: Challenge, Insight, Solution, Result on the left, a row of result
  numbers under the images. Other pages show only what the project has.
- Brand identity projects get one page each.
- Images: crop-free collage, aligned to the top-right; one gutter, one radius, the
  first image in `images:` is the hero. Do not crop images.
- Хүрэн зүрх is "Velvet Heart" in English.
- No em dashes. Never invent facts: missing stays Needed.

## Waiting on the agency
- Result numbers for every campaign (Velvet Heart has its five).
- Pizza Hut: result; confirm the drafted challenge and insight.
- Velvet Heart: insight; confirm "хүрэн манжин" = beetroot.
- Film links and screenshots: Pizza Hut TVC, Save the Pig, APU "From herders to
  the factory"; Shargaljuut screenshot; showreel link.
- How we work (team, roles, process, turnaround), contact email and named person.
- Confirm context lines (Milkman, Durvun Ulzii, Ready, CACI, EFS) and the APU caption.
- School No. III: are the facade, gym and website images visualisations?
- Better originals: higher resolution images, vector client logos, Burger King logo.
- Font licences before anything is sent out.
