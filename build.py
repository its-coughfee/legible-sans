"""Builds the Legible Sans fonts.

Run with:  py build.py
Needs:     py -m pip install fonttools
Output:    one font for each weight in WEIGHTS (LegibleSans-Regular.ttf and so on),
           test.html, and the sample image proof.png (drawn by Chrome or Edge;
           skipped with a warning if neither is installed)

How it works: each font starts as a copy of Roboto at the same weight, so
digits, punctuation and everything else stay as Roboto. Then A-Z and a-z are
replaced.

  Medium       The letters are read from the drawing, 'Legible Sans.svg'.
  Other        Letters that are untouched copies of a source font are taken from
  weights      that same source font at the new weight. The letters reshaped by
               hand in the drawing (f, i, l, r, t) are rebuilt by repeating
               the same edits on the new weight: see EDITS below.

Spacing (the gap either side of each letter) is copied from the source fonts,
except for the letters listed in SPACING, which are set by hand.

Kerning (the extra nudge between particular pairs of letters) is Roboto's,
except for the pairs listed in KERNING: see fix_kerning below.

Accented letters are not in the drawing. Roboto builds each one from the plain
letter plus an accent, so they pick up the new letters by themselves; the
build then moves each accent to suit: see fix_accents below. Letters with a
stroke, hook or horn (ł, đ, ą, ư ...) are single shapes in Roboto, so they are
rebuilt on the new letters first: see fix_stroke_letters below.

Stand-alone accents (ones typed on their own and stacked onto any letter) are
added from Roboto's accent shapes: see add_combining_marks below.
"""
import base64
import math
import os
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen, TTGlyphPointPen
from fontTools.otlLib import builder as otl
from fontTools.svgLib.path import parse_path
from fontTools.ttLib.tables import otTables
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
SVG = os.path.join(HERE, "Legible Sans.svg")
FONTS = os.path.join(HERE, "sources")  # the Roboto fonts the shapes come from
FAMILY = "Legible Sans"
VERSION = "1.100"  # flake.nix holds this number too: raise both together
URL = "https://github.com/its-coughfee/legible-sans"
COPYRIGHT = (
    "Copyright 2026 The Legible Sans Project Authors (" + URL + "). "
    "Copyright 2011 The Roboto Project Authors (https://github.com/googlefonts/roboto-classic). "
    "Copyright 2015 The Roboto Mono Project Authors (https://github.com/googlefonts/robotomono)."
)

# The weights to build. Medium is the one drawn in the SVG; it must stay first.
WEIGHTS = {"Medium": 500, "Thin": 100, "ExtraLight": 200, "Light": 300,
           "Regular": 400, "SemiBold": 600, "Bold": 700}

# Hand-set spacing at Medium weight, in font units. For scale: a capital letter
# is 1456 units tall, and the stem of a Medium lowercase l is about 240 thick.
# Each entry is  letter: (gap on the left, gap on the right).
# Bigger number = more space on that side. Change, save, run build.py again.
# Other weights scale these the same way Roboto's own spacing changes by weight.
#
# EXTRA is added to every letter on top of everything else, half on each side.
# It is the "loosen or tighten the whole font" dial. 0 = the source fonts' spacing.
EXTRA = 40

# WORD_GAP is added to the gap between words (the space character), which is
# about 508 in Roboto. Looser letters need a wider gap between words to match,
# or the words start to run together. 0 = Roboto's own gap.
WORD_GAP = 120

SPACING = {
    "I": (95, 95),
    "i": (85, 85),
    "j": (-25, 120),
    "l": (85, 85),
    "t": (25, 70),
    "r": (120, 30),
    "f": (50, -35),
}

# Kerning: the extra nudge between two particular letters when they sit side by
# side, in font units. Minus = closer together, plus = further apart, 0 = no
# nudge. Every other pair keeps Roboto's own kerning.
#
# These are here because Roboto's values were set for its own r, t and f, whose
# arms reach further right than the ones in this font. Roboto pushed "rt" apart
# so the arms wouldn't touch (no longer needed), and tucked round letters in
# under the arm of r and f (now needs a bigger tuck to close the same gap).
# The comment after each line is Roboto's value at Medium weight.
# Accented versions of these letters (ŕ, é ...) get the same nudge.
KERNING = {
    "rt": 40,    # +50
    "Pt": 40,    # +14
    "ra": -55,   # -36
    "rc": -35,   # -19
    "rd": -35,   # -19
    "re": -35,   # -19
    "rg": -35,   # -19
    "ro": -40,   # -26
    "rq": -35,   # -19
    "fc": -60,   # -24
    "fd": -60,   # -24
    "fe": -60,   # -24
    "fg": -60,   # -24
    "fq": -60,   # -24
    "fo": -35,   # 0, so "fo" stays a touch looser than "fe", as in Roboto
    "to": -45,   # -24
    # The bars of t and f face each other here, with the stems far apart behind
    # them, so the pair reads as a gap. Roboto has no nudge for these.
    "tt": -50,
    "ff": 15,
    "tf": -50,
    "ft": 40,
    # The foot of i and l sticks out to the right at the bottom, while the bar
    # of t and f, the top of j, and the arms of v, w and y stick out to the left
    # at the top. Spaced from those outermost points, the two letters pass each
    # other at different heights and the stems end up far apart. Same again for
    # a letter with a high arm before l. Roboto has no nudge for any of these.
    "ij": -200,
    "lj": -175,
    "it": -100,
    "if": -125,
    "lt": -75,
    "iv": -100,
    "lf": -100,
    "iy": -95,
    "iw": -80,
    "lw": -80,
    "lv": -75,
    "ly": -70,
    "rl": -95,
    "vl": -90,
    "wl": -85,
    "yl": -80,
    # Capital I has the same foot. Gentler than for i: tighter looked cramped.
    "Ij": -160,
    "It": -70,
    "Iv": -90,
    "Iy": -90,
    "If": -80,
    "Iw": -50,
    # f reaches right at the top and j reaches left at the bottom, so both
    # come close to a bracket beside them. These hold the bracket off.
    "f)": 85,
    "f]": 83,
    "f}": 84,
    "fħ": 65,
    "(j": 65,
    "[j": 65,
    "{j": 65,
}

# Where the baseline sits in the drawing for the letters that were reshaped by
# hand, since they no longer match a source font exactly. ("bottom", n): the
# lowest point of the shape is n units above the baseline. ("top", n): the
# highest point is n above.
BASELINE = {
    "f": ("bottom", 0),
    "i": ("bottom", 0),
    "l": ("bottom", 0),
    "r": ("bottom", 0),
    "t": ("top", 1346),
}

# The hand edits, written down so they can be repeated at other weights.
# These were measured by comparing the Medium drawing with Roboto Mono Medium.
# Each entry is (which outline points move, which point they move towards,
# how much of the original distance is kept). So 0.80 means "this bar or hook
# keeps 80% of its length". Points are numbered in Roboto Mono's outline order.
EDITS = {
    # top bar, foot left, foot right
    "i": [((0, 1), 2, 265 / 333), ((4, 5), 3, 265 / 333), ((6, 7), 8, 249 / 318)],
    "l": [((0, 1), 2, 240 / 342), ((4, 5), 3, 240 / 342), ((6, 7), 8, 225 / 328)],
    # the arm
    "r": [((0, 1, 14, 15, 16, 17, 18, 19, 20, 21), 13, 337 / 405)],
    # crossbar right side, then the tail
    "t": [((33, 34), 32, 339 / 407), (tuple(range(14, 25)), 25, 209 / 255)],
    # crossbar right side, crossbar left side, then the hook
    "f": [((3, 4), 2, 333 / 401), ((30, 31), 32, 256 / 290), (tuple(range(11, 24)), 6, 0.871)],
}
I_DOT_SHIFT = (-2.5, 3)  # i: Roboto's round dot, placed this far from centred on the stem

# SVG shapes whose label doesn't say which single letter they are.
LABEL_FIX = {"text11": "f"}

# True = the zero has a stripe through it, so it can't be mistaken for a capital O.
# False = Roboto's plain zero.
SLASHED_ZERO = True

UPM = 2048
# Line height: how far a line reaches above and below the baseline. Together
# they make 2458 units, 1.2 times the font size, matching Roboto on Windows.
LINE_TOP, LINE_BOTTOM = 1946, 512
SCALE = UPM / 31.75  # the SVG text was set at 31.75 units per em
SVGNS = "{http://www.w3.org/2000/svg}"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


# ---------------------------------------------------------------- the drawing

def bounds(contours):
    if contours and isinstance(contours[0], tuple):
        contours = [contours]
    bp = BoundsPen(None)
    for c in contours:
        for op, args in c:
            getattr(bp, op)(*args)
    return bp.bounds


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


# ------------------------------------------------------------ source fonts

class Sources:
    """The three source fonts at one weight."""

    def __init__(self, weight):
        self.fonts = {
            "Roboto": TTFont(os.path.join(FONTS, f"Roboto-{weight}.ttf")),
            "SemiCondensed": TTFont(os.path.join(FONTS, f"Roboto_SemiCondensed-{weight}.ttf")),
            "Mono": TTFont(os.path.join(FONTS, f"RobotoMono-{weight}.ttf")),
        }

    def info(self, key, ch):
        f = self.fonts[key]
        name = f.getBestCmap()[ord(ch)]
        g = f["glyf"][name]
        adv = f["hmtx"][name][0]
        return dict(xmin=g.xMin, ymin=g.yMin, xmax=g.xMax, ymax=g.yMax,
                    lsb=g.xMin, rsb=adv - g.xMax)

    def contours(self, key, ch):
        """A letter's outline as [[(x, y, on_curve), ...], ...]."""
        f = self.fonts[key]
        return contours_of(f, f.getBestCmap()[ord(ch)])

    def advance(self, key, ch):
        f = self.fonts[key]
        return f["hmtx"][f.getBestCmap()[ord(ch)]][0]


