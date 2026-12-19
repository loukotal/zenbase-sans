"""Build the two zenbase families from Allo's checked-in variable binary."""

from pathlib import Path
import shutil
from string import ascii_lowercase
from types import SimpleNamespace
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.pointPen import SegmentToPointPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.svgLib.path import parse_path
from fontTools.ufoLib import UFOWriter
from outlines import D

HERE = Path(__file__).parent.resolve()
ROOT = HERE.parent
OUT = HERE / "dist"
SOURCE = ROOT / "fonts/variable/AlloVariable.ttf"
OUT.mkdir(exist_ok=True)
URL = "https://github.com/loukotal/zenbase-sans"


def rename(font, family):
    names = font["name"]
    ps = family.replace(" ", "")
    for record in names.names:
        text = record.toUnicode()
        if "AlloVariable" in text or "Allo Variable" in text:
            record.string = (
                text.replace("AlloVariable", ps)
                .replace("Allo Variable", family)
                .encode(record.getEncoding())
            )
    replacements = {
        1: family,
        2: "Regular",
        3: "0.100;ZBSE;" + ps + "-Regular",
        4: family + " Regular",
        5: "Version 0.100",
        6: ps + "-Regular",
        8: "zenbase",
        9: "zenbase, based on Allo by Josh Puckett and Inter by Rasmus Andersson",
        11: URL,
        12: URL,
    }
    for key, value in replacements.items():
        names.removeNames(nameID=key)
        names.setName(value, key, 3, 1, 1033)
    font["head"].fontRevision = 0.1
    font["OS/2"].achVendID = "ZBSE"


def export(font, family):
    rename(font, family)
    stem = family.replace(" ", "")
    font.save(OUT / (stem + ".ttf"))
    font.flavor = "woff2"
    font.save(OUT / (stem + ".woff2"))


def make_text():
    font = instantiateVariableFont(
        TTFont(SOURCE, recalcTimestamp=False), {"ROND": 84}, inplace=True
    )
    # Use Allo's single-storey a, including its precomposed accented forms.
    table = font["GSUB"].table
    alternates = {}
    for feature in table.FeatureList.FeatureRecord:
        if feature.FeatureTag == "ss01":
            for index in feature.Feature.LookupListIndex:
                for sub in table.LookupList.Lookup[index].SubTable:
                    alternates.update(sub.mapping)
    assert alternates["a"] == "a.1"
    for cmap in font["cmap"].tables:
        if cmap.isUnicode():
            for cp, name in list(cmap.cmap.items()):
                if name in alternates:
                    cmap.cmap[cp] = alternates[name]
    export(font, "Zenbase Sans")


def make_display():
    axes = {"opsz": 32, "wght": 600, "ROND": 100}
    font = instantiateVariableFont(
        TTFont(SOURCE, recalcTimestamp=False), axes, inplace=True
    )
    if "STAT" in font:
        del font["STAT"]
    # Package the display weight as its own standalone regular face.
    font["OS/2"].usWeightClass = 400
    assert set(ascii_lowercase) <= D.keys()
    family = "Zenbase Display"
    with UFOWriter(OUT / "PillowOutlines.ufo", formatVersion=3) as ufo:
        ufo.writeInfo(
            SimpleNamespace(
                familyName=family + " Sketches",
                styleName="Regular",
                unitsPerEm=2048,
                ascender=1600,
                descender=-448,
                xHeight=1035,
                capHeight=1490,
            )
        )
        glyphs = ufo.getGlyphSet()
        for char, (width, path, transform) in D.items():
            # Match source advances to retain mark positions and kerning.
            advance = font["hmtx"][char][0]
            bearing = 70 if char in "bhliknmrup" else 53
            scale = min(11.25, (advance - 2 * bearing) / width)
            if char in "ilj":
                scale = 10.35
            offset = (advance - width * scale) / 2 + (30 if char == "j" else 0)
            sy = 1490 / 134 if char.isupper() else 10.35

            def record(svg):
                result = RecordingPen()
                pen = TransformPen(result, (scale, 0, 0, -sy, offset, sy * 100))
                if transform[0] * transform[3] < 0:
                    pen = ReverseContourPen(pen)
                parse_path(svg, TransformPen(pen, transform))
                return result

            outline = record(path)
            glyphs.writeGlyph(
                char,
                SimpleNamespace(width=advance, unicodes=[ord(char)]),
                lambda pp: outline.replay(SegmentToPointPen(pp)),
            )
            targets = {char: outline}
            if char in "ij":
                targets[char + "dotless"] = record(path.split("Z")[0] + "Z")
            if char == "a":
                targets["a.1"] = outline
            for name, points in targets.items():
                tt = TTGlyphPen(None)
                points.replay(Cu2QuPen(tt, 0.8))
                glyph = tt.glyph()
                glyph.recalcBounds(font["glyf"])
                font["glyf"][name] = glyph
                font["hmtx"][name] = (font["hmtx"][name][0], glyph.xMin)
        glyphs.writeContents()
        ufo.writeLayerContents()
    # Without ligatures Allo's f/t pair adjustments collide with the new crossbars.
    for lookup in font["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType != 2:
            continue
        for sub in lookup.SubTable:
            if sub.Format == 1:
                for first, pairs in zip(sub.Coverage.glyphs, sub.PairSet):
                    if first in ("f", "t"):
                        for pair in pairs.PairValueRecord:
                            if pair.SecondGlyph in ("f", "t"):
                                pair.Value1.XAdvance = -24
    export(font, family)
    font = TTFont(OUT / "ZenbaseDisplay.ttf")
    glyphset = font.getGlyphSet()
    pen = SVGPathPen(glyphset)
    x = 0
    for char in "zenbase":
        glyphset[char].draw(TransformPen(pen, (1, 0, 0, -1, x, 1440)))
        x += font["hmtx"][char][0]
    (OUT / "zenbase.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x} 1490"><path fill="#0a6375" d="{pen.getCommands()}"/></svg>\n'
    )


if __name__ == "__main__":
    make_display()
    make_text()
    shutil.copy(ROOT / "OFL.txt", OUT)
