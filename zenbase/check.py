"""Check the upstream character repertoire, outlines, layout and variable font."""

import json
import subprocess
from itertools import product
from pathlib import Path
from string import ascii_lowercase

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOReader
from fontTools.varLib.instancer import instantiateVariableFont

base = Path(__file__).parent.resolve()
dist = base / "dist"
upstream = TTFont(base.parent / "fonts/variable/AlloVariable.ttf")
coverage = set(upstream.getBestCmap())
for family in ("ZenbaseSans", "ZenbaseDisplay"):
    for ext in (".ttf", ".woff2"):
        font = TTFont(dist / (family + ext))
        assert set(font.getBestCmap()) == coverage
        assert (font["name"].getDebugName(16) or font["name"].getDebugName(1)).replace(
            " ", ""
        ) == family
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
            assert {
                a.axisTag: (a.minValue, a.defaultValue, a.maxValue)
                for a in font["fvar"].axes
            } == {"wght": (350, 600, 800), "ROND": (0, 100, 100)}
            assert len(font["fvar"].instances) == 18
            for key, limits in [("ROND", (0, 100)), ("wght", (350, 800))]:
                sets = [font.getGlyphSet(location={key: value}) for value in limits]
                for char in [*(ascii_lowercase + "SZ"), "a.1"]:
                    pens = [RecordingPen(), RecordingPen()]
                    for gs, pen in zip(sets, pens):
                        gs[char].draw(pen)
                    assert pens[0].value != pens[1].value, (key, char)
    print(family, len(coverage), "code points")

    def shape(lines, *flags, family=family):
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
for w, r in product((350, 475, 600, 700, 800), (0, 50, 100)):
    glyphset = font.getGlyphSet(location={"wght": w, "ROND": r})

    bounds = {}
    for char in [*ascii_lowercase, "a.1"]:
        pen = BoundsPen(glyphset)
        glyphset[char].draw(pen)
        bounds[char] = pen.bounds
    gaps = []
    for pair, row in zip(
        pairs,
        shape(pairs, "--features=-liga,-calt,-clig", f"--variations=wght={w},ROND={r}"),
        strict=True,
    ):
        a, b = row
        gap = a["ax"] + b["dx"] + bounds[b["g"]][0] - a["dx"] - bounds[a["g"]][2]
        gaps.append((gap, pair))
    print(w, r, "minimum gap", min(gaps))
    assert len(gaps) == 676 and min(gaps)[0] > 0
    altpairs = [pair for pair in pairs if "a" in pair]
    for pair, row in zip(
        altpairs,
        shape(altpairs, "--features=ss01", f"--variations=wght={w},ROND={r}"),
        strict=True,
    ):
        a, b = row
        assert "a.1" in (a["g"], b["g"])
        assert a["ax"] + b["dx"] + bounds[b["g"]][0] > a["dx"] + bounds[a["g"]][2], pair
assert [g["g"] for g in shape(["aáà"], "--features=ss01")[0]] == [
    "a.1",
    "aacute.1",
    "agrave.1",
]
with UFOReader(dist / "PillowOutlines.ufo") as source:
    glyphs = source.getGlyphSet()
    assert set(ascii_lowercase) <= set(glyphs.keys())
    for name in sorted(glyphs.keys()):
        pen = RecordingPen()
        glyphs[name].draw(pen)
        assert not any(op == "endPath" for op, pts in pen.value)
