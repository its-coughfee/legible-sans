"""Builds the Legible Sans font from 'Legible Sans.svg'.

Run with:  py build.py
Needs:     py -m pip install fonttools
Output:    LegibleSans-Medium.ttf and test.html

How it works: every letter drawn in the SVG replaces that letter inside a copy
of Roboto Medium, so digits, punctuation and everything else stay as Roboto.
Spacing (the gap either side of each letter) is copied from the font the shape
came from, except for the letters listed in SPACING below, which are set by hand.
"""
import os
import re
import xml.etree.ElementTree as ET

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
SVG = os.path.join(HERE, "Legible Sans.svg")
OUT = os.path.join(HERE, "LegibleSans-Medium.ttf")
FONTS = os.path.join(HERE, "sources")  # the three Roboto fonts the shapes came from
FAMILY = "Legible Sans"
VERSION = "0.100"
URL = "https://github.com/its-coughfee/legible-sans"
COPYRIGHT = (
    "Copyright 2026 The Legible Sans Project Authors (" + URL + "). "
    "Copyright 2011 The Roboto Project Authors (https://github.com/googlefonts/roboto-classic). "
    "Copyright 2015 The Roboto Mono Project Authors (https://github.com/googlefonts/robotomono)."
)

# Hand-set spacing, in font units. For scale: a capital letter is 1456 units
# tall, and the stem of a lowercase l is about 240 units thick.
# Each entry is  letter: (gap on the left, gap on the right).
# Bigger number = more space on that side. Change, save, run build.py again.
#
# EXTRA is added to every letter on top of everything else, half on each side.
# It is the "loosen or tighten the whole font" dial. 0 = the source fonts' spacing.
EXTRA = 40

SPACING = {
    "I": (95, 95),
    "i": (85, 85),
    "j": (40, 120),
    "l": (85, 85),
    "t": (65, 70),
    "r": (70, 30),
    "f": (50, 30),
}

# Where the baseline sits for the letters that were reshaped by hand, since they
# no longer match a source font exactly. ("bottom", n): the lowest point of the
# shape is n units above the baseline. ("top", n): the highest point is n above.
BASELINE = {
    "f": ("bottom", 0),
    "h": ("bottom", 0),
    "i": ("bottom", 0),
    "j": ("top", 1494),
    "l": ("bottom", 0),
    "r": ("bottom", 0),
    "t": ("top", 1346),
}

# SVG shapes whose label doesn't say which single letter they are.
LABEL_FIX = {"text11": "f"}

UPM = 2048
SCALE = UPM / 31.75  # the SVG text was set at 31.75 units per em

SVGNS = "{http://www.w3.org/2000/svg}"


def read_svg():
    """Returns {letter: [contour, ...]} with contours in SVG coordinates."""
    root = ET.parse(SVG).getroot()
    letters = {}

    def visit(el, dx, dy):
        m = re.match(r"translate\(([-\d.e]+)[ ,]+([-\d.e]+)\)", el.get("transform", ""))
        if m:
            dx, dy = dx + float(m.group(1)), dy + float(m.group(2))
        elif el.get("transform"):
            raise SystemExit(f"Unsupported transform on {el.get('id')}: {el.get('transform')}")
        if el.tag == SVGNS + "path" and el.get("aria-label"):
            rec = RecordingPen()
            parse_path(el.get("d"), TransformPen(rec, (1, 0, 0, 1, dx, dy)))
            contours, cur = [], []
            for op in rec.value:
                cur.append(op)
                if op[0] in ("closePath", "endPath"):
                    contours.append(cur)
                    cur = []
            # drop stray slivers left over from editing
            contours = [c for c in contours
                        if (bounds(c)[2] - bounds(c)[0]) * SCALE > 30
                        or (bounds(c)[3] - bounds(c)[1]) * SCALE > 60]
            label = LABEL_FIX.get(el.get("id"), el.get("aria-label"))
            if len(label) == 1:
                letters.setdefault(label, []).extend(contours)
            else:
                # two letters side by side in one shape: split left to right
                contours.sort(key=lambda c: bounds(c)[0])
                groups = []
                for c in contours:
                    b = bounds(c)
                    if groups and b[0] < groups[-1][1]:
                        groups[-1][0].append(c)
                        groups[-1][1] = max(groups[-1][1], b[2])
                    else:
                        groups.append([[c], b[2]])
                if len(groups) != len(label):
                    raise SystemExit(f"Couldn't split {el.get('id')} '{label}' into letters")
                for ch, (cs, _) in zip(label, groups):
                    letters.setdefault(ch, []).extend(cs)
        for child in el:
            visit(child, dx, dy)

    visit(root, 0, 0)
    return letters