def contours_of(font, name):
    """A glyph's outline as [[(x, y, on_curve), ...], ...]."""
    g = font["glyf"][name]
    coords, ends, flags = g.getCoordinates(font["glyf"])
    out, start = [], 0
    for end in ends:
        out.append([(coords[i][0], coords[i][1], bool(flags[i] & 1))
                    for i in range(start, end + 1)])
        start = end + 1
    return out


def identify(svg_contours, src, ch):
    """Which source font is this drawn letter an untouched copy of? None if reshaped."""
    x0, y0, x1, y1 = bounds(svg_contours)
    drawn = set()
    for c in svg_contours:
        for op, args in c:
            for x, y in args:
                drawn.add((round((x - x0) * SCALE), round((y1 - y) * SCALE)))
    best, best_score = None, 0.9
    for key in ("Roboto", "SemiCondensed", "Mono"):
        i = src.info(key, ch)
        pts = [(x - i["xmin"], y - i["ymin"]) for c in src.contours(key, ch) for x, y, _ in c]
        hits = sum(any((x + dx, y + dy) in drawn for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                   for x, y in pts)
        score = hits / len(pts)
        if score > best_score:
            best, best_score = key, score
    return best


def reshape(src, ch):
    """Rebuilds a hand-reshaped letter at this weight by repeating the edits."""
    contours = src.contours("Mono", ch)
    pts = [list(p) for c in contours for p in c]
    for moving, anchor, keep in EDITS[ch]:
        ax = pts[anchor][0]
        for i in moving:
            pts[i][0] = ax + (pts[i][0] - ax) * keep
    out, n = [], 0
    for c in contours:
        out.append([tuple(p) for p in pts[n:n + len(c)]])
        n += len(c)
    if ch == "i":
        stem = out[0]
        stem_mid = (min(p[0] for p in stem[2:4]) + max(p[0] for p in stem[8:10])) / 2
        dot = src.contours("Roboto", "i")[1]
        dot_mid = (min(p[0] for p in dot) + max(p[0] for p in dot)) / 2
        dx, dy = stem_mid - dot_mid + I_DOT_SHIFT[0], I_DOT_SHIFT[1]
        out = [stem, [(x + dx, y + dy, on) for x, y, on in dot]]
    return out


def fix_direction(glyph):
    """Makes every outline run the way TrueType expects: the outside of a shape
    clockwise, a hole inside it (like the middle of an o) the other way round.
    Roboto Mono's outlines run backwards, so letters taken from it need this."""
    coords, flags = glyph.coordinates, glyph.flags
    spans, start = [], 0
    for end in glyph.endPtsOfContours:
        spans.append((start, end + 1))
        start = end + 1
    polys = [[coords[i] for i in range(a, b)] for a, b in spans]

    def area(p):  # positive = anticlockwise
        return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1]
                   for i in range(len(p))) / 2

    def box(p):
        return (min(x for x, _ in p), min(y for _, y in p),
                max(x for x, _ in p), max(y for _, y in p))

    def apart(p, q):  # two outlines that don't touch or sit inside each other
        a, b = box(p), box(q)
        return a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1]

    # The biggest outline is always an outside edge. If it runs backwards the
    # whole letter does, so everything in it is turned round together. A part
    # standing on its own (the dot of an i) is judged by itself.
    areas = [area(p) for p in polys]
    whole_backwards = max(areas, key=abs) > 0
    for n, (a, b) in enumerate(spans):
        alone = all(apart(polys[n], other) for m, other in enumerate(polys) if m != n)
        if areas[n] > 0 if alone else whole_backwards:
            # reverse this outline, keeping its first point first
            order = [a] + list(range(b - 1, a, -1))
            pts = [coords[i] for i in order]
            fl = [flags[i] for i in order]
            for k, i in enumerate(range(a, b)):
                coords[i] = pts[k]
                flags[i] = fl[k]


def glyph_from_points(contours, dx):
    pen = TTGlyphPointPen(None)
    for c in contours:
        pen.beginPath()
        for x, y, on in c:
            pen.addPoint((round(x + dx), round(y)), "line" if on else None)
        pen.endPath()
    return pen.glyph()


# ------------------------------------------------------------ accented letters

def outline_points(font, name):
    """Every outline point of a glyph, with any parts it is built from in place."""
    return [tuple(p) for p in font["glyf"][name].getCoordinates(font["glyf"])[0]]


def x_range(points, low, high):
    """Leftmost and rightmost point between two heights, or None if there are none."""
    xs = [x for x, y in points if low <= y <= high]
    return (min(xs), max(xs)) if xs else None


def stem_at(glyph, height):
    """Left and right edge of a simple letter's outline at one height."""
    coords, xs, start = glyph.coordinates, [], 0
    for end in glyph.endPtsOfContours:
        ring = [coords[i] for i in range(start, end + 1)]
        for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
            if (y1 < height) != (y2 < height):
                xs.append(x1 + (x2 - x1) * (height - y1) / (y2 - y1))
        start = end + 1
    return min(xs), max(xs)


def without_dot(glyph):
    """A copy of i or j with the dot taken off, and where the middle of the dot was."""
    spans, start = [], 0
    for end in glyph.endPtsOfContours:
        spans.append((start, end + 1))
        start = end + 1
    if len(spans) < 2:
        raise SystemExit("Expected a letter with a separate dot")
    coords, flags = glyph.coordinates, glyph.flags
    dot = max(spans, key=lambda s: min(coords[i][1] for i in range(*s)))
    dot_xs = [coords[i][0] for i in range(*dot)]
    pen = TTGlyphPointPen(None)
    for span in spans:
        if span == dot:
            continue
        pen.beginPath()
        for i in range(*span):
            pen.addPoint(coords[i], "line" if flags[i] & 1 else None)
        pen.endPath()
    return pen.glyph(), (min(dot_xs) + max(dot_xs)) / 2


def fix_accents(font, old, medium, moves=None):
    """Roboto builds each accented letter as "the plain letter, plus an accent
    placed at a fixed spot", and gives it a fixed width. Those spots and widths
    were right for Roboto's letters. This moves every accent to follow the new
    letter and gives each accented letter the width of its new plain letter.
    The same goes for the Greek and Cyrillic letters Roboto builds from Latin
    ones. `old` is the untouched Roboto font, for comparison.

    Whether an accent counts as above, below or beside its letter is read from
    `medium`, the untouched Roboto Medium, so every weight treats it the same.
    Read from a thin weight, the slanted accent of í misses the narrow stem and
    looks as if it sits beside the letter.

    If `moves` is a dictionary it is filled in with how far an accent has to
    move on each changed letter: {glyph: (above sideways, above upwards,
    below sideways, below upwards)}."""
    glyf, hmtx = font["glyf"], font["hmtx"]
    old_glyf, old_hmtx = old["glyf"], old["hmtx"]

    # Accented i and j sit on a dotless letter. Make those from the new i and j.
    cmap = font.getBestCmap()
    dot_middle = {}
    for letter, dotless in (("i", 0x131), ("j", 0x237)):
        if dotless in cmap:
            plain = cmap[ord(letter)]
            glyph, dot_middle[cmap[dotless]] = without_dot(glyf[plain])
            glyph.recalcBounds(glyf)
            glyf[cmap[dotless]] = glyph
            hmtx[cmap[dotless]] = (hmtx[plain][0], glyph.xMin)

    changed = {name for name in font.getGlyphOrder()
               if not old_glyf[name].isComposite()
               and (old_hmtx[name][0] != hmtx[name][0]
                    or outline_points(old, name) != outline_points(font, name))}

    def top_middle(points, name=None, is_new=False):
        ys = [y for _, y in points]
        height = max(ys) - min(ys)
        if is_new and name in dot_middle:  # where the dot was
            return dot_middle[name]
        if is_new and name == cmap.get(ord("l")):  # the stem, not the bar beside it
            a, b = stem_at(glyf[name], min(ys) + height / 2)
        else:
            a, b = x_range(points, max(ys) - 0.1 * height, max(ys))
        return (a + b) / 2

    def bottom_middle(points):
        ys = [y for _, y in points]
        a, b = x_range(points, min(ys), min(ys) + 0.1 * (max(ys) - min(ys)))
        return (a + b) / 2

    if moves is not None:
        for name in changed:
            was, now = outline_points(old, name), outline_points(font, name)
            if was and now:
                moves[name] = (top_middle(now, name, True) - top_middle(was),
                               max(y for _, y in now) - max(y for _, y in was),
                               bottom_middle(now) - bottom_middle(was),
                               min(y for _, y in now) - min(y for _, y in was))

    def side(name, n):
        """Where part n of a glyph sits against the first part, in Medium."""
        parts = medium["glyf"][name].components
        base, own = outline_points(medium, parts[0].glyphName), outline_points(medium, parts[n].glyphName)
        xs, ys = [x for x, _ in base], [y for _, y in base]
        near = 0.12 * (max(ys) - min(ys))
        middle = (min(x for x, _ in own) + max(x for x, _ in own)) / 2 + parts[n].x
        # 30 units of slack: the double grave on i is 22 past the stem and still
        # belongs above it; the caron of ť, 38 past, really is beside.
        if min(xs) - 30 <= middle <= max(xs) + 30:
            if min(y for _, y in own) + parts[n].y >= max(ys) - near:
                return "above"
            if max(y for _, y in own) + parts[n].y <= min(ys) + near:
                return "below"
        return "beside"

    skipped = []
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if not glyph.isComposite():
            continue
        parts = glyph.components
        if not any(p.glyphName in changed for p in parts):
            continue
        base = parts[0].glyphName
        if base not in changed:
            skipped.append(name)
            continue
        was, now = outline_points(old, base), outline_points(font, base)
        was_y0, was_y1 = min(y for _, y in was), max(y for _, y in was)
        now_y0, now_y1 = min(y for _, y in now), max(y for _, y in now)
        was_x0, was_x1 = min(x for x, _ in was), max(x for x, _ in was)
        height = was_y1 - was_y0
        end_was = parts[0].x + old_hmtx[base][0]  # where the next letter would start
        end_now = parts[0].x + hmtx[base][0]
        for n, part in enumerate(parts[1:], 1):
            own = outline_points(old, part.glyphName)
            if not own:
                continue
            xs = [x + part.x for x, _ in own]
            low = min(y for _, y in own) + part.y
            high = max(y for _, y in own) + part.y
            middle = (min(xs) + max(xs)) / 2
            if part.x == end_was and old_hmtx[part.glyphName][0] > 0 and min(xs) > was_x1 - 5:
                # a second letter following the first, as in the Dutch "ij"
                part.x = end_now
                end_was += old_hmtx[part.glyphName][0]
                end_now += hmtx[part.glyphName][0]
                continue
            where = side(name, n)
            if where == "above":
                dx = top_middle(now, base, True) - top_middle(was)
                dy = now_y1 - was_y1
            elif where == "below":
                dx = bottom_middle(now) - bottom_middle(was)
                dy = now_y0 - was_y0
            else:  # a mark beside the letter: keep its distance from that edge
                dy = now_y1 - was_y1 if low > was_y0 + height / 2 else 0
                a = x_range(was, low - 60, high + 60) or (was_x0, was_x1)
                b = x_range(now, low + dy - 60, high + dy + 60) or (
                    min(x for x, _ in now), max(x for x, _ in now))
                dx = b[1] - a[1] if middle >= (a[0] + a[1]) / 2 else b[0] - a[0]
            part.x += round(dx)
            part.y += round(dy)
        glyph.recalcBounds(glyf)
        hmtx[name] = (round(end_now + old_hmtx[name][0] - end_was), glyph.xMin)
    return skipped


