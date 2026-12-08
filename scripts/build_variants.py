"""Package platform variants of the four standard fonts inside fntbld-oci."""
import argparse
import hashlib
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

from fontTools.ttLib import TTFont
from build_cpfont import build_crosspoint

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
URL = "https://raw.githubusercontent.com/nicoverbruggen/kobo-font-fix/v0.10/kobofix.py"
DIGEST = "d0b9db3040b0de355ddec633bbe8adfc454b89c615f0f7a3f8437c7c9bf32004"
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")


def kobo_helper():
    cache = ROOT / ".tools"
    cache.mkdir(exist_ok=True)
    helper = cache / "kobofix.py"
    if not helper.exists() or hashlib.sha256(helper.read_bytes()).hexdigest() != DIGEST:
        with urllib.request.urlopen(URL) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != DIGEST:
            raise ValueError("Unexpected kobo-font-fix checksum")
        helper.write_bytes(data)
    return helper


def build_variant(work, fonts, variant, options):
    directory = work / variant
    directory.mkdir()
    for font in fonts:
        shutil.copyfile(font, directory / font.name)
    subprocess.run([sys.executable, kobo_helper(), *options, *(f.name for f in fonts)],
                   cwd=directory, check=True)
    outputs = sorted(set(directory.glob("*.ttf")) - {directory / f.name for f in fonts})
    if len(outputs) != 4:
        raise ValueError(f"{variant}: expected four generated fonts, got {outputs}")
    destination = OUT / variant
    destination.mkdir(exist_ok=True)
    for path in outputs:
        if variant == "hinted":
            hinted = path.with_suffix(".hinted")
            subprocess.run(["ttfautohint", "--stem-width-mode=nss", path, hinted], check=True)
            hinted.replace(path)
        with TTFont(path, recalcTimestamp=False) as font:
            if variant == "relaxed":
                os2, hhea = font["OS/2"], font["hhea"]
                os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = hhea.ascent, hhea.descent, hhea.lineGap
            if variant == "hinted":
                font["maxp"].maxSizeOfInstructions = max(
                    (len(g.program.getBytecode()) for g in
                     (font["glyf"][n] for n in font.getGlyphOrder()) if hasattr(g, "program")), default=0)
            with TTFont(fonts[0]) as source:
                font["head"].modified = source["head"].modified
            font.save(destination / path.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for variant in ("kobofix", "crosspoint", "web"):
        parser.add_argument(f"--without-{variant}", action="store_true")
    args = parser.parse_args()
    fonts = [OUT / "ttf" / f"Amaron-{style}.ttf" for style in STYLES]
    with tempfile.TemporaryDirectory(dir=OUT) as temporary:
        work = Path(temporary)
        for variant, suffix, percent in [("relaxed", "R", "35"), ("hinted", "H", "0")]:
            build_variant(work, fonts, variant, ["--name", f"Amaron {suffix}", "--prefix", "",
                          "--line-percent", percent, "--kern", "skip", "--outline", "skip"])
        if not args.without_kobofix:
            build_variant(work, fonts, "kf", ["--preset", "kf"])
        if not args.without_crosspoint:
            build_crosspoint(OUT / "ttf", OUT / "cpfont", work)
    if not args.without_web:
        (OUT / "web").mkdir(exist_ok=True)
        for path in fonts:
            with TTFont(path, recalcTimestamp=False) as font:
                font.flavor = "woff2"
                font.save(OUT / "web" / path.with_suffix(".woff2").name)


if __name__ == "__main__":
    main()
