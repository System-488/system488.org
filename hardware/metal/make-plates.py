#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["ezdxf"]
# ///
"""Write DXFs (mm) for the bolt-on metal plates: each part alone, and whole
sheets of parts held in place by small tabs.

    hardware/metal/make-plates.py [--tab 0.8]
"""
import argparse, math
from pathlib import Path
import ezdxf

P = 8.0           # grid pitch
HOLE = 4.95       # clears a #10 screw (4.83)
R = 5.75          # half the plate width (11.5 wide)
WEB = 4.0         # metal left between neighbouring parts
MARGIN = 10.0     # border of the sheet
IN = 25.4
OUT = Path(__file__).resolve().parent

rad = math.radians
def pol(c, r, a): return (c[0] + r*math.cos(rad(a)), c[1] + r*math.sin(rad(a)))

# An outline is a counter-clockwise list of ('L', p, q) and ('A', c, r, a0, a1).
# A tab is (segment index, fraction along it).

def hull(pts):
    """Outline R away from a convex counter-clockwise polygon (or a segment)."""
    n, segs = len(pts), []
    ang = [math.degrees(math.atan2(pts[(i+1) % n][1]-pts[i][1], pts[(i+1) % n][0]-pts[i][0])) - 90 for i in range(n)]
    for i in range(n):
        a0, a1 = ang[i-1], ang[i]
        while a1 <= a0: a1 += 360
        segs.append(('A', pts[i], R, a0, a1))
        segs.append(('L', pol(pts[i], R, a1), pol(pts[(i+1) % n], R, a1)))
    return segs

def brace():
    """Diagonal brace: closes a right angle 5 units along each leg."""
    d = 5 * P * math.sqrt(2)
    pts = [(0, 0), (d, 0)]
    return hull(pts), pts, [(0, .5), (2, .5)]

def corner():
    """90 degree corner plate, 5 holes along each leg."""
    n = 4
    holes = [(i*P, 0) for i in range(n+1)] + [(0, i*P) for i in range(1, n+1)]
    return hull([(0, 0), (n*P, 0), (0, n*P)]), holes, [(1, .5), (3, .5), (5, .5)]

def bend45():
    """45 degree bend plate: a corner hole and 3 more along each arm."""
    n, al, ar = 3, 202.5, -22.5           # arms, 135 degrees apart
    v, l, r = (0, 0), pol((0, 0), n*P, al), pol((0, 0), n*P, ar)
    inner = (0, -R / math.cos(rad(22.5)))
    segs = [('L', inner, pol(r, R, ar-90)), ('A', r, R, ar-90, ar+90),
            ('L', pol(r, R, ar+90), pol(v, R, 67.5)), ('A', v, R, 67.5, 112.5),
            ('L', pol(v, R, 112.5), pol(l, R, 112.5)), ('A', l, R, 112.5, 292.5),
            ('L', pol(l, R, 292.5), inner)]
    holes = [v] + [pol(v, i*P, a) for a in (al, ar) for i in range(1, n+1)]
    return segs, holes, [(1, .5), (5, .5)]

PARTS = {'bend-45': bend45, 'corner-90': corner, 'brace-45': brace}

def move(part, dx, dy, turn=False):
    segs, holes, tabs = part
    s = -1 if turn else 1
    f = lambda p: (s*p[0]+dx, s*p[1]+dy)
    g = [('L', f(a[1]), f(a[2])) if a[0] == 'L' else
         ('A', f(a[1]), a[2], a[3]+180*turn, a[4]+180*turn) for a in segs]
    return g, [f(h) for h in holes], tabs

def length(s): return math.dist(s[1], s[2]) if s[0] == 'L' else s[2]*rad(s[4]-s[3])