# ------------------------------------------- letters with a stroke, hook or horn

# Each of these is a plain letter with a stroke through it, a hook under it or a
# horn on it. Roboto draws each one as a single shape, not as "letter plus
# accent", so they don't pick up the new letters by themselves.
STROKE_LETTERS = {
    "Ø": "O", "ø": "o", "Đ": "D", "Ð": "D", "đ": "d", "Ħ": "H", "ħ": "h",
    "Ł": "L", "ł": "l", "Ŧ": "T", "ŧ": "t",
    "Ą": "A", "ą": "a", "Ę": "E", "ę": "e", "Ų": "U", "ų": "u",
    "Ơ": "O", "ơ": "o", "Ư": "U", "ư": "u",
}


def edges_at(contours, height):
    """Every place an outline crosses one height, left to right."""
    xs = []
    for ring in contours:
        for (x1, y1, _), (x2, y2, _) in zip(ring, ring[1:] + ring[:1]):
            if (y1 < height) != (y2 < height):
                xs.append(x1 + (x2 - x1) * (height - y1) / (y2 - y1))
    return sorted(xs)


def same_shape(a, b):
    """Are two outlines the same, give or take a few units and a sideways move?"""
    if len(a) != len(b):
        return False
    ax, bx = min(p[0] for p in a), min(p[0] for p in b)
    return all(abs((p[0] - ax) - (q[0] - bx)) <= 3 and abs(p[1] - q[1]) <= 3
               for p, q in zip(a, b))


def fix_stroke_letters(font, src, recipe):
    """Rebuilds the letters in STROKE_LETTERS on the new plain letters.

    Where the plain letter is an untouched copy of Roboto or Roboto
    Semi-Condensed, the stroke letter is copied from that same font.

    Otherwise (the plain letter is from Roboto Mono, or reshaped) the stroke
    is lifted out of Roboto's version and laid over the new plain letter,
    keeping how far it sticks out past the letter's stem on each side.

    Returns the letters it couldn't do, which stay as Roboto drew them."""
    glyf, hmtx, cmap = font["glyf"], font["hmtx"], font.getBestCmap()
    skipped = []
    for ch, plain in STROKE_LETTERS.items():
        if ord(ch) not in cmap or plain not in recipe:
            continue
        name, base = cmap[ord(ch)], cmap[ord(plain)]
        base_xs = [p[0] for c in contours_of(font, base) for p in c]
        base_x0, base_x1, base_adv = min(base_xs), max(base_xs), hmtx[base][0]
        key = recipe[plain]

        if key in ("Roboto", "SemiCondensed") and ord(ch) in src.fonts[key].getBestCmap():
            glyph = glyph_from_points(src.contours(key, ch), base_x0 - src.info(key, plain)["xmin"])
            adv = src.advance(key, ch) + base_adv - src.advance(key, plain)
        else:
            old_plain, old = src.contours("Roboto", plain), src.contours("Roboto", ch)
            strokes = [c for c in old if not any(same_shape(c, p) for p in old_plain)]
            kept = [c for c in old if c not in strokes]
            if not strokes or len(kept) != len(old_plain):
                skipped.append(ch)
                continue
            old_x0 = min(p[0] for c in old_plain for p in c)
            old_x1 = max(p[0] for c in old_plain for p in c)
            # how far Roboto moved the plain letter to make room for the stroke
            off = min(p[0] for c in kept for p in c) - old_x0
            now = contours_of(font, base)
            taller = (max(p[1] for c in now for p in c)
                      / max(p[1] for c in old_plain for p in c))
            added = []
            for stroke in strokes:
                ys = [p[1] for p in stroke]
                middle = (min(ys) + max(ys)) / 2
                dy = round(middle * (taller - 1))
                left, right = min(p[0] for p in stroke), max(p[0] for p in stroke)
                was = [x + off for x in edges_at(old_plain, middle)]
                new = edges_at(now, middle + dy)
                if len(was) < 2 or len(new) < 2:
                    break
                new_left = new[0] + left - was[0]
                if right > was[-1]:  # sticks out past the letter's right edge
                    new_right = new[-1] + right - was[-1]
                else:                # ends inside the letter: measure from the first stem
                    new_right = new[1] + right - was[1]
                stretch = (new_right - new_left) / (right - left)
                added.append([(new_left + (x - left) * stretch, y + dy, on) for x, y, on in stroke])
            if len(added) != len(strokes):
                skipped.append(ch)
                continue
            # Roboto widens the letter to make room for the stroke. Do the same,
            # in proportion to how far the stroke sticks out of the new letter.
            xs = [p[0] for c in added for p in c]
            old_xs = [p[0] for c in strokes for p in c]
            out_l, out_r = max(0, base_x0 - min(xs)), max(0, max(xs) - base_x1)
            old_out_l = max(0, old_x0 + off - min(old_xs))
            old_out_r = max(0, max(old_xs) - old_x1 - off)
            room_r = src.advance("Roboto", ch) - src.advance("Roboto", plain) - off
            shift = round(off * out_l / old_out_l) if old_out_l else 0
            more = round(room_r * out_r / old_out_r) if old_out_r else 0
            glyph = glyph_from_points(now + added, shift)
            adv = base_adv + shift + more
        glyph.recalcBounds(glyf)
        glyf[name] = glyph
        hmtx[name] = (adv, glyph.xMin)
    return skipped


# -------------------------------------------------------------------- kerning

def pair_kern(lookup, a, b):
    """The nudge one of Roboto's kerning lists gives to a pair of glyphs."""
    for sub in lookup.SubTable:
        firsts = sub.Coverage.glyphs
        if a not in firsts:
            continue
        if sub.Format == 1:  # a list of particular pairs
            for record in sub.PairSet[firsts.index(a)].PairValueRecord:
                if record.SecondGlyph == b:
                    return getattr(record.Value1, "XAdvance", 0) or 0
        else:                # a grid of groups of similar letters
            value = (sub.Class1Record[sub.ClassDef1.classDefs.get(a, 0)]
                     .Class2Record[sub.ClassDef2.classDefs.get(b, 0)].Value1)
            return getattr(value, "XAdvance", 0) or 0
    return 0


def fix_kerning(font):
    """Applies KERNING. Roboto keeps most kerning as groups of similar letters,
    and a group can hold letters this font hasn't changed. So the new values go
    in as a short list of particular pairs placed ahead of Roboto's lists, which
    apps read first; everything else is left exactly as Roboto has it."""
    glyf, cmap = font["glyf"], font.getBestCmap()
    gpos = font["GPOS"].table
    lookups = [gpos.LookupList.Lookup[i]
               for fr in gpos.FeatureList.FeatureRecord if fr.FeatureTag == "kern"
               for i in sorted(fr.Feature.LookupListIndex)]
    if any(lookup.LookupType != 2 for lookup in lookups):
        raise SystemExit("Roboto's kerning is stored in a way fix_kerning doesn't handle")

    accented = {}  # plain letter -> the accented letters built on it
    for name in font.getGlyphOrder():
        if glyf[name].isComposite():
            accented.setdefault(glyf[name].components[0].glyphName, []).append(name)
    # í, ï, ĵ ... are built on the dotless i and j, so count them under i and j
    for plain, dotless in (("i", 0x131), ("j", 0x237)):
        if dotless in cmap:
            accented.setdefault(cmap[ord(plain)], []).extend(
                [cmap[dotless]] + accented.get(cmap[dotless], []))

    new = {}  # which of Roboto's lists -> {(first glyph, second glyph): value}
    for pair, value in KERNING.items():
        a, b = cmap[ord(pair[0])], cmap[ord(pair[1])]
        was = [pair_kern(lookup, a, b) for lookup in lookups]
        n = next((i for i, v in enumerate(was) if v), 0)
        for first in [a] + accented.get(a, []):
            for second in [b] + accented.get(b, []):
                # only where Roboto kerns the accented pair the same as the plain one
                if [pair_kern(lookup, first, second) for lookup in lookups] == was:
                    new.setdefault(n, {})[(first, second)] = value - (sum(was) - was[n])
    for n, pairs in new.items():
        records = {p: (otl.buildValue({"XAdvance": v}), None) for p, v in pairs.items()}
        sub = otl.buildPairPosGlyphsSubtable(records, font.getReverseGlyphMap(), 4, 0)
        lookups[n].SubTable.insert(0, sub)
        lookups[n].SubTableCount = len(lookups[n].SubTable)


