"""Compatible 350-weight drawings, in the same design grid as outlines.py."""

import re

from fontTools.misc.bezierTools import splitCubicAtT, splitQuadraticAtT
from fontTools.pens.cu2quPen import Cu2QuMultiPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.models import supportScalar

from outlines import D

light = {}
light["z"] = (
    "M3 6 Q3 0 10 0 H72 Q80 0 80 7 Q80 11 76 16 L19 87 H74 Q81 87 81 94 Q81 100 74 100 H9 Q1 100 1 93 Q1 89 6 83 L62 13 H10 Q3 13 3 6Z"
)
light["Z"] = (
    "M4 -27 Q4 -34 11 -34 H88 Q96 -34 96 -26 Q96 -21 92 -16 L21 85 H89 Q97 85 97 93 Q97 100 89 100 H9 Q1 100 1 92 Q1 87 5 82 L76 -19 H11 Q4 -19 4 -27Z"
)
light["e"] = (
    "M13 55 C15 88 48 97 78 81 C86 77 88 87 82 92 C73 99 59 102 46 102 C15 102 0 83 0 51 C0 19 16 -2 46 -2 C75 -2 89 18 89 47 Q89 54 82 54Z M13 43 L76 42 C74 1 19 0 13 43Z"
)
light["n"] = (
    "M0 94 V6 C0 -2 13 -2 13 6 V20 C19 5 33 -2 51 -2 C77 -2 89 13 89 39 V94 C89 102 76 102 76 94 V42 C76 21 68 13 49 13 C26 13 13 26 13 48 V94 C13 102 0 102 0 94Z"
)
light["u"] = light["n"]
light["h"] = light["n"].replace("V6 C0 -2 13 -2 13 6", "V-29 C0 -38 13 -39 13 -30")
light["b"] = (
    "M0 94 V-29 C0 -38 13 -39 13 -30 V20 C20 5 33 -2 51 -2 C80 -2 94 18 94 50 C94 82 79 102 51 102 C33 102 20 95 13 80 V94 C13 102 0 102 0 94Z M13 50 C13 74 25 88 47 88 C70 88 81 74 81 50 C81 26 70 12 47 12 C25 12 13 26 13 50Z"
)
for c in "dpq":
    light[c] = light["b"]
