"""Build the System488 logo SVGs.

The numerals are Inter ExtraBold (weight 800). Each counter of an 8 is
replaced by a pin hole. Blueprint draws the numerals as outlines, each hole as
one circle with a cross in it, and dimensions the hole diameter (4.8 mm) and
spacing (8 mm). Solid fills the numerals and cuts the holes out, with the same
cross.

    python scripts/brand/logo.py INTER_VARIABLE_FONT OUT_DIR [DIGITS]

INTER_VARIABLE_FONT is Inter's variable font (ttf or woff2) from
https://rsms.me/inter/. Needs: pip install fonttools brotli skia-pathops
Writes blueprint-wordmark.svg, blueprint-mark.svg, solid-wordmark.svg,
solid-mark.svg, blueprint-square.svg and solid-square.svg to OUT_DIR, named
system<DIGITS>-*.svg. The square ones stack "System" over the numerals, on a
square canvas for avatars, with the hole diameter between them.
"""
import os
import re
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE = "#074BE8"

# Wordmark units. "System" in system-letters.svg sets these.
K = 0.12751          # font units to wordmark units (Inter 800 at about 261)
BASE = 190.0         # baseline
TRACK = -9.6         # letter spacing
M_PEN = 681.38       # pen position of the "m"
M_ADVANCE = 1899     # advance of the "m" in font units
U = 12.12            # one drawing millimeter: sizes the dimensions and labels
OUTLINE = 0.42 * U   # numeral and circle line weight
CROSS = 0.45         # half length of the cross / hole radius
S_INK_LEFT = 0.0     # left edge of the "S"
M_INK_RIGHT = M_PEN + 1783.4 * K  # right edge of the "m"
STACK_GAP = 58.0     # square: "System" baseline to the top of the numerals
SQUARE_FILL = 0.88   # square: share of the width the drawing takes

# Lettering for the dimension labels, in units of 0.021 U.
EIGHT_LABEL = ("M34 -1C53 -1 65 10 65 27Q65 40 53 47C63 52 69 60 69 72C69 90 55 102 34 102"
               "C13 102 0 90 0 72C0 60 5 52 15 47Q3 40 3 27C3 10 15 -1 34 -1Z"
               "M34 16a11.5 11.5 0 1 0 .01 0ZM34 56a13.5 13.5 0 1 0 .01 0Z")
DIAMETER_LABEL = f"""<circle cx="47" cy="50" r="40" fill="none" stroke="{BLUE}" stroke-width="17" />
      <path d="M5 98L89 2" stroke="{BLUE}" stroke-width="14" />
      <path d="M105 62L147 0H172V61H185V78H172V100H151V78H105ZM126 61H151V24Z" />
      <circle cx="206" cy="89" r="12" />
      <path transform="translate(230 0)" d="{EIGHT_LABEL}" />"""
LABEL = 0.021 * U
EIGHT_LABEL_W = 69 * LABEL
DIAMETER_LABEL_W = 296 * LABEL