# -------------------------------------------------------- stand-alone accents

# Accents that can be typed on their own and land on whatever letter comes
# before them. Roboto has a few (grave, acute, tilde, hook, dot below); Google
# Fonts asks for these as well. Each is copied from one of Roboto's ready-made
# accented letters: the letter named here says which accent, and how high or low
# it sits. None = the hook under ą, which has no single place it attaches.
COMBINING = {
    0x0302: "ê", 0x0304: "ā", 0x0306: "ă", 0x0307: "ż", 0x0308: "ä", 0x030A: "å",
    0x030B: "ő", 0x030C: "ě", 0x0312: "ģ", 0x0326: "ș", 0x0327: "ç", 0x0328: None,
}
MARK_X = -550  # where a stand-alone accent is drawn: this far left of the next letter


def add_combining_marks(font, old, moves):
    """Adds the stand-alone accents in COMBINING, and tells apps where on each
    letter they attach. `moves` comes from fix_accents: Roboto's attachment
    points were set for its own letters, so they are moved the same way first."""
    glyf, hmtx, cmap = font["glyf"], font["hmtx"], font.getBestCmap()
    old_glyf, old_cmap = old["glyf"], old.getBestCmap()
    gpos, gdef = font["GPOS"].table, font["GDEF"].table

    def lookups(tag):
        return [gpos.LookupList.Lookup[i] for fr in gpos.FeatureList.FeatureRecord
                if fr.FeatureTag == tag for i in fr.Feature.LookupListIndex]

    def anchor(x, y):
        a = otTables.Anchor()
        a.Format, a.XCoordinate, a.YCoordinate = 1, round(x), round(y)
        return a

    # 1. Move the attachment points on every letter that changed.
    for lookup in lookups("mark"):
        for sub in lookup.SubTable:
            for name, record in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
                g = old_glyf[name]
                plain = g.components[0].glyphName if g.isComposite() else name
                if plain not in moves or not hasattr(g, "yMax"):
                    continue
                top_dx, top_dy, bottom_dx, bottom_dy = moves[plain]
                for a in record.BaseAnchor:
                    if a is None:
                        continue
                    above = a.YCoordinate > (g.yMin + g.yMax) / 2
                    a.XCoordinate += round(top_dx if above else bottom_dx)
                    a.YCoordinate += round(top_dy if above else bottom_dy)

    # 2. Make the new accents.
    added = {}  # glyph name -> ("above" / "below" / None, its top, its bottom)
    order = font.getGlyphOrder()
    for code, sample in COMBINING.items():
        if code in cmap:
            continue
        if sample is None:
            accent, lift = old_cmap[0x2DB], 0
        else:
            part = old_glyf[old_cmap[ord(sample)]].components[1]
            accent, lift = part.glyphName, part.y
        shape = old_glyf[accent]
        pen = TTGlyphPen(font.getGlyphSet())
        pen.addComponent(accent, (1, 0, 0, 1, round(MARK_X - (shape.xMin + shape.xMax) / 2), lift))
        glyph = pen.glyph()
        name = "uni%04X" % code
        order.append(name)
        font.setGlyphOrder(order)
        glyf[name] = glyph
        glyph.recalcBounds(glyf)
        hmtx[name] = (0, glyph.xMin)
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[code] = name
        gdef.GlyphClassDef.classDefs[name] = 3  # "this is an accent"
        if sample is None:
            kind = None
        else:
            kind = "above" if glyph.yMin > 500 else "below"
        added[name] = (kind, glyph.yMax, glyph.yMin)

    # Roboto's two Cyrillic number signs wrap around the letter before them and
    # take up no width, but Roboto never labelled them as accents.
    for code in (0x488, 0x489):
        gdef.GlyphClassDef.classDefs[cmap[code]] = 3

    # 3. Tell apps where each new accent attaches, and how accents stack.
    for tag in ("mark", "mkmk"):
        for lookup in lookups(tag):
            for sub in lookup.SubTable:
                coverage = sub.MarkCoverage if tag == "mark" else sub.Mark1Coverage
                array = sub.MarkArray if tag == "mark" else sub.Mark1Array
                like = array.MarkRecord[0]
                kind = "above" if like.MarkAnchor.YCoordinate > 500 else "below"
                names = [n for n, v in added.items() if v[0] == kind]
                for name in names:
                    record = otTables.MarkRecord()
                    record.Class = like.Class
                    record.MarkAnchor = anchor(MARK_X, like.MarkAnchor.YCoordinate)
                    coverage.glyphs.append(name)
                    array.MarkRecord.append(record)
                array.MarkCount = len(array.MarkRecord)
                if tag == "mkmk":
                    for name in names:
                        _, top, bottom = added[name]
                        record = otTables.Mark2Record()
                        record.Mark2Anchor = [anchor(MARK_X, top + 116 if kind == "above" else bottom + 99)]
                        sub.Mark2Coverage.glyphs.append(name)
                        sub.Mark2Array.Mark2Record.append(record)
                    sub.Mark2Array.Mark2Count = len(sub.Mark2Array.Mark2Record)
                    if lookup.LookupFlag & 0x10:  # only looks at a named set of accents
                        gdef.MarkGlyphSetsDef.Coverage[lookup.MarkFilteringSet].glyphs.extend(names)

    # 4. An i or j loses its dot when an accent lands on it. Roboto has a rule
    # for that which swaps in spare dotless letters; add the new accents to the
    # rule, and rebuild the spare letters from the new i and j.
    gsub = font["GSUB"].table
    dotless = {cmap[ord("i")]: cmap.get(0x131), cmap[ord("j")]: cmap.get(0x237)}
    above = [n for n, v in added.items() if v[0] == "above"]
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag != "ccmp":
            continue
        for index in fr.Feature.LookupListIndex:
            lookup = gsub.LookupList.Lookup[index]
            for sub in lookup.SubTable if lookup.LookupType == 6 else []:
                if sub.Format != 2 or not sub.LookAheadClassDef:
                    continue
                look = sub.LookAheadClassDef.classDefs
                if "gravecomb" not in look:
                    continue
                for name in above:
                    look[name] = look["gravecomb"]
                swaps = {r.LookupListIndex for rules in sub.ChainSubClassSet if rules
                         for rule in rules.ChainSubClassRule for r in rule.SubstLookupRecord}
                for n in swaps:
                    for single in gsub.LookupList.Lookup[n].SubTable:
                        for dotted, spare in getattr(single, "mapping", {}).items():
                            g = glyf[dotted]
                            if dotless.get(dotted):
                                parts = [(dotless[dotted], 0, 0)]
                            elif g.isComposite() and dotless.get(g.components[0].glyphName):
                                parts = [(dotless[c.glyphName] if k == 0 else c.glyphName, c.x, c.y)
                                         for k, c in enumerate(g.components)]
                            else:
                                continue
                            pen = TTGlyphPen(font.getGlyphSet())
                            for part, x, y in parts:
                                pen.addComponent(part, (1, 0, 0, 1, x, y))
                            glyph = pen.glyph()
                            glyf[spare] = glyph
                            glyph.recalcBounds(glyf)
                            hmtx[spare] = (hmtx[dotted][0], glyph.xMin)
    return sorted(added)


# ------------------------------------------------- letters Roboto doesn't have

# Letters and marks that Roboto leaves out, each put together from shapes the
# font already has. They are here so more languages can be written in full.
#
# A letter that is the same shape as another:  new letter: the one it copies.
SAME_SHAPE = {
    0x051C: "W", 0x051D: "w",  # Ԝ ԝ  Cyrillic We (Northern Yukaghir, Kurdish)
    0x02EE: "”",          # ˮ    double apostrophe (Enets, Nenets)
    0x01B7: "Ӡ", 0x0292: "ӡ",  # Ʒ ʒ  Ezh (Skolt Sami), the shape of Abkhazian Dze
}
# A letter that is another one facing the other way:  new letter: the one it mirrors.
MIRRORED = {0x0186: "C", 0x0254: "c"}  # Ɔ ɔ  Open O (Akan, Ewe, Lingala, Bambara)
# A letter with a level bar through the middle of its stem:  new letter: the plain one.
BARRED = {0x0197: "I", 0x0268: "i"}    # Ɨ ɨ  I with stroke
BAR_WIDTH = 0.6  # the bar's length, as a share of the foot's; it is as thick as a hyphen
# The glottal stop: a question mark with a stem where the dot was. ʔ and Ɂ are
# as tall as a capital; ɂ is as tall as a small letter (True).
GLOTTAL_STOP = {0x0294: False, 0x0241: False, 0x0242: True}
GLOTTAL_STEM = 0.3  # the small one's stem, as a share of a small letter's height
# A letter with a square tail under its right-hand stem, like the one Roboto
# puts on Ң and ң:  new letter: the plain letter it is built on.
TAIL_LETTERS = {
    0x0524: "П", 0x0525: "п",  # Ԥ ԥ  Pe with tail (Abkhazian)
    0x052E: "Л", 0x052F: "л",  # Ԯ ԯ  El with tail (Khanty, Itelmen)
}
# A letter whose left-hand stem ends in a hook, made by moving the hook of
# Roboto's Ӈ and ӈ from the right-hand stem to the left-hand one.
LEFT_HOOK_LETTERS = {0x0528: "Ӈ", 0x0529: "ӈ"}  # Ԩ ԩ  En with left hook (Orok)
HOOK_REACH = -30  # how far left of the letter's own space the hook tip may reach
# ὅ  Greek small omicron with a rough breathing and an acute. Roboto has the
# capital, Ὅ, and no other Greek letter with a breathing, so this is its partner.
ROUGH_ACUTE_O = {0x1F45: 0x1F4D}  # new small letter: the capital whose accents it takes
HORN = 0x031B     # the Vietnamese horn of ơ and ư, as a stand-alone accent
CAP = 1456        # the height of a capital letter