def bounds(contours):
    if contours and isinstance(contours[0], tuple):
        contours = [contours]
    bp = BoundsPen(None)
    for c in contours:
        for op, args in c:
            getattr(bp, op)(*args)
    return bp.bounds


def main():
    src = {k: TTFont(os.path.join(FONTS, f)) for k, f in [
        ("Roboto", "Roboto-Medium.ttf"),
        ("SemiCondensed", "Roboto_SemiCondensed-Medium.ttf"),
        ("Mono", "RobotoMono-Medium.ttf"),
    ]}

    def info(key, ch):
        f = src[key]
        name = f.getBestCmap()[ord(ch)]
        g = f["glyf"][name]
        adv = f["hmtx"][name][0]
        return dict(xmin=g.xMin, ymin=g.yMin, xmax=g.xMax, ymax=g.yMax,
                    lsb=g.xMin, rsb=adv - g.xMax)

    font = TTFont(os.path.join(FONTS, "Roboto-Medium.ttf"))
    glyf, hmtx, cmap = font["glyf"], font["hmtx"], font.getBestCmap()
    letters = read_svg()
    report = []

    for ch in sorted(letters):
        contours = letters[ch]
        x0, y0, x1, y1 = bounds(contours)
        w, h = (x1 - x0) * SCALE, (y1 - y0) * SCALE

        # which source font is this shape an untouched copy of, if any?
        match = None
        for key in ("SemiCondensed", "Roboto", "Mono"):
            i = info(key, ch)
            if abs(w - (i["xmax"] - i["xmin"])) < 3 and abs(h - (i["ymax"] - i["ymin"])) < 3:
                match = key
                break

        if ch in BASELINE:
            side, n = BASELINE[ch]
            base_y = (y1 if side == "bottom" else y0) + n / SCALE
        elif match:
            base_y = y0 + info(match, ch)["ymax"] / SCALE
        else:
            raise SystemExit(f"'{ch}' was reshaped but has no BASELINE entry")

        if ch in SPACING:
            lsb, rsb = SPACING[ch]
            how = "hand-set"
        else:
            i = info("SemiCondensed" if match == "SemiCondensed" else "Roboto", ch)
            lsb, rsb = i["lsb"], i["rsb"]
            how = "from " + ("SemiCondensed" if match == "SemiCondensed" else "Roboto")
        lsb, rsb = lsb + EXTRA / 2, rsb + EXTRA / 2

        # SVG coordinates -> font units, with y flipped and the baseline at 0
        t = (SCALE, 0, 0, -SCALE, lsb - x0 * SCALE, base_y * SCALE)
        tt = TTGlyphPen(None)
        pen = TransformPen(Cu2QuPen(tt, max_err=1.0, reverse_direction=False), t)
        for c in contours:
            for op, args in c:
                getattr(pen, op)(*args)
        name = cmap[ord(ch)]
        glyf[name] = tt.glyph()
        advance = round(lsb + w + rsb)
        hmtx[name] = (advance, round(lsb))
        report.append((ch, match or "reshaped", round(w), lsb, rsb, advance, how))

    # The original hinting no longer fits the new shapes, so remove it everywhere.
    for tag in ("fpgm", "prep", "cvt ", "hdmx", "LTSH", "VDMX"):
        if tag in font:
            del font[tag]
    for name in font.getGlyphOrder():
        g = glyf[name]
        if hasattr(g, "program"):
            g.removeHinting()

    # Roboto swaps "fi", "ff", "ffi" for joined-up shapes built on its own f.
    # Those would bring the old f back, so switch that feature off.
    if "GSUB" in font:
        for fr in font["GSUB"].table.FeatureList.FeatureRecord:
            if fr.FeatureTag == "liga":
                fr.Feature.LookupListIndex = []
                fr.Feature.LookupCount = 0

    names = {
        0: COPYRIGHT,
        1: FAMILY + " Medium",
        2: "Regular",
        3: f"{VERSION};{FAMILY.replace(' ', '')}-Medium",
        4: FAMILY + " Medium",
        5: "Version " + VERSION,
        6: FAMILY.replace(" ", "") + "-Medium",
        8: "its-coughfee",
        9: "its-coughfee, from Roboto by Christian Robertson and Roboto Mono by Google",
        10: "Aims for the legibility of a monospaced font without its rigidity: the skinniest "
            "letters take wider shapes from Roboto Mono, and the widest (capitals, m and w) "
            "take a gentle reduction in width from Roboto Semi-Condensed. "
            "Based on Roboto and Roboto Mono; not affiliated with or endorsed by Google.",
        11: URL,
        12: URL,
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
            "This license is available with a FAQ at: https://openfontlicense.org",
        14: "https://openfontlicense.org",
        16: FAMILY,
        17: "Medium",
    }
    font["name"].names = []
    for name_id, text in names.items():
        font["name"].setName(text, name_id, 3, 1, 0x409)
    font["head"].fontRevision = float(VERSION)
    font["OS/2"].usWeightClass = 500

    font.save(OUT)
    write_test_page()
    missing = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz" if c not in letters]
    print(f"{'':2}{'shape from':15}{'width':>6}{'left':>6}{'right':>6}{'total':>7}  spacing")
    for r in report:
        print(f"{r[0]:2}{r[1]:15}{r[2]:>6}{r[3]:>6}{r[4]:>6}{r[5]:>7}  {r[6]}")
    print("Letters not in the SVG (left as plain Roboto):", " ".join(missing) or "none")
    print("Saved", OUT)


