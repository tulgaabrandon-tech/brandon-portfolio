"""Compile the art-direction samples and render each page to PNG for review."""
import subprocess, sys
from pathlib import Path
import typst

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "engine"))
import fonts

OUT = ROOT / "build/explorations"


def main(names):
    fonts.build()
    OUT.mkdir(parents=True, exist_ok=True)
    for src in sorted(HERE.glob("[abc]-*.typ")):
        if names and not any(n in src.stem for n in names):
            continue
        pdf = OUT / f"{src.stem}.pdf"
        typst.compile(str(src), output=str(pdf), root=str(HERE),
                      font_paths=[str(ROOT / "build/fonts")], ignore_system_fonts=True)
        for old in OUT.glob(f"{src.stem}-*.png"):
            old.unlink()
        subprocess.run(["pdftoppm", "-r", "60", "-png", str(pdf), str(OUT / src.stem)], check=True)
        print(pdf)


if __name__ == "__main__":
    main(sys.argv[1:])