def f2(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


class Font:
    def __init__(self, path):
        font = instantiateVariableFont(TTFont(path), {"wght": 800})
        removeOverlaps(font)
        self.glyphs = font.getGlyphSet()
        self.cmap = font.getBestCmap()

    def glyph(self, ch):
        return self.glyphs[self.cmap[ord(ch)]]

    def contours(self, ch):
        rec = RecordingPen()
        self.glyph(ch).draw(rec)
        out, cur = [], []
        for op, args in rec.value:
            cur.append((op, args))
            if op in ("closePath", "endPath"):
                out.append(cur)
                cur = []
        return out

    def bounds(self, contour):
        pen = BoundsPen(self.glyphs)
        for op, args in contour:
            getattr(pen, op)(*args)
        return pen.bounds

    def outline(self, ch):
        """SVG path of a glyph. An 8 keeps only its outer contour."""
        pen = SVGPathPen(self.glyphs)
        if ch == "8":
            outer = max(self.contours(ch), key=lambda c: area(self.bounds(c)))
            for op, args in outer:
                getattr(pen, op)(*args)
        else:
            self.glyph(ch).draw(pen)
        return pen.getCommands()


def area(b):
    return (b[2] - b[0]) * (b[3] - b[1])


def layout(font, digits, dimension_room):
    """Place the digits after "System"; return glyph placements and 8 geometry."""
    pen = M_PEN + M_ADVANCE * K + TRACK
    eight = font.contours("8")
    outer, *counters = sorted((font.bounds(c) for c in eight), key=area, reverse=True)
    counters.sort(key=lambda b: -b[3])  # top counter first
    # Circles fit the smaller counter, so every hole is the same size.
    hole = min(min(b[2] - b[0], b[3] - b[1]) for b in counters) / 2 * K
    if dimension_room and digits[0] == "8":
        # Make room between "m" and the 8 for the spacing dimension.
        m_ink_right = M_PEN + 1783.4 * K
        need = m_ink_right + 0.8 * U + 4.954 * U - outer[0] * K
        pen = max(pen, need)
    placed, eights = [], []
    for ch in digits:
        g = font.glyph(ch)
        placed.append((pen, font.outline(ch), ch))
        if ch == "8":
            holes = [(pen + (b[0] + b[2]) / 2 * K, BASE - (b[1] + b[3]) / 2 * K) for b in counters]
            eights.append(dict(holes=holes, left=pen + outer[0] * K, right=pen + outer[2] * K,
                               top=BASE - outer[3] * K))
        last_right = pen + font.bounds([op for c in font.contours(ch) for op in c])[2] * K
        pen += g.width * K + TRACK
    first_left = placed[0][0] + font.bounds([op for c in font.contours(digits[0]) for op in c])[0] * K
    return placed, eights, hole, first_left, last_right


def glyph_paths(placed):
    return "\n    ".join(
        f'<path transform="translate({f2(x)} {f2(BASE)}) scale({K} -{K})" d="{d}" />'
        for x, d, _ in placed)


def spacing(e, side):
    """The 8 mm hole spacing, left (-1) or right (1) of an 8."""
    al, aw = 1.14 * U, 0.345 * U
    edge = e["right"] if side > 0 else e["left"]
    (_, t), (_, b) = e["holes"]
    x_near, x_far, x_dim = edge + side * 0.6 * U, edge + side * 3.3 * U, edge + side * 2.55 * U
    line = (f"M{f2(x_near)} {f2(t)}H{f2(x_far)}M{f2(x_near)} {f2(b)}H{f2(x_far)}"
            f"M{f2(x_dim)} {f2(t + 0.08 * U)}V{f2(b - 0.08 * U)}")
    arrow = (f"M{f2(x_dim)} {f2(t)}l{f2(-aw)} {f2(al)}h{f2(2 * aw)}Z"
             f"M{f2(x_dim)} {f2(b)}l{f2(-aw)} {f2(-al)}h{f2(2 * aw)}Z")
    label_x = edge + 3.504 * U if side > 0 else edge - 4.954 * U
    label = (f'<g transform="translate({f2(label_x)} {f2((t + b) / 2 - 1.07 * U)}) '
             f'scale({LABEL:.4f})"><path d="{EIGHT_LABEL}" /></g>')
    return line, arrow, label, min(label_x, x_far), max(label_x + EIGHT_LABEL_W, x_far)


def crosses(eights, radius):
    """A cross in the middle of every hole."""
    h = CROSS * radius
    d = "".join(f"M{f2(cx - h)} {f2(cy)}h{f2(2 * h)}M{f2(cx)} {f2(cy - h)}v{f2(2 * h)}"
                for e in eights for cx, cy in e["holes"])
    return f'<g fill="none" stroke="{BLUE}" stroke-width="{f2(0.17 * U)}"><path d="{d}" /></g>'


def outlined(placed, eights, radius):
    """Outlined numerals; each hole of an 8 is one circle with a cross in it."""
    circles = "".join(f'<circle cx="{f2(cx)}" cy="{f2(cy)}" r="{f2(radius)}" />'
                      for e in eights for cx, cy in e["holes"])
    return f"""<g fill="none" stroke="{BLUE}" stroke-width="{f2(OUTLINE / K)}" stroke-linejoin="round">
    {glyph_paths(placed)}
  </g>
  <g fill="none" stroke="{BLUE}" stroke-width="{f2(OUTLINE)}">{circles}</g>
  {crosses(eights, radius)}"""


def blueprint(placed, eights, hole, digits):
    lines, arrows, labels = [], [], []
    # Hole spacing: left of a leading 8, otherwise right of the last 8.
    if digits[0] == "8":
        line, arrow, label, dim_left, dim_right = spacing(eights[0], -1)
    else:
        line, arrow, label, dim_left, dim_right = spacing(eights[-1], 1)
    lines.append(line)
    arrows.append(arrow)
    labels.append(label)
    # Hole diameter: a leader to the top hole of the first 8.
    e = eights[0]
    cx, cy = e["holes"][0]
    ex, ey = cx + 0.346 * hole, cy - 0.938 * hole
    ky = e["top"] - 38
    kx = ex + (ky - ey) * (1.8 / -4.9)
    lines.append(f"M{f2(ex)} {f2(ey)}L{f2(kx)} {f2(ky)}H{f2(kx + 2.02 * U)}")
    arrows.append(f"M{f2(ex)} {f2(ey)}l{f2(0.10 * U)} {f2(-1.32 * U)} {f2(0.65 * U)} {f2(0.24 * U)}Z")
    lx, ly = kx + 2.47 * U, ky - 1.05 * U
    labels.append(f'<g transform="translate({f2(lx)} {f2(ly)}) scale({LABEL:.4f})">\n      '
                  f'{DIAMETER_LABEL}</g>')
    body = outlined(placed, eights, hole) + f"""
  <g fill="none" stroke="{BLUE}" stroke-width="{f2(0.17 * U)}"><path d="{"".join(lines)}" /></g>
  <g fill="{BLUE}"><path d="{"".join(arrows)}" /></g>
  <g fill="{BLUE}" fill-rule="evenodd">{"".join(labels)}</g>"""
    return body, dict(left=dim_left, right=max(dim_right, lx + DIAMETER_LABEL_W), top=ly)


def circle_path(cx, cy, r):
    return (f"M{f2(cx - r)} {f2(cy)}a{f2(r)} {f2(r)} 0 1 0 {f2(2 * r)} 0"
            f"a{f2(r)} {f2(r)} 0 1 0 {f2(-2 * r)} 0Z")


def solid(placed, eights, radius):
    """Filled numerals with the holes cut out of each 8, and a cross in each hole."""
    cut, it = [], iter(eights)
    for x, d, ch in placed:
        if ch == "8":
            # Holes in the glyph's own (font) coordinates, so the cut is real.
            d += "".join(circle_path((cx - x) / K, (BASE - cy) / K, radius / K)
                         for cx, cy in next(it)["holes"])
        cut.append((x, d, ch))
    return f"""<g fill="{BLUE}" fill-rule="evenodd">
    {glyph_paths(cut)}
  </g>
  {crosses(eights, radius)}""", cut


def square_dimensions(eights, hole, cut=None):
    """Spacing right of the last 8, hole diameter above the first.

    `cut` holds solid numerals: the leader turns white where it crosses them.
    """
    line, arrow, label, _, right = spacing(eights[-1], 1)
    cx, cy = eights[0]["holes"][0]
    ex, ey = cx + 0.346 * hole, cy - 0.938 * hole
    ky = eights[0]["top"] - 2.3 * U
    kx = ex + (ky - ey) * (1.8 / -4.9)
    leader = f"M{f2(ex)} {f2(ey)}L{f2(kx)} {f2(ky)}H{f2(kx + 2.02 * U)}"
    head = f"M{f2(ex)} {f2(ey)}l{f2(0.10 * U)} {f2(-1.32 * U)} {f2(0.65 * U)} {f2(0.24 * U)}Z"
    diameter = (f'<g transform="translate({f2(kx + 2.47 * U)} {f2(ky - 1.05 * U)}) scale({LABEL:.4f})">\n      '
                f'{DIAMETER_LABEL}</g>')
    body = f"""
  <g fill="none" stroke="{BLUE}" stroke-width="{f2(0.17 * U)}"><path d="{line}{leader}" /></g>
  <g fill="{BLUE}"><path d="{arrow}{head}" /></g>
  <g fill="{BLUE}" fill-rule="evenodd">{label}{diameter}</g>"""
    if cut:
        x, d, _ = next(c for c in cut if c[2] == "8")
        body += f"""
  <clipPath id="eight"><path clip-rule="evenodd" transform="translate({f2(x)} {f2(BASE)}) scale({K} -{K})" d="{d}" /></clipPath>
  <g clip-path="url(#eight)"><path d="{leader}" fill="none" stroke="#fff" stroke-width="{f2(0.17 * U)}" /><path d="{head}" fill="#fff" /></g>"""
    return body, right


def square(letters, body, left, right):
    """Stack "System" over the numerals and dimensions, on a square canvas."""
    scale = (right - left) / (M_INK_RIGHT - S_INK_LEFT)
    cap = 1510 * K                          # cap height, with overshoot
    base = BASE - cap - STACK_GAP           # baseline of "System"
    top, bottom = base - cap * scale, BASE + 20 * K
    side = (right - left) / SQUARE_FILL
    view = ((left + right - side) / 2, (top + bottom - side) / 2, side, side)
    move = f"translate({f2(left - S_INK_LEFT * scale)} {f2(base - BASE * scale)}) scale({scale:.5f})"
    return view, f'<g transform="{move}">\n  {letters}\n  </g>\n  {body}'


def svg(view, width_px, name, body):
    x, y, w, h = view
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f2(x)} {f2(y)} {f2(w)} {f2(h)}" '
            f'width="{round(width_px)}" height="{round(width_px * h / w)}" role="img" aria-label="{name}">\n'
            f"  <title>{name}</title>\n"
            f"  <desc>The 8 is a two-hole beam: 4.8 mm holes on 8 mm centers.</desc>\n"
            f"  {body}\n</svg>\n")


