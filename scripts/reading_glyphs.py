"""Reading symbols and OpenType repairs shared by both Amaron families."""
import unicodedata as ud

from fontTools import subset  # Registers OpenType lookup index remapping methods.
from fontTools.pens.recordingPen import RecordingPen
from fontTools.misc.roundTools import otRound
from fontTools.otlLib import builder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables import otTables as ot


def add_glyph(font, name, glyph, advance, codepoint=None):
    font.setGlyphOrder([*font.getGlyphOrder(), name])
    glyf = font["glyf"]
    glyf[name] = glyph
    glyph.recalcBounds(glyf)
    font["hmtx"][name] = advance, getattr(glyph, "xMin", 0)
    if codepoint is not None:
        for table in font["cmap"].tables:
            if table.isUnicode() and table.format in (4, 12):
                table.cmap[codepoint] = name


def reading_symbols(font):
    # Bend the existing left arrow's shaft upward, retaining its head and slant.
    arrow = font["glyf"]["arrowleft"]
    points = list(arrow.coordinates)
    right = sorted(range(len(points)), key=lambda i: points[i][0], reverse=True)[:2]
    top, bottom = sorted((points[i] for i in right), key=lambda p: -p[1])
    thickness = top[1] - bottom[1]
    rise = arrow.yMax - top[1]
    lean = otRound(rise * (top[0] - bottom[0]) / thickness)
    turn = [(top[0] - thickness, top[1]), (top[0] - thickness + lean, arrow.yMax),
            (top[0] + lean, arrow.yMax), bottom]
    start = points.index(top)
    points = points[start:] + points[:start]
    assert points[1] == bottom
    pen = TTGlyphPen(None)
    outline = turn + points[2:]
    pen.moveTo(outline[0])
    for point in outline[1:]:
        pen.lineTo(point)
    pen.closePath()
    add_glyph(font, "uni21A9", pen.glyph(), font["hmtx"]["arrowleft"][0], 0x21A9)
    add_glyph(font, "uni202F", TTGlyphPen(None).glyph(), font["hmtx"]["space"][0] // 2, 0x202F)


def feature(table, tag):
    return next(r.Feature for r in table.FeatureList.FeatureRecord if r.FeatureTag == tag)


def single_substitutions(table, tag):
    for i in feature(table, tag).LookupListIndex:
        lookup = table.LookupList.Lookup[i]
        if lookup.LookupType == 1:
            yield from (sub.mapping for sub in lookup.SubTable)


def reading_substitutions(font, upright):
    gsub = font["GSUB"].table
    if upright:
        mapping, = single_substitutions(gsub, "smcp")
        reference, = single_substitutions(upright["GSUB"].table, "smcp")
        for source, target in reference.items():
            mapping.setdefault(source, target)

    # As in NV Bitter, run the complete ligature lookup before contextual alternates.
    lookups = gsub.LookupList.Lookup
    liga, = feature(gsub, "liga").LookupListIndex
    calt, = feature(gsub, "calt").LookupListIndex
    if liga < calt:
        return
    order = list(range(len(lookups)))
    order[calt], order[liga] = liga, calt
    for lookup in lookups:
        lookup.subset_lookups(order)
    for record in gsub.FeatureList.FeatureRecord:
        record.Feature.subset_lookups(order)
    lookups[calt], lookups[liga] = lookups[liga], lookups[calt]


def dotless_forms(font):
    gsub = font["GSUB"].table
    context = gsub.LookupList.Lookup[feature(gsub, "ccmp").LookupListIndex[0]]
    rule = next(sub for sub in context.SubTable if sub.InputCoverage[0].glyphs == ["i"])
    substitution = gsub.LookupList.Lookup[rule.SubstLookupRecord[0].LookupListIndex].SubTable[0]
    for name in ("iogonek", "uni1ECB"):
        old = font["glyf"][name]
        pen = TTGlyphPen(None)
        # Preserve the ogonek or dot below. Remove just the separate dot above.
        outline = RecordingPen()
        old.draw(outline, font["glyf"])
        contour = RecordingPen()
        for op, args in outline.value:
            contour.value.append((op, args))
            if op == "closePath":
                if min(y for _, pts in contour.value for _, y in pts) < font["OS/2"].sxHeight:
                    contour.replay(pen)
                contour = RecordingPen()
        target = name + ".dotless"
        add_glyph(font, target, pen.glyph(), font["hmtx"][name][0])
        font["GDEF"].table.GlyphClassDef.classDefs[target] = 1
        substitution.mapping[name] = target
        rule.InputCoverage[0] = builder.buildCoverage([*rule.InputCoverage[0].glyphs, name], font.getReverseGlyphMap())


def reading_accents(font):
    cmap = font.getBestCmap()
    glyf = font["glyf"]
    glyph_map = font.getReverseGlyphMap()
    latin = {n for c, n in cmap.items() if "LATIN" in ud.name(chr(c), "") and chr(c).isalpha()}
    bases = latin | {n for n in glyph_map if n.split(".")[0] in latin}
    for name in glyph_map:
        glyf[name].recalcBounds(glyf)
    gpos = font["GPOS"].table
    for top, exemplar in [(True, "acutecomb"), (False, "dotbelowcomb")]:
        def center(g):
            return otRound((g.xMin + g.xMax) / 2)

        def anchor(g, receiving):
            y = g.yMax if top == receiving else g.yMin
            gap = (32 if top else -32) if receiving else 0
            return builder.buildAnchor(center(g), y + gap)

        # Prepend a Latin subtable. Keep Bitter's existing positioning for
        # other scripts and its separate attachment classes (ogonek, horn).
        for i in feature(gpos, "mark").LookupListIndex:
            lookup = gpos.LookupList.Lookup[i]
            first = lookup.SubTable[0]
            table = getattr(first, "ExtSubTable", first)
            if not top and "uni0328" in table.MarkCoverage.glyphs:
                # Supply the ogonek on Latin letters without an upstream anchor.
                records = dict(zip(table.BaseCoverage.glyphs, table.BaseArray.BaseRecord))
                for n in bases - records.keys():
                    g = glyf[n]
                    records[n] = builder.buildBaseRecord(
                        [builder.buildAnchor(otRound((g.xMin + 2 * g.xMax) / 3), g.yMin)])
                table.BaseCoverage = builder.buildCoverage(records, glyph_map)
                table.BaseArray.BaseRecord = [records[n] for n in table.BaseCoverage.glyphs]
                table.BaseArray.BaseCount = len(records)
            if exemplar not in table.MarkCoverage.glyphs:
                continue
            marks = {n: (0, anchor(glyf[n], False)) for n in table.MarkCoverage.glyphs
                     if not n.startswith("uni0327")}
            anchors = {n: {0: anchor(glyf[n], True)} for n in bases}
            if "i.loclTRK.sc" in anchors and not top:
                anchors["i.loclTRK.sc"] = anchors["i.sc"]
            for name in ("ldot", "Ldot"):
                anchors[name] = anchors[name[0]]
            for cp, name in cmap.items():
                decomposition = ud.normalize("NFD", chr(cp))
                if len(decomposition) > 1 and all(ud.combining(ch) == 230 for ch in decomposition[1:]) and not top:
                    base = cmap.get(ord(decomposition[0]), "") + ".sc"
                    if base in anchors and name + ".sc" in anchors:
                        anchors[name + ".sc"] = anchors[base]
            sub = builder.buildMarkBasePosSubtable(marks, anchors, glyph_map)
            if hasattr(first, "ExtSubTable"):
                ext = ot.ExtensionPos()
                ext.Format, ext.ExtensionLookupType, ext.ExtSubTable = 1, 4, sub
                sub = ext
            lookup.SubTable.insert(0, sub)
            lookup.SubTableCount += 1
        for i in feature(gpos, "mkmk").LookupListIndex:
            for wrapper in gpos.LookupList.Lookup[i].SubTable:
                table = getattr(wrapper, "ExtSubTable", wrapper)
                if exemplar not in table.Mark1Coverage.glyphs:
                    continue
                for n, rec in zip(table.Mark1Coverage.glyphs, table.Mark1Array.MarkRecord):
                    rec.MarkAnchor = anchor(glyf[n], False)
                if not top:
                    # An ogonek can be the first mark in a below-mark stack.
                    records = dict(zip(table.Mark2Coverage.glyphs, table.Mark2Array.Mark2Record))
                    extras = [n for n in glyph_map if n.split(".")[0] == "uni0328"]
                    for n in extras:
                        records[n] = builder.buildMark2Record([anchor(glyf[n], True)])
                    table.Mark2Coverage = builder.buildCoverage(records, glyph_map)
                    table.Mark2Array.Mark2Record = [records[n] for n in table.Mark2Coverage.glyphs]
                    table.Mark2Array.Mark2Count = len(records)
                    mark_sets = font["GDEF"].table.MarkGlyphSetsDef
                    index = gpos.LookupList.Lookup[i].MarkFilteringSet
                    mark_sets.Coverage[index] = builder.buildCoverage(
                        set(mark_sets.Coverage[index].glyphs).union(extras), glyph_map)
                for n, rec in zip(table.Mark2Coverage.glyphs, table.Mark2Array.Mark2Record):
                    rec.Mark2Anchor = [anchor(glyf[n], True) if a else None for a in rec.Mark2Anchor]