# Ᲊ ᲊ  Tje (Khanty), built from the hard sign.
TJE = {0x1C89: "Ъ", 0x1C8A: "ъ"}

# The letters below are for Church Slavic.
# Ꙁ ꙁ  Zemlya and Ꙃ ꙃ Dzelo:  new letter: (the Z it is built on, has a bar?)
ZEMLYA = {0xA640: ("Z", False), 0xA641: ("z", False),
          0xA642: ("Z", True), 0xA643: ("z", True)}
WAVE_WIDTH = 0.95     # the wave under the Z, as a share of the Z's bottom bar
# The next three are in thicknesses of the Z's bottom bar.
WAVE_LINE = 0.9       # how thick the wave's line is
WAVE_DIP = 1.1        # how far the wave swings either side of its slope
WAVE_FALL = 2.6      # how much lower its left end is than its right; much more
                      # and the wave goes deeper than apps leave room for (about 550)
DZELO_BAR_INSET = 0.1  # the bar stops this share of the letter's width short of each side
# Ꙋ ꙋ  Monograph Uk:  new letter: (round letter for the bowl, letter whose
# sloping stroke the arms copy, bowl height, width of the bowl's hole), the
# last two as shares of the font's 2048-unit square.
UK = {0xA64A: ("O", "V", 0.43, 0.30), 0xA64B: ("o", "v", 0.34, 0.16)}
UK_SPREAD = 0.42  # how far apart the small letter's arms end
UK_GAP = 70       # space each side
# Ꙍ ꙍ  Broad Omega, from the Greek ω.
BROAD_OMEGA = {0xA64C: "ω", 0xA64D: "ω"}
OMEGA_WIDEN = 1.12# the capital is this much wider than ω (and 1456/1082 taller)
# Ꙗ ꙗ  Iotified A:  new letter: (the A, the letter its stem and bar come from)
IOTIFIED_A = {0xA656: ("А", "Ю"), 0xA657: ("а", "ю")}
IOTIFIED_GAP = 0.35        # capital: space from stem to А's foot, in stem widths
IOTIFIED_SMALL_GAP = 0.8   # small: space from stem to а, as a share of ю's


def thin_and_thick(font):
    """Two Roboto weights to work a line thickness out from. Roboto's shapes
    change evenly from Thin to Regular, and evenly again from Regular up."""
    pair = ("Thin", "Regular") if font["OS/2"].usWeightClass < 400 else ("Regular", "Bold")
    return [TTFont(os.path.join(FONTS, f"Roboto-{w}.ttf")) for w in pair]


