"""Build the two zenbase families from Allo's checked-in variable binary."""

import shutil
from pathlib import Path
from string import ascii_lowercase
from types import SimpleNamespace

from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.pointPen import SegmentToPointPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.ufoLib import UFOWriter
from fontTools.varLib.instancer import instantiateVariableFont

from masters import install
from outlines import D

HERE = Path(__file__).parent.resolve()
ROOT = HERE.parent
OUT = HERE / "dist"
SOURCE = ROOT / "fonts/variable/AlloVariable.ttf"
OUT.mkdir(exist_ok=True)
URL = "https://github.com/loukotal/zenbase-sans"


def rename(font, family):
    names = font["name"]
    version = "0.210" if family == "Zenbase Display" else "0.100"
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
        3: version + ";ZBSE;" + ps + "-Regular",
        4: family + " Regular",
        5: "Version " + version,
        6: ps + "-Regular",
        8: "zenbase",
        9: "zenbase, based on Allo by Josh Puckett and Inter by Rasmus Andersson",
        11: URL,
        12: URL,
    }
    for key, value in replacements.items():
        names.removeNames(nameID=key)
        names.setName(value, key, 3, 1, 1033)
    font["head"].fontRevision = float(version)
    font["OS/2"].achVendID = "ZBSE"


def export(font, family):
    rename(font, family)
    if family == "Zenbase Display":
        display_names(font)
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


def display_names(font):
    # Rebuild the style menu after pinning optical size and moving the default.
    names = font["name"]
    weights = [
        (350, "Book"),
        (400, "Regular"),
        (500, "Medium"),
        (600, "SemiBold"),
        (700, "Bold"),
        (800, "ExtraBold"),
    ]
    corners = [(100, "Round"), (50, "Soft"), (0, "Square")]
    for key, value in {
        1: "Zenbase Display SemiBold",
        2: "Regular",
        3: "0.210;ZBSE;ZenbaseDisplay-SemiBold",
        4: "Zenbase Display SemiBold",
        6: "ZenbaseDisplay-SemiBold",
        16: "Zenbase Display",
        17: "SemiBold",
        25: "ZenbaseDisplay",
    }.items():
        names.removeNames(nameID=key)
        names.setName(value, key, 3, 1, 1033)
    instances = font["fvar"].instances
    instances.clear()
    for r, corner in corners:
        for w, weight in weights:
            label = weight if r == 100 else f"{weight} {corner}"
            inst = NamedInstance()
            inst.subfamilyNameID = names.addName(label, platforms=((3, 1, 1033),))
            inst.postscriptNameID = names.addName(
                "ZenbaseDisplay-" + label.replace(" ", ""), platforms=((3, 1, 1033),)
            )
            inst.coordinates = {"wght": w, "ROND": r}
            instances.append(inst)
    buildStatTable(
        font,
        [
            {
                "tag": "wght",
                "name": "Weight",
                "values": [
                    {"value": w, "name": n, "flags": 2 if w == 400 else 0}
                    for w, n in weights
                ],
            },
            {
                "tag": "ROND",
                "name": "Roundness",
                "values": [
                    {"value": r, "name": n, "flags": 2 if r == 100 else 0}
                    for r, n in corners
                ],
            },
        ],
        macNames=False,
    )


def make_display():
    axes = {"opsz": 32, "wght": (350, 600, 800), "ROND": (0, 100, 100)}
    font = instantiateVariableFont(
        TTFont(SOURCE, recalcTimestamp=False), axes, inplace=True
    )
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

            outline = RecordingPen()
            pen = TransformPen(outline, (scale, 0, 0, -sy, offset, sy * 100))
            if transform[0] * transform[3] < 0:
                pen = ReverseContourPen(pen)
            parse_path(path, TransformPen(pen, transform))
            glyphs.writeGlyph(
                char,
                SimpleNamespace(
                    width=advance, unicodes=[ord(char)] if len(char) == 1 else []
                ),
                lambda pp, outline=outline: outline.replay(SegmentToPointPen(pp)),
            )
            names = [char]
            if char in "ij":
                names.append(char + "dotless")

            for name in names:
                install(font, char, name, (scale, 0, 0, -sy, offset, sy * 100))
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
    for record in font["name"].names:
        if record.toUnicode() == "Single-story a":
            record.string = "Double-storey a".encode(record.getEncoding())
    export(font, family)
    font = TTFont(OUT / "ZenbaseDisplay.ttf")
    glyphset = font.getGlyphSet()
    for alternate, filename in [(False, "zenbase.svg"), (True, "zenbase-double.svg")]:
        pen = SVGPathPen(glyphset)
        x = 0
        for char in "zenbase":
            name = "a.1" if alternate and char == "a" else char
            glyphset[name].draw(TransformPen(pen, (1, 0, 0, -1, x, 1440)))
            x += font["hmtx"][name][0]
        (OUT / filename).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x} 1490"><path fill="#0a6375" d="{pen.getCommands()}"/></svg>\n'
        )


if __name__ == "__main__":
    make_display()
    make_text()
    shutil.copy(ROOT / "OFL.txt", OUT)
