# zenbase type studies

![zenbase](zenbase/dist/zenbase.svg)

Two upright typefaces for zenbase based on [Allo 1.2.5 by Josh Puckett](https://github.com/joshpuckett/allo/tree/966975b4ea954dcdbb8eabd15e4fbfa313433775), which in turn builds on Inter. This is a working design study, version 0.100.

* **Zenbase Display** is a single headline weight. Its lowercase alphabet and capital S and Z come from the Pillow 03 study. The other capitals, numbers, symbols, and layout tables start from Allo at weight 600, optical size 32, and maximum roundness. Its CSS weight is 400 because it ships as a standalone face.
* **Zenbase Sans** is the text companion. It uses Allo's outlines at roundness 84 with a single-storey a by default. Weight runs from 100 to 900 and optical size from 9 to 32. Try weight 450 in paragraphs and 650 in buttons.

## Try it

Open [the specimen](zenbase/dist/specimen.html) locally with the rest of the [distribution](zenbase/dist) in the same folder. Install the TTF files for desktop use. For the web, keep the WOFF2 files, zenbase.css and OFL.txt together.

```css
@import "./zenbase.css";

body { font: 450 18px/1.5 "Zenbase Sans", sans-serif; }
h1 { font: 400 3.5rem/1.05 "Zenbase Display", sans-serif; }
.amount { font-variant-numeric: tabular-nums; }
```

## Edit and build

The editable UFO contains just the 28 custom outlines. It is an export for design review in Shift. Regeneration overwrites it, so edit a copy. The build reads [outlines.py](zenbase/outlines.py), which stores SVG contours in a 100-unit x-height coordinate system with the baseline at y=100. Update that file to persist design edits.

From the repository root with Python 3.11+ and HarfBuzz command-line tools installed, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r zenbase/requirements.txt
.venv/bin/python zenbase/build.py
.venv/bin/python zenbase/check.py
```

The build starts from the checked-in AlloVariable.ttf and preserves upstream sources. It keeps existing advances and mark positioning, adjusts f/t spacing, and embeds new family names. Checks cover Unicode repertoire, the two webfonts and desktop fonts, variable instances, tabular figures, sample text, lowercase pair bounds with ligatures disabled, and the exported contours.

## Review before release

The retained ligatures, alternate forms, accented composites and kerning were designed for Allo. Review them in context before production use. Both faces are upright only. The upstream [Allo documentation](ALLO.md), assets, and build tooling describe the original family.

## License

[SIL Open Font License 1.1](OFL.txt). Copyright 2026 Josh Puckett and copyright 2016 The Inter Project Authors. The derivative fonts retain their notices and license. The name zenbase identifies this derivative study.