def add_extra_letters(font):
    """Adds the letters above. Run it last, so the letters they are built from
    are already in their final shapes."""
    glyf, hmtx, cmap = font["glyf"], font["hmtx"], font.getBestCmap()
    gdef, gpos = font["GDEF"].table, font["GPOS"].table
    order = font.getGlyphOrder()

    def add(code, glyph, advance, kind=1):  # kind 1 = a letter, 3 = an accent
        name = "uni%04X" % code
        order.append(name)
        font.setGlyphOrder(order)
        glyf[name] = glyph
        glyph.recalcBounds(glyf)
        hmtx[name] = (round(advance), glyph.xMin)
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[code] = name
        gdef.GlyphClassDef.classDefs[name] = kind
        return name

    def parts_of(name):
        """What a glyph is built from, as [(part, x, y)]: itself if it is a plain shape."""
        g = glyf[name]
        if g.isComposite():
            return [(p.glyphName, p.x, p.y) for p in g.components]
        return [(name, 0, 0)]

    def joined(parts):
        pen = TTGlyphPen(font.getGlyphSet())
        for part, x, y in parts:
            pen.addComponent(part, (1, 0, 0, 1, round(x), round(y)))
        return pen.glyph()

    def kern_like(new, like, as_first=True, as_second=True):
        """Gives a new letter the same kerning as the letter it looks like: on
        its right-hand side (as_first), its left-hand side (as_second), or both."""
        for fr in gpos.FeatureList.FeatureRecord:
            if fr.FeatureTag != "kern":
                continue
            for index in fr.Feature.LookupListIndex:
                for sub in gpos.LookupList.Lookup[index].SubTable:
                    if getattr(sub, "Format", 0) != 2:
                        continue
                    if as_first and like in sub.Coverage.glyphs and new not in sub.Coverage.glyphs:
                        sub.Coverage.glyphs.append(new)
                        if like in sub.ClassDef1.classDefs:
                            sub.ClassDef1.classDefs[new] = sub.ClassDef1.classDefs[like]
                    if as_second and like in sub.ClassDef2.classDefs:
                        sub.ClassDef2.classDefs[new] = sub.ClassDef2.classDefs[like]

    for code, like in SAME_SHAPE.items():
        if code in cmap:
            continue
        base = cmap[ord(like)]
        name = add(code, joined(parts_of(base)), hmtx[base][0])
        kern_like(name, base)

    # ὅ: an ο with the pair of accents Roboto puts beside its Ὅ. On the small
    # letter they go above it, centred, as high as the accent on ό.
    for code, capital in ROUGH_ACUTE_O.items():
        if code in cmap:
            continue
        base = cmap[ord("ο")]
        accents = glyf[cmap[capital]].components[-1].glyphName
        tonos = glyf[cmap[ord("ό")]].components[-1]
        x = (glyf[base].xMin + glyf[base].xMax - glyf[accents].xMin - glyf[accents].xMax) / 2
        y = glyf[tonos.glyphName].yMin + tonos.y - glyf[accents].yMin
        name = add(code, joined(parts_of(base) + [(accents, x, y)]), hmtx[base][0])
        kern_like(name, base)

    # The tail, measured on Roboto's own Ң and ң: how far in from the letter's
    # right edge it starts, and how much wider it makes the letter.
    for code, plain in TAIL_LETTERS.items():
        if code in cmap:
            continue
        capital = plain.isupper()
        model, model_plain = cmap[0x4A2 if capital else 0x4A3], cmap[ord("Н" if capital else "н")]
        tail = glyf[model].components[-1]
        inset = tail.x - glyf[model_plain].xMax
        wider = hmtx[model][0] - hmtx[model_plain][0]
        base = cmap[ord(plain)]
        glyph = joined(parts_of(base) + [(tail.glyphName, glyf[base].xMax + inset, tail.y)])
        name = add(code, glyph, hmtx[base][0] + wider)
        kern_like(name, base, as_first=False)

    for code, model in LEFT_HOOK_LETTERS.items():
        if code in cmap:
            continue
        ring = contours_of(font, cmap[ord(model)])
        if len(ring) != 1 or len(ring[0]) != 26:
            raise SystemExit(f"Roboto's {model} isn't drawn the way add_extra_letters expects")
        p = ring[0]
        # 0-5 top of both stems and the bar, 6-21 the hook under the right stem,
        # 22-23 underside of the bar, 24-25 foot of the left stem
        move = p[23][0] - p[6][0]
        hook = [[x + move, y, on] for x, y, on in p[6:22]]
        hook[-1][0] = hook[-2][0] = p[25][0]  # the stem's left edge
        shape = (p[0:6] + [(p[5][0], 0, True), (p[22][0], 0, True)] + p[22:24]
                 + [tuple(h) for h in hook])
        tip = min(x for x, _, _ in shape)
        shift = max(0, HOOK_REACH - tip)
        glyph = glyph_from_points([shape], shift)
        add(code, glyph, hmtx[cmap[ord(model)]][0] + shift)

    def box(points):
        xs, ys = [x for x, _, _ in points], [y for _, y, _ in points]
        return min(xs), min(ys), max(xs), max(ys)

    def moved(ring, dx, dy=0):
        return [(x + dx, y + dy, on) for x, y, on in ring]

    def rect(x0, y0, x1, y1):
        return [(x1, y1, True), (x1, y0, True), (x0, y0, True), (x0, y1, True)]

    def add_shape(code, rings, advance, shift=0):
        return add(code, glyph_from_points(rings, shift), advance + shift)

    # Open O: a C turned to face left, with the space on its two sides swapped
    # to match. Its round side is on the right, so it kerns there like an O.
    for code, plain in MIRRORED.items():
        if code in cmap:
            continue
        base = cmap[ord(plain)]
        rings = contours_of(font, base)
        x0, _, x1, _ = box([p for r in rings for p in r])
        flipped = [[(x0 + x1 - x, y, on) for x, y, on in reversed(r)] for r in rings]
        name = add(code, glyph_from_points(flipped, hmtx[base][0] - x1 - x0), hmtx[base][0])
        kern_like(name, cmap[ord("O" if plain.isupper() else "o")], as_second=False)

    # I with stroke: a bar across the stem, halfway up the part of it that
    # stands clear of the feet.
    for code, plain in BARRED.items():
        if code in cmap:
            continue
        base = cmap[ord(plain)]
        rings = contours_of(font, base)
        stem = min(rings, key=lambda r: box(r)[1])
        heights = sorted({y for _, y, _ in stem})
        middle = (heights[1] + heights[-2]) / 2
        feet = [x for x, y, _ in stem if y == heights[0]]
        left, right = edges_at([stem], middle)
        half = (max(feet) - min(feet)) * BAR_WIDTH / 2
        hyphen = glyf[cmap[ord("-")]]
        thick = (hyphen.yMax - hyphen.yMin) / 2
        centre = (left + right) / 2
        bar = rect(centre - half, middle - thick, centre + half, middle + thick)
        name = add_shape(code, rings + [bar], hmtx[base][0])
        kern_like(name, base)

    # The glottal stop: the hook of the question mark, standing on a stem.
    # For the small one the hook is squashed to fit; squashing thins the
    # line across its top, so it starts from a hook drawn thicker, worked
    # out from a thinner and a thicker Roboto.
    for code, small in GLOTTAL_STOP.items():
        if code in cmap:
            continue
        base = cmap[ord("?")]
        own = max(contours_of(font, base), key=len)
        thin, thick = thin_and_thick(font)
        a, b = (max(contours_of(f, f.getBestCmap()[ord("?")]), key=len) for f in (thin, thick))
        # the hook's first two points are the two ends of its flat bottom
        if not (len(own) == len(a) == len(b) and own[0][1] == own[1][1]
                and own[0][2] and own[1][2]):
            raise SystemExit("Roboto's ? isn't drawn the way add_extra_letters expects")

        def top_line(ring):  # how thick the line is at the top of the hook
            x0, _, x1, _ = box(ring)
            ys = edges_at([[(y, x, on) for x, y, on in ring]], (x0 + x1) / 2)
            return ys[-1] - ys[-2]

        if small:
            height = glyf[cmap[ord("x")]].yMax
            stem_top = height * GLOTTAL_STEM
            room = glyf[cmap[ord("c")]].yMax - stem_top  # round letters reach a little higher
            squash = room / (box(own)[3] - own[0][1])
            t = (top_line(own) / squash - top_line(a)) / (top_line(b) - top_line(a))
            ys = [ya + t * (yb - ya) for (_, ya, _), (_, yb, _) in zip(a, b)]
            squash = room / (max(ys) - ys[0])
            hook = [(x, stem_top + (y - ys[0]) * squash, on) for (x, _, on), y in zip(own, ys)]
        else:
            hook = own
        (xa, top, _), (xb, _, _) = hook[0], hook[1]
        ring = [(xa, top, True), (xa, 0, True), (xb, 0, True), (xb, top, True)] + hook[2:]
        add_shape(code, [ring], hmtx[base][0])

    # Tje: a Т whose stem carries the bowl of Ь. Roboto's Ъ is that with only
    # the left half of the bar, so the bar is stretched to match on the right.
    for code, model in TJE.items():
        if code in cmap:
            continue
        base = cmap[ord(model)]
        rings = contours_of(font, base)
        bar = min(rings, key=len)
        body = max(rings, key=len)
        top = box(body)[3]
        stem = [x for x, y, _ in body if y == top]
        right = min(stem) + max(stem) - box(bar)[0]  # as far right of the stem as it is left
        wide = [(right if x == box(bar)[2] else x, y, on) for x, y, on in bar]
        name = add_shape(code, [wide, body], hmtx[base][0])
        kern_like(name, base)

    # Zemlya and Dzelo: a Z with a wave under it; Dzelo has a bar through the
    # middle as well. The wave is a line nearly as thick as the Z's bottom bar.
    # It leaves the bar's right-hand end heading down and left, dips, and
    # ends on a rise.
    def wave_under(left, right, thick):
        line = thick * WAVE_LINE
        dip, fall = thick * WAVE_DIP, thick * WAVE_FALL
        steps = 40
        middle = []
        for n in range(steps + 1):
            u = n / steps
            middle.append((right - u * (right - left),
                           thick / 2 - dip * math.sin(1.5 * math.pi * u) - fall * u))
        upper, lower = [], []
        for n, (x, y) in enumerate(middle):
            (xa, ya), (xb, yb) = middle[max(n - 1, 0)], middle[min(n + 1, steps)]
            along = math.hypot(xb - xa, yb - ya)
            nx, ny = -(yb - ya) / along * line / 2, (xb - xa) / along * line / 2
            upper.append((x - nx, y - ny, True))
            lower.append((x + nx, y + ny, True))
        return upper[::-1] + lower  # clockwise: back along the top, out along the bottom

    for code, (plain, barred) in ZEMLYA.items():
        if code in cmap:
            continue
        base = cmap[ord(plain)]
        rings = contours_of(font, base)
        foot = min((r for r in rings if len(r) == 4), key=lambda r: box(r)[1])
        fx0, _, fx1, thick = box(foot)
        x0, _, x1, height = box([p for r in rings for p in r])
        inside = thick * WAVE_LINE / 2  # keeps the wave's start inside the bar
        rings = rings + [wave_under(fx1 - WAVE_WIDTH * (fx1 - fx0), fx1 - inside, thick)]
        if barred:
            inset = (x1 - x0) * DZELO_BAR_INSET
            rings.append(rect(x0 + inset, (height - thick) / 2, x1 - inset, (height + thick) / 2))
        name = add_shape(code, rings, hmtx[base][0])
        kern_like(name, base)

    # Monograph Uk: a round bowl with two arms rising from its top, like an 8
    # left open. The bowl is the font's own O or o made smaller, with the
    # inside shrunk less than the outside so the line keeps its thickness.
    for code, (round_letter, arms_letter, bowl_height, counter) in UK.items():
        if code in cmap:
            continue
        outer, inner = sorted(contours_of(font, cmap[ord(round_letter)]),
                              key=lambda r: box(r)[0])
        ox0, oy0, ox1, oy1 = box(outer)
        ix0, iy0, ix1, iy1 = box(inner)
        side, floor = ix0 - ox0, iy0 - oy0  # the line's thickness at the side and the bottom
        arm = contours_of(font, cmap[ord(arms_letter)])[0]
        arm_top = max(y for _, y, _ in arm)
        across = sorted(x for x, y, _ in arm if y == arm_top)
        across = across[-1] - across[0]  # a sloping stroke's width, measured level
        width = 2 * side + counter * UPM
        top = bowl_height * UPM

        def fitted(ring, frm, to):
            (a0, b0, a1, b1), (c0, d0, c1, d1) = frm, to
            return [(c0 + (x - a0) * (c1 - c0) / (a1 - a0),
                     d0 + (y - b0) * (d1 - d0) / (b1 - b0), on) for x, y, on in ring]

        spread = max(width, UK_SPREAD * UPM) if round_letter.islower() else width
        left = (spread - width) / 2
        middle = left + width / 2
        bowl_out = (left, oy0, left + width, top)
        bowl_in = (left + side, oy0 + floor, left + width - side, top - floor)
        join = top - floor
        rings = [fitted(outer, (ox0, oy0, ox1, oy1), bowl_out),
                 fitted(inner, (ix0, iy0, ix1, iy1), bowl_in),
                 [(across, CAP, True), (middle + across / 2, join, True),
                  (middle - across / 2, join, True), (0, CAP, True)],
                 [(spread, CAP, True), (middle + across / 2, join, True),
                  (middle - across / 2, join, True), (spread - across, CAP, True)]]
        add_shape(code, rings, spread + 2 * UK_GAP, UK_GAP)

    # Broad Omega. The small one is the Greek ω. The capital is ω enlarged to
    # capital height; enlarging thickens the line, so it starts from an ω
    # drawn thinner, worked out from a thinner and a thicker Roboto.
    for code, model in BROAD_OMEGA.items():
        if code in cmap:
            continue
        base = cmap[ord(model)]
        if not chr(code).isupper():
            name = add(code, joined(parts_of(base)), hmtx[base][0])
            kern_like(name, base)
            continue
        thin, thick = thin_and_thick(font)
        a, b = (contours_of(f, f.getBestCmap()[ord(model)]) for f in (thin, thick))

        def stem(rings):
            xs = edges_at(rings, 500)
            return xs[1] - xs[0]

        capital_o = sorted(contours_of(font, cmap[ord("О")]), key=lambda r: box(r)[0])
        want = box(capital_o[1])[0] - box(capital_o[0])[0]
        up = CAP / max(y for r in a for _, y, _ in r)
        # sideways and upward are enlarged by different amounts, so each gets
        # its own thinning
        t = (want / OMEGA_WIDEN - stem(a)) / (stem(b) - stem(a))
        ty = (want / up - stem(a)) / (stem(b) - stem(a))
        rings = [[((x + t * (x2 - x)) * OMEGA_WIDEN, (y + ty * (y2 - y)) * up, on)
                  for (x, y, on), (x2, y2, _) in zip(r, r2)] for r, r2 in zip(a, b)]
        gap = glyf[base].xMin * OMEGA_WIDEN
        x0, _, x1, _ = box([p for r in rings for p in r])
        add_shape(code, rings, x1 - x0 + 2 * gap, gap - x0)

    # Iotified A: a stem joined by a bar to А, the way Ю is a stem joined to О.
    for code, (letter, stem_from) in IOTIFIED_A.items():
        if code in cmap:
            continue
        base, model = cmap[ord(letter)], cmap[ord(stem_from)]
        straight = [r for r in contours_of(font, model) if len(r) == 4]
        stem = max(straight, key=lambda r: box(r)[3] - box(r)[1])
        bar = min(straight, key=lambda r: box(r)[3] - box(r)[1])
        sx0, _, sx1, stem_top = box(stem)
        bowl_left = min(box(r)[0] for r in contours_of(font, model) if len(r) != 4)
        rings = contours_of(font, base)
        ax0 = box([p for r in rings for p in r])[0]
        if letter.isupper():
            _, by0, _, by1 = box(next(r for r in rings if len(r) == 4))  # А's own bar
            shift = sx1 + (sx1 - sx0) * IOTIFIED_GAP - ax0
        else:
            _, by0, _, by1 = box(bar)
            shift = sx1 + (bowl_left - sx1) * IOTIFIED_SMALL_GAP - ax0
        reach = edges_at(rings, (by0 + by1) / 2)[0] + shift + (sx1 - sx0) / 2
        rings = [stem, rect(sx0 + 1, by0, reach, by1)] + [moved(r, shift) for r in rings]
        name = add_shape(code, rings, hmtx[base][0] + shift)
        kern_like(name, base, as_second=False)
        kern_like(name, model, as_first=False)

    # The horn. Roboto draws ơ as an o with the horn laid over it, so the horn
    # is whatever part of ơ isn't the o. Typed after any other letter it sits
    # where it would on an o; on o, O, u and U apps are told exactly where.
    if HORN not in cmap:
        def horn_on(plain, horned):
            """The horn in a horned letter, placed as if on the plain letter."""
            base = contours_of(font, cmap[ord(plain)])
            whole = contours_of(font, cmap[ord(horned)])
            if len(whole) != len(base) + 1:
                raise SystemExit("Couldn't find the horn in " + ascii(horned))

            def area(c):
                return ((max(x for x, _, _ in c) - min(x for x, _, _ in c))
                        * (max(y for _, y, _ in c) - min(y for _, y, _ in c)))

            horn = min(whole, key=area)  # the smallest part
            kept = [c for c in whole if c is not horn]
            off = min(x for c in kept for x, _, _ in c) - min(x for c in base for x, _, _ in c)
            return [(x - off, y, on) for x, y, on in horn]

        def corner(ring):  # the bottom left of the horn, where it meets the letter
            return min(x for x, _, _ in ring), min(y for _, y, _ in ring)

        on_o = horn_on("o", "ơ")
        back = hmtx[cmap[ord("o")]][0]
        horn = add(HORN, glyph_from_points([on_o], -back), 0, kind=3)
        hx, hy = corner(on_o)

        def anchor(x, y):
            a = otTables.Anchor()
            a.Format, a.XCoordinate, a.YCoordinate = 1, round(x), round(y)
            return a

        spots = {cmap[ord(plain)]: corner(horn_on(plain, horned))
                 for plain, horned in (("o", "ơ"), ("O", "Ơ"), ("u", "ư"), ("U", "Ư"))}
        for fr in gpos.FeatureList.FeatureRecord:
            if fr.FeatureTag != "mark":
                continue
            sub = gpos.LookupList.Lookup[fr.Feature.LookupListIndex[-1]].SubTable[0]
            record = otTables.MarkRecord()
            record.Class = sub.ClassCount
            record.MarkAnchor = anchor(hx - back, hy)
            sub.MarkCoverage.glyphs.append(horn)
            sub.MarkArray.MarkRecord.append(record)
            sub.MarkArray.MarkCount = len(sub.MarkArray.MarkRecord)
            for name, base_record in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
                base_record.BaseAnchor.append(anchor(*spots[name]) if name in spots else None)
            sub.ClassCount += 1
            break