light["a"] = light["b"].replace("V-29 C0 -38 13 -39 13 -30", "V6 C0 -2 13 -2 13 6")
light["s"] = (
    "M2 28 C2 8 19 -2 44 -2 C61 -2 80 3 80 13 C80 20 75 20 69 17 C49 7 15 11 15 28 C15 51 83 32 83 72 C83 93 66 102 39 102 C19 102 0 96 0 87 C0 81 5 80 11 83 C33 93 70 91 70 72 C70 46 2 65 2 28Z"
)
light["S"] = (
    "M3 3 C3 -23 23 -36 52 -36 C74 -36 94 -29 94 -19 C94 -12 90 -11 82 -15 C57 -27 17 -23 17 2 C17 39 98 9 98 62 C98 89 77 102 44 102 C19 102 0 94 0 84 C0 77 6 76 13 80 C38 92 84 90 84 63 C84 26 3 56 3 3Z"
)
light["o"] = (
    D["o"][1].split("Z")[0]
    + "Z M48 12 C25 12 13 25 13 50 C13 75 25 88 48 88 C71 88 83 75 83 50 C83 25 71 12 48 12Z"
)
light["c"] = (
    "M0 50 C0 17 17 -2 48 -2 C64 -2 80 3 80 12 Q80 22 70 17 C39 3 13 16 13 50 C13 84 39 97 70 83 Q80 78 80 88 C80 97 64 102 48 102 C17 102 0 83 0 50Z"
)
light["l"] = "M5 94 V-29 C5 -38 18 -39 18 -30 V94 C18 102 5 102 5 94Z"
light["i"] = (
    "M5 94 V6 C5 -2 18 -2 18 6 V94 C18 102 5 102 5 94Z M3 -24 C3 -35 20 -35 20 -24 C20 -13 3 -13 3 -24Z"
)
light["j"] = (
    "M17 6 C17 -2 30 -2 30 6 V105 Q30 138 4 138 C-4 138 -5 126 3 125 Q17 124 17 103Z M15 -24 C15 -35 32 -35 32 -24 C32 -13 15 -13 15 -24Z"
)
light["t"] = (
    "M19 0 V-18 C19 -27 32 -28 32 -19 V0 H59 C68 0 68 13 59 13 H32 V64 Q32 90 58 87 C70 85 69 102 48 102 Q19 102 19 68 V13 H6 C-2 13 -2 0 6 0Z"
)
light["r"] = (
    "M0 94 V6 C0 -2 13 -2 13 6 V23 Q23 -2 52 -2 C61 -2 61 11 52 12 Q13 14 13 53 V94 C13 102 0 102 0 94Z"
)
light["y"] = (
    "M1 9 C-3 -1 10 -4 14 5 L46 84 L78 5 C82 -4 95 -1 91 9 L52 106 Q39 138 17 138 C5 138 5 125 15 125 Q32 125 39 100Z"
)
light["g"] = (
    "M81 20 V6 C81 -2 94 -2 94 6 V93 C94 124 78 138 46 138 C25 138 9 132 9 124 C9 118 13 116 19 119 C56 132 83 122 81 91 V76 C74 90 61 96 42 96 C14 96 0 78 0 49 C0 19 14 -2 42 -2 C61 -2 74 6 81 20Z M81 48 C81 26 69 12 47 12 C24 12 13 26 13 48 C13 70 24 83 47 83 C69 83 81 70 81 48Z"
)
light["m"] = (
    "M0 94 V6 C0 -2 13 -2 13 6 V19 C18 5 30 -2 45 -2 Q67 -2 73 19 Q83 -2 106 -2 Q139 -2 139 37 V94 C139 102 126 102 126 94 V40 Q126 13 103 13 Q76 13 76 46 V94 C76 102 63 102 63 94 V40 Q63 13 40 13 Q13 13 13 46 V94 C13 102 0 102 0 94Z"
)
light["f"] = (
    "M18 94 V13 H5 C-3 13 -3 0 5 0 H18 Q18 -38 49 -38 C66 -38 66 -25 52 -25 Q31 -25 31 0 H58 C66 0 66 13 58 13 H31 V94 C31 102 18 102 18 94Z"
)
light["k"] = (
    "M0 94 V-29 C0 -38 13 -39 13 -30 V54 L69 2 C76 -4 85 5 78 12 L42 46 L83 89 C90 97 79 106 72 98 L32 55 L13 72 V94 C13 102 0 102 0 94Z"
)
light["v"] = (
    "M1 9 C-3 -1 10 -4 14 5 L45 84 L75 5 C79 -4 92 -1 88 9 L54 93 C50 103 39 103 35 93Z"
)
light["w"] = (
    "M1 9 C-2 -1 11 -4 14 5 L39 83 L60 6 C62 -2 73 -2 75 6 L96 83 L121 5 C124 -4 137 -1 134 9 L105 94 C102 103 91 103 88 94 L67 20 L47 94 C44 103 33 103 30 94Z"
)
light["x"] = (
    "M4 11 C-2 3 8 -5 15 3 L43 39 L70 3 C77 -5 87 3 81 11 L51 49 L82 89 C88 97 77 105 70 97 L42 60 L14 97 C7 105 -4 97 3 89 L34 49Z"
)


light["a.1"] = (
    "M8 19 C8 8 29 -2 48 -2 C74 -2 85 11 85 35 V74 C85 86 89 90 96 88 C104 86 104 96 98 99 C86 105 74 99 73 83 C65 96 52 102 34 102 C12 102 0 91 0 74 C0 52 17 45 46 41 L72 38 C72 18 63 10 46 10 C34 10 24 14 17 20 C12 25 8 24 8 19Z M72 49 L46 52 C23 55 13 61 13 73 C13 84 21 91 36 91 C57 91 72 77 72 61Z"
)


def drawing(char, weight):
    path = D[char][1]
    if weight == 600:
        return path
    if weight == 350:
        return light[char]
    # Extend the stroke changes to the heavy end, limiting tight joins.
    factor = 0.46 if char in "mwsegS" or char == "a.1" else 0.6
    pattern = r"-?\d+"
    assert re.sub(pattern, "", path) == re.sub(pattern, "", light[char])
    vals = iter(map(int, re.findall(pattern, light[char])))
    return re.sub(
        pattern,
        lambda m: str(round(int(m[0]) * (1 + factor) - next(vals) * factor, 2)),
        path,
    )


# Terminal segments (indexed in the unreflected SVG). Split at both shoulders
# so the same points can draw a semicircle and a short-radius rectangular cap.
caps = {
    "a.1": (5,),
    **dict.fromkeys("nhu", (2, 7, 12)),
    **dict.fromkeys("bdpqa", (2, 9)),
    "e": (2,),
    "l": (2, 4),
    "i": (2, 4),
    "t": (2, 5, 13),
    "r": (2, 5, 8),
    "y": (1, 4, 7),
    "g": (2,),
    "m": (2, 9, 14, 19),
    "f": (3, 6, 9, 12),
    "j": (1, 4),
    "k": (2, 5, 8, 12),
    "v": (1, 4),
    "w": (1, 7),
    "x": (1, 4, 7, 10),
}


def mix(a, b, t):
    return tuple(x + t * (y - x) for x, y in zip(a, b))