def main():
    font_path, out_dir = sys.argv[1], sys.argv[2]
    digits = sys.argv[3] if len(sys.argv) > 3 else "488"
    font = Font(font_path)
    letters = open(os.path.join(HERE, "system-letters.svg")).read()
    letters = re.sub(r"<!--.*?-->\s*", "", letters, flags=re.S).strip()
    ink_bottom = BASE + 20 * K
    name = f"System{digits}"
    out = lambda kind: os.path.join(out_dir, f"system{digits}-{kind}.svg")

    placed, eights, hole, first_left, last_right = layout(font, digits, True)
    body, ext = blueprint(placed, eights, hole, digits)
    pad = 6
    left = min(first_left, ext["left"]) - pad
    right = max(last_right, ext["right"]) + pad
    top = ext["top"] - pad
    view = (left, top, right - left, ink_bottom + pad - top)
    open(out("blueprint-mark"), "w").write(svg(view, view[2] * 4, f"{name} Blueprint mark", body))
    top = min(top, -60)
    view = (-4, top, right + 4, 246 - top)
    open(out("blueprint-wordmark"), "w").write(
        svg(view, view[2] * 2, f"{name} Blueprint wordmark", f"{letters}\n  {body}"))

    placed, eights, hole, first_left, last_right = layout(font, digits, False)
    body, cut = solid(placed, eights, hole)
    top = BASE - 1510 * K - pad
    view = (first_left - pad, top, last_right - first_left + 2 * pad, ink_bottom + pad - top)
    open(out("solid-mark"), "w").write(svg(view, view[2] * 4, f"{name} Solid mark", body))
    view = (-4, top, last_right + pad + 4, BASE + 426 * K + pad - top)
    open(out("solid-wordmark"), "w").write(
        svg(view, view[2] * 2, f"{name} Solid wordmark", f"{letters}\n  {body}"))
    for kind, numerals, over in (("solid", body, cut), ("blueprint", outlined(placed, eights, hole), None)):
        dims, right = square_dimensions(eights, hole, over)
        view, stacked = square(letters, numerals + dims, first_left, right)
        open(out(f"{kind}-square"), "w").write(svg(view, 1024, f"{name} {kind.title()} square", stacked))
    print("wrote", out_dir, name)


if __name__ == "__main__":
    main()