# ------------------------------------------------------------------ building

def remove_features(font, tags):
    """Takes the named features out of the font's substitution table, and
    renumbers what every script and language points at to match."""
    if "GSUB" not in font:
        return
    table = font["GSUB"].table
    records = table.FeatureList.FeatureRecord
    new_index, kept = {}, []
    for i, fr in enumerate(records):
        if fr.FeatureTag not in tags:
            new_index[i] = len(kept)
            kept.append(fr)
    table.FeatureList.FeatureRecord = kept
    table.FeatureList.FeatureCount = len(kept)
    for sr in table.ScriptList.ScriptRecord:
        systems = [ls.LangSys for ls in sr.Script.LangSysRecord]
        if sr.Script.DefaultLangSys:
            systems.append(sr.Script.DefaultLangSys)
        for ls in systems:
            ls.FeatureIndex = [new_index[i] for i in ls.FeatureIndex if i in new_index]
            ls.FeatureCount = len(ls.FeatureIndex)
            if ls.ReqFeatureIndex != 0xFFFF:
                ls.ReqFeatureIndex = new_index.get(ls.ReqFeatureIndex, 0xFFFF)


def build(weight, recipe):
    """Builds one weight. `recipe` maps each letter to its source font (or None
    if reshaped); it is worked out from the drawing while building Medium."""
    src = Sources(weight)
    medium = Sources("Medium")
    font = TTFont(os.path.join(FONTS, f"Roboto-{weight}.ttf"))
    glyf, hmtx, cmap = font["glyf"], font["hmtx"], font.getBestCmap()
    from_drawing = weight == "Medium"
    letters = read_svg() if from_drawing else None
    report = []

    # hand-set spacing follows how much Roboto's own spacing changes with weight
    n, n_med = src.info("Roboto", "n"), medium.info("Roboto", "n")
    hand_scale = (n["lsb"] + n["rsb"]) / (n_med["lsb"] + n_med["rsb"])

    for ch in (sorted(letters) if from_drawing else sorted(recipe)):
        if from_drawing:
            contours = letters[ch]
            x0, y0, x1, y1 = bounds(contours)
            width = (x1 - x0) * SCALE
            match = recipe[ch] = identify(contours, src, ch)
            if match:
                base_y = y0 + src.info(match, ch)["ymax"] / SCALE
            elif ch in BASELINE:
                side, up = BASELINE[ch]
                base_y = (y1 if side == "bottom" else y0) + up / SCALE
            else:
                raise SystemExit(f"'{ch}' was reshaped in the drawing but has no BASELINE entry")
        else:
            match = recipe[ch]
            points = src.contours(match, ch) if match else reshape(src, ch)
            xs = [p[0] for c in points for p in c]
            x0, width = min(xs), max(xs) - min(xs)

        if ch in SPACING:
            lsb, rsb = (v * hand_scale for v in SPACING[ch])
            how = "hand-set"
        else:
            key = "SemiCondensed" if match == "SemiCondensed" else "Roboto"
            i = src.info(key, ch)
            lsb, rsb = i["lsb"], i["rsb"]
            how = "from " + key
        lsb, rsb = lsb + EXTRA / 2, rsb + EXTRA / 2

        if from_drawing:
            # SVG coordinates -> font units, with y flipped and the baseline at 0
            t = (SCALE, 0, 0, -SCALE, lsb - x0 * SCALE, base_y * SCALE)
            tt = TTGlyphPen(None)
            pen = TransformPen(Cu2QuPen(tt, max_err=1.0, reverse_direction=False), t)
            for c in contours:
                for op, args in c:
                    getattr(pen, op)(*args)
            glyph = tt.glyph()
        else:
            glyph = glyph_from_points(points, lsb - x0)
        fix_direction(glyph)
        name = cmap[ord(ch)]
        glyf[name] = glyph
        hmtx[name] = (round(lsb + width + rsb), round(lsb))
        report.append((ch, match or "reshaped", round(width), round(lsb), round(rsb),
                       round(lsb + width + rsb), how))

    # The zero with a stripe through it comes straight from Roboto Mono at this
    # weight, centred in the room Roboto gives its own zero so that columns of
    # numbers still line up. It is not in the drawing.
    if SLASHED_ZERO:
        points = src.contours("Mono", "0")
        xs = [p[0] for c in points for p in c]
        name = cmap[ord("0")]
        total = hmtx[name][0]
        lsb = (total - (max(xs) - min(xs))) / 2
        glyph = glyph_from_points(points, lsb - min(xs))
        fix_direction(glyph)
        glyf[name] = glyph
        hmtx[name] = (total, round(lsb))

    # The gap between words: widen the space, and the non-breaking space with it.
    for code in (0x20, 0xA0):
        name = cmap[code]
        hmtx[name] = (hmtx[name][0] + WORD_GAP, hmtx[name][1])

    # Letters with a stroke, hook or horn (ł, đ, ą, ư ...): rebuild on the new letters.
    left_alone =fix_stroke_letters(font, src, recipe)
    if left_alone:
        print(f"{weight}: stroke letters left as Roboto drew them:", " ".join(left_alone))

    # Accented letters: move each accent to suit the new letter underneath it.
    moves = {}
    skipped = fix_accents(font, src.fonts["Roboto"], medium.fonts["Roboto"], moves)
    if skipped:
        print(f"{weight}: built on a changed letter but left alone:", " ".join(skipped))

    # Kerning: retune the pairs listed in KERNING for the new letter shapes.
    fix_kerning(font)

    # Stand-alone accents, and where on each letter they attach.
    add_combining_marks(font, src.fonts["Roboto"], moves)

    # Letters Roboto doesn't have, put together from the ones above.
    add_extra_letters(font)

    # The original hinting no longer fits the new shapes, so remove it everywhere.
    for tag in ("fpgm", "prep", "cvt ", "hdmx", "LTSH", "VDMX"):
        if tag in font:
            del font[tag]
    for name in font.getGlyphOrder():
        if hasattr(glyf[name], "program"):
            glyf[name].removeHinting()

    # Roboto swaps "fi", "ff", "ffi" for joined-up shapes built on its own f.
    # Those would bring the old f back, so switch that feature off.
    if "GSUB" in font:
        for fr in font["GSUB"].table.FeatureList.FeatureRecord:
            if fr.FeatureTag == "liga":
                fr.Feature.LookupListIndex = []
                fr.Feature.LookupCount = 0

    # Roboto's small capitals are its own shapes, not the new ones, and they
    # cover only some letters. Take the feature out, so an app that wants small
    # capitals shrinks this font's capitals and doesn't show Roboto's.
    remove_features(font, ("smcp", "c2sc"))

    # Regular and Bold are the two styles every app understands as one family;
    # any other weight is named as its own family with the real names alongside.
    basic = weight in ("Regular", "Bold")
    names = {
        0: COPYRIGHT,
        1: FAMILY if basic else f"{FAMILY} {weight}",
        2: weight if basic else "Regular",
        3: f"{VERSION};{FAMILY.replace(' ', '')}-{weight}",
        4: f"{FAMILY} {weight}",
        5: "Version " + VERSION,
        6: f"{FAMILY.replace(' ', '')}-{weight}",
        8: "its-coughfee",
        9: "its-coughfee, from Roboto by Christian Robertson and Roboto Mono by Google",
        10: "Letter widths are evened out, for some of the steady rhythm of a monospaced font "
            "without the stiffness: the skinniest letters take wider shapes from Roboto Mono, "
            "and the widest (capitals, m and w) take a gentle reduction in width from Roboto "
            "Semi-Condensed. Made for short text read at a glance, such as task lists and labels. "
            "Based on Roboto and Roboto Mono; not affiliated with or endorsed by Google.",
        11: URL,
        12: URL,
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
            "This license is available with a FAQ at: https://openfontlicense.org",
        14: "https://openfontlicense.org",
    }
    if not basic:
        names[16], names[17] = FAMILY, weight
    font["name"].names = []
    for name_id, text in names.items():
        font["name"].setName(text, name_id, 3, 1, 0x409)
    font["head"].fontRevision = float(VERSION)
    font["OS/2"].usWeightClass = WEIGHTS[weight]

    # Line height, set the way Google Fonts asks: one pair of numbers used by
    # every app, no extra gap, and a "clip" box tall enough for the tallest glyph.
    os2, hhea, head = font["OS/2"], font["hhea"], font["head"]
    os2.sTypoAscender = hhea.ascent = LINE_TOP
    os2.sTypoDescender = hhea.descent = -LINE_BOTTOM
    os2.sTypoLineGap = hhea.lineGap = 0
    os2.fsSelection |= 1 << 7  # "use these numbers" switch
    os2.usWinAscent = max(os2.usWinAscent, head.yMax)
    os2.usWinDescent = max(os2.usWinDescent, -head.yMin)

    # Roboto maps a stray control character (U+0002) to a blank glyph.
    for table in font["cmap"].tables:
        table.cmap.pop(0x02, None)

    out = os.path.join(HERE, f"LegibleSans-{weight}.ttf")
    font.save(out)
    return out, report


