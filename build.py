"""Generate the Amaron and Amaron Text reading faces from the bundled Bitter sources."""
from pathlib import Path

from scripts.reading_glyphs import dotless_forms, reading_accents, reading_substitutions, reading_symbols

from fontTools import agl
from fontTools.misc.roundTools import otRound
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.ttLib.tables.ttProgram import Program
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent
VERSION = (ROOT / "VERSION").read_text().strip()
OUT = ROOT / "out"



def lower_y(y, x_height, ascender):
    # Keep the baseline, descenders and ascender tops. Move the body down.
    if y <= 0 or y >= ascender:
        return y
    if y <= x_height:
        return y * (x_height - 16) / x_height
    return y - 16 * (ascender - y) / (ascender - x_height)


def update_anchors(font, transforms, x_height, ascender):
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            sub = getattr(sub, "ExtSubTable", sub)
            if hasattr(sub, "BaseArray"):
                for name, rec in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
                    move_anchors(rec.BaseAnchor, transforms.get(name), x_height, ascender)
            if hasattr(sub, "LigatureArray"):
                for name, lig in zip(sub.LigatureCoverage.glyphs, sub.LigatureArray.LigatureAttach):
                    for component in lig.ComponentRecord:
                        move_anchors(component.LigatureAnchor, transforms.get(name), x_height, ascender)


def move_anchors(anchors, transform, x_height, ascender):
    if transform is None:
        return
    scale, offset, lower = transform
    for anchor in anchors:
        if anchor:
            anchor.XCoordinate = otRound(anchor.XCoordinate * scale + offset)
            if lower:
                anchor.YCoordinate = otRound(lower_y(anchor.YCoordinate, x_height, ascender))


def build(family, output, style, weight, italic):
    filename = "Bitter-Italic-wght.ttf" if italic else "Bitter-wght.ttf"
    source = TTFont(ROOT / "src" / filename, recalcTimestamp=False)
    font = instantiateVariableFont(source, {"wght": weight}, inplace=True)
    glyf = font["glyf"]
    x_height, ascender = glyf["x"].yMax, glyf["h"].yMax
    metrics = font["hmtx"].metrics
    chars = {name: chr(cp) for cp, name in font.getBestCmap().items()}
    rebuilt = {}
    transforms = {}
    for name in font.getGlyphOrder():
        old = glyf[name]
        if not old.numberOfContours:
            continue
        # Resolve composites against the original outlines before replacing bases.
        points, ends, flags = old.getCoordinates(glyf)
        points = points.copy()
        text = chars.get(name) or agl.toUnicode(name.split(".")[0])
        smallcap = ".sc" in name.split(".BRACKET")[0].split(".locl")[0]
        lower = text.islower() and not smallcap
        capital = text.isupper() or smallcap
        if lower or capital:
            width, _ = metrics[name]
            scale = 1.032 if lower else 1
            new_width = otRound(width * (1.056 if lower else 1.016))
            center = (old.xMin + old.xMax) / 2
            offset = (new_width - width) / 2 + center * (1 - scale)
            transforms[name] = scale, offset, lower
            for i, (x, y) in enumerate(points):
                points[i] = otRound(x * scale + offset), otRound(lower_y(y, x_height, ascender) if lower else y)
            metrics[name] = new_width, min(x for x, _ in points)
        if old.isComposite() or lower or capital:
            new = Glyph()
            new.coordinates, new.endPtsOfContours = points, ends
            # Flattened components can each carry their own OVERLAP_SIMPLE bit.
            # TrueType permits it only on the first point of the resulting glyph.
            new.flags = bytearray(flag & ~0x40 for flag in flags)
            if any(flag & 0x40 for flag in flags) or old.isComposite():
                new.flags[0] |= 0x40
            new.numberOfContours = len(ends)
            new.program = Program()
            new.program.fromBytecode([])
            rebuilt[name] = new
    for name, glyph in rebuilt.items():
        glyf[name] = glyph
    for cp in (0x20, 0xA0):
        metrics[font.getBestCmap()[cp]] = 278, 0
    update_anchors(font, transforms, x_height, ascender)
    reading_symbols(font)
    with TTFont(ROOT / "src/Bitter-wght.ttf") as upright:
        reading_substitutions(font, upright if italic else None)
    dotless_forms(font)
    reading_accents(font)
    font["OS/2"].sxHeight = x_height - 16
    font["OS/2"].recalcAvgCharWidth(font)
    font["head"].fontRevision = float(VERSION)
    del font["STAT"]
    # Expose the body-text outlines in the Regular and Italic style slots.
    font["OS/2"].usWeightClass = 700 if weight == 700 else 400
    if weight == 700:
        font["OS/2"].fsSelection = (font["OS/2"].fsSelection | 0x20) & ~0x40
        font["head"].macStyle |= 1
    postscript = family.replace(" ", "") + "-" + style.replace(" ", "")
    names = {0: (ROOT / "COPYRIGHT").read_text(encoding="utf-8").strip(),
             1: family, 2: style, 3: f"{postscript}-{VERSION}",
             4: family + " " + style, 5: f"Version {VERSION}", 6: postscript}
    table = font["name"]
    table.names = [n for n in table.names if n.nameID not in (*names, 16, 17, 25)]
    for key, value in names.items():
        table.setName(value, key, 3, 1, 0x409)
    font.save(output / (postscript + ".ttf"))


if __name__ == "__main__":
    for family, folder, regular in [("Amaron", "ttf", 500), ("Amaron Text", "text", 400)]:
        output = OUT / folder
        output.mkdir(parents=True, exist_ok=True)
        for style, weight, italic in [("Regular", regular, False), ("Italic", regular, True),
                                     ("Bold", 700, False), ("Bold Italic", 700, True)]:
            build(family, output, style, weight, italic)