def cap(p, a, b, q):
    # Project cap tangents toward the terminal plane and shorten the radii.
    A = mix(p, a, 0.75)
    B = mix(q, b, 0.75)
    l, r = mix(A, B, 0.09), mix(A, B, 0.91)
    return [
        (p, mix(p, A, 0.96), mix(A, l, 0.1), l),
        (l, mix(l, r, 0.33), mix(l, r, 0.67), r),
        (r, mix(B, r, 0.1), mix(q, B, 0.96), q),
    ]


def draw(char, weight, rounded, transform, dotless):
    src = RecordingPen()
    path = drawing(char, weight)
    parse_path(path.split("Z")[0] + "Z" if dotless else path, src)
    result = RecordingPen()
    pen = TransformPen(result, transform)
    reflect = D[char][2]
    if reflect[0] * reflect[3] < 0:
        pen = ReverseContourPen(pen)
    pen = TransformPen(pen, reflect)
    prev = None
    for i, (op, args) in enumerate(src.value):
        if op == "curveTo" and i in caps.get(char, ()):
            pieces = (
                splitCubicAtT(prev, *args, 0.24, 0.76) if rounded else cap(prev, *args)
            )
            for piece in pieces:
                pen.curveTo(*piece[1:])
        elif op == "qCurveTo" and char in "zZc":
            a, q = args
            pieces = splitQuadraticAtT(prev, a, q, 0.25, 0.75)
            if not rounded:
                l, r = mix(prev, a, 0.89), mix(q, a, 0.89)
                pieces = [
                    (prev, mix(prev, l, 0.5), l),
                    (l, a, r),
                    (r, mix(r, q, 0.5), q),
                ]
            for piece in pieces:
                pen.qCurveTo(*piece[1:])
        elif op == "curveTo" and not rounded:
            a, b, q = args
            factor = 1.19 if char == "o" else 1.10
            if char in "sS" and i in (3, 8):
                factor = 1.28
            if char in "sS" and i in (5, 10):
                factor = 1
            if char == "e" and i == 12:
                factor = 1.07
            pen.curveTo(mix(prev, a, factor), mix(q, b, factor), q)
        else:
            getattr(pen, op)(*args)
        if args:
            prev = args[-1]
    return result


def install(font, char, name, trans):
    # Preserve Allo's advance deltas exactly, including its non-linear avar and
    # intermediate supports. Outline edits interpolate over six design locations.
    old = font["gvar"].variations[name]
    advance = font["hmtx"][name][0]
    width = D[char][0]
    locations = [(600, 100), (350, 100), (800, 100), (600, 0), (350, 0), (800, 0)]
    shifts = {600: 0}
    for w, pos in [(350, -1), (800, 1)]:
        shifts[w] = round(
            sum(
                supportScalar({"wght": pos, "ROND": 0}, t.axes)
                * (t.coordinates[-3] or (0, 0))[0]
                for t in old
            )
        )
    records = []
    for w, r in locations:
        dx = shifts[w]
        sx, _, _, sy, origin, y = trans
        change = dx * 0.68 if char not in "ilj" else 0
        if char == "j" and w == 350:
            change = -26
        if char == "x" and not r:
            change -= 50
        placement = (sx + change / width, 0, 0, sy, origin + (dx - change) / 2, y)
        records.append(draw(char, w, r, placement, name.endswith("dotless")))
    pens = [TTGlyphPen(None) for rec in records]
    converter = Cu2QuMultiPen(pens, 0.8)
    for group in zip(*(rec.value for rec in records), strict=True):
        op = group[0][0]
        assert all(g[0] == op for g in group)
        call = getattr(converter, op)
        if op == "closePath":
            call()
        else:
            call([g[1] for g in group])
    glyphs = [pen.glyph() for pen in pens]
    base = glyphs[0]
    assert all(
        g.flags == base.flags and g.endPtsOfContours == base.endPtsOfContours
        for g in glyphs
    ), char
    base.recalcBounds(font["glyf"])
    font["glyf"][name] = base
    font["hmtx"][name] = (advance, base.xMin)
    deltas = []
    for t in old:
        phantom = [v or (0, 0) for v in t.coordinates[-4:]]
        if any(v != (0, 0) for v in phantom):
            deltas.append(
                TupleVariation(t.axes, [(0, 0)] * len(base.coordinates) + phantom)
            )
    W = [{"wght": (-1, -1, 0)}, {"wght": (0, 1, 1)}]
    R = {"ROND": (-1, -1, 0)}
    for index, support in enumerate([*W, R, W[0] | R, W[1] | R], 1):
        diff = glyphs[index].coordinates - base.coordinates
        if index >= 4:
            diff -= glyphs[index - 3].coordinates - base.coordinates
            diff -= glyphs[3].coordinates - base.coordinates
        deltas.append(TupleVariation(support, list(diff) + [(0, 0)] * 4))
    font["gvar"].variations[name] = deltas
