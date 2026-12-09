"""Build static Geologica instances from the variable master.

Typst selects fonts by family, weight and style, so each variable-axis voice
(the Sharp axis) is cut into its own static family. It is still one typeface:
Geologica. Output goes to build/fonts (generated, not committed).
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
VF = ROOT / "assets/fonts/geologica/Geologica-VF.ttf"
OUT = ROOT / "build/fonts"

WEIGHTS = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular",
           500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}
# family name -> fixed axis values
VOICES = {"Geologica": {"SHRP": 0, "CRSV": 0, "slnt": 0},
          "Geologica Sharp": {"SHRP": 100, "CRSV": 0, "slnt": 0}}


def rename(font, family, style):
    name = font["name"]
    full = f"{family} {style}"
    ps = f"{family.replace(' ', '')}-{style}"
    for rec in list(name.names):
        if rec.nameID in (16, 17, 21, 22, 25):
            name.removeNames(nameID=rec.nameID)
    for nid, val in ((1, family), (2, "Regular"), (4, full), (6, ps), (3, ps),
                     (16, family), (17, style)):
        name.setName(val, nid, 3, 1, 0x409)
        name.setName(val, nid, 1, 0, 0)


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for family, axes in VOICES.items():
        for w, style in WEIGHTS.items():
            target = OUT / f"{family.replace(' ', '')}-{w}.ttf"
            if target.exists() and target.stat().st_mtime > VF.stat().st_mtime:
                continue
            f = instantiateVariableFont(TTFont(VF), {"wght": w, **axes}, updateFontNames=False)
            rename(f, family, style)
            f["OS/2"].usWeightClass = w
            f.save(target)
    return OUT


if __name__ == "__main__":
    print(build())