def split(segs, tabs, w):
    """Leave a gap of w at each tab."""
    out = []
    for i, s in enumerate(segs):
        t = next((f for j, f in tabs if j == i), None)
        if t is None or not w: out.append(s); continue
        h = w / 2 / length(s)
        if s[0] == 'L':
            at = lambda u: (s[1][0]+(s[2][0]-s[1][0])*u, s[1][1]+(s[2][1]-s[1][1])*u)
            out += [('L', s[1], at(t-h)), ('L', at(t+h), s[2])]
        else:
            at = lambda u: s[3]+(s[4]-s[3])*u
            out += [('A', s[1], s[2], s[3], at(t-h)), ('A', s[1], s[2], at(t+h), s[4])]
    return out

class Drawing:
    def __init__(self):
        self.doc = ezdxf.new('R2010', units=4); self.doc.header['$MEASUREMENT'] = 1
        self.m = self.doc.modelspace(); self.cut = 0.0; self.pierces = 0
    def add(self, part, tab=0):
        segs, holes, tabs = part
        for s in split(segs, tabs, tab):
            self.cut += length(s)
            if s[0] == 'L': self.m.add_line(s[1], s[2])
            else: self.m.add_arc(s[1], s[2], s[3] % 360, s[4] % 360)
        for h in holes: self.m.add_circle(h, HOLE/2); self.cut += math.pi*HOLE
        self.pierces += len(holes) + (len(tabs) if tab else 1)
    def rect(self, w, h):
        c = [(0, 0), (w, 0), (w, h), (0, h)]
        for a, b in zip(c, c[1:]+c[:1]): self.m.add_line(a, b)
        self.cut += 2*(w+h); self.pierces += 1
    def save(self, name): self.doc.saveas(OUT / name)

def bands(w, sets):
    """Place `sets` of each part in three bands; return placements and height."""
    out, y, use = [], MARGIN, w - 2*MARGIN
    c = math.cos(rad(22.5))
    # bends: chevrons stacked upward
    bw = 2*(3*P*c + R); drop = 3*P*math.sin(rad(22.5)) + R
    cols = int((use+WEB)//(bw+WEB)); pitch = (2*R+WEB)/c; rows = math.ceil(sets/cols)
    for k in range(sets):
        out.append(('bend-45', MARGIN+bw/2+(k % cols)*(bw+WEB), y+drop+(k//cols)*pitch, False))
    y += drop + (rows-1)*pitch + R + WEB
    # corners: pairs, long sides facing
    s = 4*P; gap = (2*R+WEB)*math.sqrt(2)  # along x between the two long sides
    pw = s + gap + 2*R; ph = s + 2*R; step = pw + WEB
    cols = int((use+WEB)//step); rows = math.ceil(sets/(2*cols))
    for k in range(sets):
        i = k//2; x0 = MARGIN+R+(i % cols)*step; y0 = y+R+(i//cols)*(ph+WEB)
        out.append(('corner-90', x0+(s+gap if k % 2 else 0), y0+(s if k % 2 else 0), bool(k % 2)))
    y += rows*(ph+WEB)
    # braces
    d = 5*P*math.sqrt(2); lw = d+2*R
    cols = int((use+WEB)//(lw+WEB)); rows = math.ceil(sets/cols)
    for k in range(sets):
        out.append(('brace-45', MARGIN+R+(k % cols)*(lw+WEB), y+R+(k//cols)*(2*R+WEB), False))
    return out, y + rows*(2*R+WEB) - WEB + MARGIN

def sheet(wi, hi, tab):
    w, h = wi*IN, hi*IN; n = 1
    while bands(w, n+1)[1] <= h: n += 1
    d = Drawing(); d.rect(w, h)
    for name, x, y, t in bands(w, n)[0]: d.add(move(PARTS[name](), x, y, t), tab)
    d.save(f'sheet-{wi}x{hi}.dxf')
    print(f'sheet {wi}x{hi} in: {n} of each, {3*n} parts, cut {d.cut/1000:.1f} m, {d.pierces} pierces')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--tab', type=float, default=0.8); a = ap.parse_args()
    for name, f in PARTS.items():
        d = Drawing(); d.add(f()); d.save(f'{name}.dxf'); print(f'{name}: cut {d.cut:.0f} mm')
    for wi, hi in ((12, 12), (24, 12), (24, 24), (24, 48)): sheet(wi, hi, a.tab)