def write_test_page():
    """Writes test.html with the font built in, so it opens anywhere."""
    import base64
    b64 = base64.b64encode(open(OUT, "rb").read()).decode()
    html = TEST_PAGE.replace("@@FONT@@", b64)
    with open(os.path.join(HERE, "test.html"), "w", encoding="utf-8") as fh:
        fh.write(html)


TEST_PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Legible Sans test</title>
<style>
@font-face { font-family: "RL Test"; src: url(data:font/ttf;base64,@@FONT@@); }
body { margin: 0; padding: 24px; background: #fff; color: #111;
       font-family: "RL Test"; max-width: 1000px; }
.note { font-family: system-ui, sans-serif; font-size: 14px; color: #555; margin: 28px 0 6px; }
#box { font-size: 40px; line-height: 1.35; border: 2px solid #999; border-radius: 8px;
       padding: 14px; min-height: 2em; outline: none; }
.big { font-size: 64px; line-height: 1.2; margin: 0; overflow-wrap: anywhere; }
.s24 { font-size: 24px; line-height: 1.45; } .s16 { font-size: 16px; line-height: 1.5; }
.s12 { font-size: 12px; line-height: 1.5; }
p { margin: 0; }
</style></head><body>
<div class="note" style="margin-top:0">Type here to try your own words</div>
<div id="box" contenteditable="true" spellcheck="false">Illicit jilt, fifth trill, little hilltop traffic</div>
<div class="note">Every letter</div>
<p class="big">ABCDEFGHIJKLM NOPQRSTUVWXYZ abcdefghijklm nopqrstuvwxyz 0123456789</p>
<div class="note">Lookalikes</div>
<p class="big">Il1| O0 rn m cl d ij tf</p>
<div class="note">Reading size, large</div>
<p class="s24">The quick brown fox jumps over the lazy dog. Illinois millipedes fill little jam jars at the hilltop traffic light, while Jill flits from trellis to lily with a fifth jiffy bag of tiny title fittings.</p>
<div class="note">Reading size, normal</div>
<p class="s16">The quick brown fox jumps over the lazy dog. Illinois millipedes fill little jam jars at the hilltop traffic light, while Jill flits from trellis to lily with a fifth jiffy bag of tiny title fittings. Pack my box with five dozen liquor jugs. How vexingly quick daft zebras jump!</p>
<div class="note">Reading size, small</div>
<p class="s12">The quick brown fox jumps over the lazy dog. Illinois millipedes fill little jam jars at the hilltop traffic light, while Jill flits from trellis to lily with a fifth jiffy bag of tiny title fittings. Pack my box with five dozen liquor jugs. How vexingly quick daft zebras jump!</p>
</body></html>
"""


if __name__ == "__main__":
    main()