def check_edits(recipe):
    """Repeats the edits on Medium and compares with the drawing, as a self-test."""
    src = Sources("Medium")
    letters = read_svg()
    print("Self-test: scripted edits against the Medium drawing (difference in units)")
    for ch in sorted(c for c in recipe if recipe[c] is None):
        x0, y0, x1, y1 = bounds(letters[ch])
        drawn_w, drawn_h = (x1 - x0) * SCALE, (y1 - y0) * SCALE
        pts = [p for c in reshape(src, ch) for p in c]
        w = max(p[0] for p in pts) - min(p[0] for p in pts)
        h = max(p[1] for p in pts) - min(p[1] for p in pts)
        print(f"  {ch}: width {w - drawn_w:+.0f}, height {h - drawn_h:+.0f}")


def main():
    recipe, files = {}, {}
    for weight in WEIGHTS:
        files[weight], report = build(weight, recipe)
        print(f"\n{weight}")
        print(f"{'':2}{'shape from':15}{'width':>6}{'left':>6}{'right':>6}{'total':>7}  spacing")
        for r in report:
            print(f"{r[0]:2}{r[1]:15}{r[2]:>6}{r[3]:>6}{r[4]:>6}{r[5]:>7}  {r[6]}")
    missing = [c for c in ALPHABET if c not in recipe]
    print("\nLetters not in the SVG (left as plain Roboto):", " ".join(missing) or "none")
    check_edits(recipe)
    write_test_page(files)
    for f in files.values():
        print("Saved", f)
    write_proof(files)


def write_test_page(files):
    """Writes test.html with the fonts built in, so it opens anywhere."""
    faces, buttons = [], []
    for weight in sorted(files, key=WEIGHTS.get):
        b64 = base64.b64encode(open(files[weight], "rb").read()).decode()
        faces.append('@font-face { font-family: "LS Test"; font-weight: %d; '
                     "src: url(data:font/ttf;base64,%s); }" % (WEIGHTS[weight], b64))
        buttons.append('<label><input type="radio" name="w" value="%d"%s> %s</label>'
                       % (WEIGHTS[weight], " checked" if weight == "Medium" else "", weight))
    html = TEST_PAGE.replace("@@FACES@@", "\n".join(faces)).replace("@@BUTTONS@@", "\n".join(buttons))
    with open(os.path.join(HERE, "test.html"), "w", encoding="utf-8") as fh:
        fh.write(html)


TEST_PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Legible Sans test</title>
<style>
@@FACES@@
body { margin: 0; padding: 24px; background: #fff; color: #111;
       font-family: "LS Test"; font-weight: 500; max-width: 1000px; }
.note { font-family: system-ui, sans-serif; font-weight: 400; font-size: 14px; color: #555; margin: 28px 0 6px; }
.pick { font-family: system-ui, sans-serif; font-weight: 400; font-size: 18px; margin-bottom: 20px; }
.pick label { margin-right: 24px; padding: 6px 0; display: inline-block; }
.pick input { width: 20px; height: 20px; vertical-align: -3px; }
#box { font-size: 40px; line-height: 1.35; border: 2px solid #999; border-radius: 8px;
       padding: 14px; min-height: 2em; outline: none; }
.big { font-size: 64px; line-height: 1.2; margin: 0; overflow-wrap: anywhere; }
.s24 { font-size: 24px; line-height: 1.45; } .s16 { font-size: 16px; line-height: 1.5; }
.s12 { font-size: 12px; line-height: 1.5; }
p { margin: 0; }
</style></head><body>
<div class="pick">Weight:
@@BUTTONS@@
</div>
<div class="note" style="margin-top:0">Type here to try your own words</div>
<div id="box" contenteditable="true" spellcheck="false">Illicit jilt, fifth trill, little hilltop traffic</div>
<div class="note">Every letter</div>
<p class="big">ABCDEFGHIJKLM NOPQRSTUVWXYZ abcdefghijklm nopqrstuvwxyz 0123456789</p>
<div class="note">Lookalikes</div>
<p class="big">Il1| O0 rn m cl d ij tf</p>
<div class="note">Kerned pairs (rt, ra, re, ro, fe, fo, to, Pt)</div>
<p class="big">sort party area tree road coffee fed forest tomato Ptolemy</p>
<div class="note">Reading size, large</div>
<p class="s24">The quick brown fox jumps over the lazy dog. Illinois millipedes fill little jam jars at the hilltop traffic light, while Jill flits from trellis to lily with a fifth jiffy bag of tiny title fittings.</p>
<div class="note">Reading size, normal</div>
<p class="s16">The quick brown fox jumps over the lazy dog. Illinois millipedes fill little jam jars at the hilltop traffic light, while Jill flits from trellis to lily with a fifth jiffy bag of tiny title fittings. Pack my box with five dozen liquor jugs. How vexingly quick daft zebras jump!</p>
<div class="note">Reading size, small</div>
<p class="s12">The quick brown fox jumps over the lazy dog. Illinois millipedes fill little jam jars at the hilltop traffic light, while Jill flits from trellis to lily with a fifth jiffy bag of tiny title fittings. Pack my box with five dozen liquor jugs. How vexingly quick daft zebras jump!</p>
<script>
document.querySelectorAll('input[name=w]').forEach(function (r) {
  r.addEventListener('change', function () { document.body.style.fontWeight = r.value; });
});
</script>
</body></html>
"""


# ------------------------------------------------------------ sample image

# Where to look for a browser to draw proof.png. The first one found is used.
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
PROOF_SIZE = (1000, 1274)  # the page, in CSS pixels; the image is twice that


def write_proof(files):
    """Draws proof.png, the sample image shown in the readme, from the fonts
    just built, so the picture can't fall behind them. PROOF_PAGE below is the
    page; a browser is run out of sight to turn it into a picture."""
    browser = next((b for b in BROWSERS if os.path.exists(b)), None)
    if browser is None:
        print("WARNING: proof.png was NOT remade: neither Chrome nor Edge was found.")
        return
    faces, rows = [], []
    for weight in sorted(files, key=WEIGHTS.get):
        rows.append(PROOF_ROW % (weight, WEIGHTS[weight]))
        b64 = base64.b64encode(open(files[weight], "rb").read()).decode()
        faces.append('@font-face { font-family: LS; font-weight: %d; '
                     "src: url(data:font/ttf;base64,%s); }" % (WEIGHTS[weight], b64))
    target = os.path.join(HERE, "proof.png")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page, shot = os.path.join(tmp, "proof.html"), os.path.join(tmp, "proof.png")
        with open(page, "w", encoding="utf-8") as fh:
            fh.write(PROOF_PAGE.replace("@@FACES@@", "\n".join(faces))
                     .replace("@@ROWS@@", "".join(rows)))
        subprocess.run(
            [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
             "--force-device-scale-factor=2", "--window-size=%d,%d" % PROOF_SIZE,
             "--user-data-dir=" + os.path.join(tmp, "profile"),
             "--screenshot=" + shot, "file:///" + page.replace("\\", "/")],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        if not os.path.exists(shot):
            print("WARNING: proof.png was NOT remade: the browser didn't produce a picture.")
            return
        with open(shot, "rb") as src, open(target, "wb") as dst:
            dst.write(src.read())
    print("Saved", target)


PROOF_ROW = """<div class="row"><span>%s</span><div style="font-weight:%d">ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz 0123456789</div></div>
"""

PROOF_PAGE = """<!doctype html>
<meta charset="utf-8">
<style>
@@FACES@@
html, body { margin: 0; background: #fff; }
body { width: 910px; padding: 0 45px; font-family: LS; color: #1e1e1e; overflow: hidden; }
h1 { font-weight: 700; font-size: 85px; line-height: 1; margin: 0; padding-top: 42px; }
.sub { font-size: 29px; color: #777; margin: 15.5px 0 0; line-height: 1.2; }
hr { border: 0; border-top: 1px solid #d8d8d8; margin: 30px 0 25.5px; }
.p1 { font-size: 26px; line-height: 39px; margin: 0; }
.p2 { font-size: 20px; line-height: 30px; font-weight: 500; margin: 20.5px 0 0; }
.row { display: flex; align-items: flex-start; margin-bottom: 18px; }
.row span { width: 116px; font-size: 14px; color: #777; letter-spacing: .4px; padding-top: 14px; flex: none; }
.row div { font-size: 31px; line-height: 42px; }
</style>
<h1>Legible Sans</h1>
<p class="sub">The clarity of a monospaced font, without the stiffness.</p>
<hr>
<p class="p1">Legible Sans evens out the widths of its letters. Thin letters like i, l and t take the wider shapes of a monospaced font, the widest letters are narrowed a little, and the rest keep their natural widths. Each letter gets room of its own, without the text turning stiff.</p>
<p class="p2">Made for short text that has to be clear at a glance in a narrow space: task lists, labels, tickets and part numbers. A capital I, a small l and the digit 1 each get a shape of their own, and the zero has a stripe.</p>
<hr style="margin-top:28px;margin-bottom:21.5px">
@@ROWS@@"""


if __name__ == "__main__":
    main()
