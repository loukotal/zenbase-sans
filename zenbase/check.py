"""Check the upstream character repertoire, outlines, layout and variable font."""

from pathlib import Path
from itertools import product
from string import ascii_lowercase
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOReader
from fontTools.pens.recordingPen import RecordingPen
from fontTools.varLib.instancer import instantiateVariableFont
import json
import subprocess

base = Path(__file__).parent.resolve()
dist = base / "dist"
upstream = TTFont(base.parent / "fonts/variable/AlloVariable.ttf")
coverage = set(upstream.getBestCmap())
for family in ("ZenbaseSans", "ZenbaseDisplay"):
    for ext in (".ttf", ".woff2"):
        font = TTFont(dist / (family + ext))
        assert set(font.getBestCmap()) == coverage
        assert font["name"].getDebugName(1).replace(" ", "") == family
        assert {"GPOS", "GSUB", "GDEF"} <= set(font.keys())
        for glyph in font.getGlyphOrder():
            font["glyf"][glyph].getCoordinates(font["glyf"])
        if family == "ZenbaseSans":
            assert font.getBestCmap()[ord("a")] == "a.1"
            assert {a.axisTag for a in font["fvar"].axes} == {"wght", "opsz"}
            if ext == ".ttf":
                for w, sz in [(100, 9), (450, 14), (900, 32)]:
                    instance = instantiateVariableFont(font, {"wght": w, "opsz": sz})
                    assert instance["OS/2"].usWeightClass == w
        else:
            assert "fvar" not in font
    print(family, len(coverage), "code points")

    def shape(lines, *flags):
        out = subprocess.check_output(
            ["hb-shape", str(dist / (family + ".ttf")), "--output-format=json", *flags],
            input="\n".join(lines) + "\n",
            text=True,
        )
        return [json.loads(row) for row in out.splitlines()]

    numbers = shape(["0123456789"], "--features=tnum")[0]
    assert len({g["ax"] for g in numbers}) == 1
    assert all(
        g["g"] != ".notdef"
        for g in shape(["zenbase • Crédit à Montréal • $1,725.50"])[0]
    )

pairs = ["".join(p) for p in product(ascii_lowercase, repeat=2)]
bounds = font["glyf"]
gaps = []
for pair, row in zip(pairs, shape(pairs, "--features=-liga,-calt,-clig")):
    if len(row) == 2:
        a, b = row
        gap = a["ax"] + b["dx"] + bounds[b["g"]].xMin - a["dx"] - bounds[a["g"]].xMax
        gaps.append((gap, pair))
print("Smallest horizontal bounding-box gaps", sorted(gaps)[:15])
assert len(gaps) == 676 and min(gaps)[0] > 0
with UFOReader(dist / "PillowOutlines.ufo") as source:
    glyphs = source.getGlyphSet()
    assert set(ascii_lowercase) <= set(glyphs.keys())
    for name in glyphs.keys():
        pen = RecordingPen()
        glyphs[name].draw(pen)
        assert not any(op == "endPath" for op, pts in pen.value)
