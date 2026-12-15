#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "numba", "pyyaml", "pillow"]
# ///
"""Draw parts and robots as SVG line drawings, from the models in the
League-Robotics/cad-cam-models repo.

    scripts/draw-parts.py ~/src/cad-cam-models            # everything
    scripts/draw-parts.py ~/src/cad-cam-models tilt-table # one drawing

Writes src/drawings/<name>.svg, its edges, and <name>.webp, its faces in each
piece's colour (and <name>-top, -front, -side for parts), and
src/drawings/index.json, which holds each drawing's scale and the position of
every piece, for dimensions and callouts. For parts it also writes
src/models/<name>.mesh, which the 3D view loads (see pack). Needs OpenSCAD.

Edges are drawn where two faces meet at an angle or where the surface turns
away, and only where a depth map says nothing is in front of them. Paths have
three classes: `o` outline, `e` edge of a printed piece, `b` edge of a bought
piece.
"""
import gzip, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image
from numba import njit

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'src' / 'drawings'
MODELS = ROOT / 'src' / 'models'
CACHE = ROOT / 'node_modules' / '.cache' / 'drawings'
OPENSCAD = os.environ.get('OPENSCAD') or shutil.which('openscad') or '/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD'

PARTS = ['gripper', 'cutebot-pro-cage', 'cute-cage', 'nezha-brick-cage', 'tilt-table', 'tilt-pan-9g',
         'huskylens-tray', 'line-follower-tray', 'l-bracket', 'raspberry-pi-frame', 'usb-battery-frame',
         'caster-drop-plate', 'tt-motor-case']
# The EV3 caster is someone else's model (CC BY-SA), so it is left out.
SKIP = {'caster'}

# Edges darken the colour under them; the outline is ink.
STYLE = ('<style>path{fill:none;stroke:#000;stroke-opacity:.55;stroke-width:.8;stroke-linecap:round;stroke-linejoin:round;'
         'vector-effect:non-scaling-stroke}.o{stroke:#1a1a1a;stroke-opacity:1;stroke-width:1.7}.b{stroke-width:.55}</style>')

CAGED = 'cutebots/stl/pro_cage'
GRIP = 'robots/stl/gripper'
# Whole robots: a folder of STL files, already in position.
ROBOTS = {
    'cutebot-pro-caged': dict(dir=CAGED, colors='cutebots/view/pro_cage.html', iso=[-1.0, 1.35, 0.8], printed=['cage'],
                              skip=['scan', 'caster', 'caster_ball', 'caster_hardware', 'under_dark', 'plating']),
    'nezha-gripper': dict(dir=GRIP, colors='robots/view/gripper.html', iso=[-1.0, -1.5, 0.85], skip=['caster', 'brick_socket_marks'],
                          printed=['frame', 'block', 'post', 'idler_arm', 'spline_arm', 'left_ext', 'right_ext',
                                   'top_plate', 'bottom_plate']),
}


def read_stl(path):
    b = Path(path).read_bytes()
    n = int.from_bytes(b[80:84], 'little')
    if len(b) == 84 + 50 * n:
        rec = np.frombuffer(b, dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')], offset=84)
        return rec['v'].astype(np.float64)
    v = re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)', b)
    return np.array(v, dtype=np.float64).reshape(-1, 3, 3)


def export(catalog, scad, defs):
    args = [f'{k}={json.dumps(v)}' for k, v in sorted(defs.items())]
    src = catalog / scad
    key = hashlib.sha256(json.dumps([scad, args, src.stat().st_mtime]).encode()).hexdigest()[:16]
    out = CACHE / f'{key}.stl'
    if not out.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([OPENSCAD, '--backend=manifold', '--export-format=binstl', '-o', str(out),
                            *[x for a in args for x in ('-D', a)], str(src)], capture_output=True, text=True)
        if r.returncode or not out.exists():
            sys.exit(f'{scad} {args} failed:\n{r.stderr[-1500:]}')
    return read_stl(out)


@njit(cache=True)
def zbuffer(tri, W, H):
    z = np.full((H, W), -1e18)
    for t in range(tri.shape[0]):
        ax, ay, az = tri[t, 0]; bx, by, bz = tri[t, 1]; cx, cy, cz = tri[t, 2]
        d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(d) < 1e-12:
            continue
        x0 = max(int(np.floor(min(ax, bx, cx))), 0); x1 = min(int(np.ceil(max(ax, bx, cx))), W - 1)
        y0 = max(int(np.floor(min(ay, by, cy))), 0); y1 = min(int(np.ceil(max(ay, by, cy))), H - 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) / d
                v = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) / d
                if u >= -1e-9 and v >= -1e-9 and u + v <= 1 + 1e-9:
                    q = az + u * (bz - az) + v * (cz - az)
                    if q > z[y, x]:
                        z[y, x] = q
    return z


@njit(cache=True)
def facets(tri, W, H):
    """Which triangle is in front at each pixel (-1 for none)."""
    z = np.full((H, W), -1e18)
    k = np.full((H, W), -1, np.int64)
    for t in range(tri.shape[0]):
        ax, ay, az = tri[t, 0]; bx, by, bz = tri[t, 1]; cx, cy, cz = tri[t, 2]
        d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(d) < 1e-12:
            continue
        x0 = max(int(np.floor(min(ax, bx, cx))), 0); x1 = min(int(np.ceil(max(ax, bx, cx))), W - 1)
        y0 = max(int(np.floor(min(ay, by, cy))), 0); y1 = min(int(np.ceil(max(ay, by, cy))), H - 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((x + .5 - ax) * (cy - ay) - (cx - ax) * (y + .5 - ay)) / d
                v = ((bx - ax) * (y + .5 - ay) - (x + .5 - ax) * (by - ay)) / d
                if u >= -1e-9 and v >= -1e-9 and u + v <= 1 + 1e-9:
                    q = az + u * (bz - az) + v * (cz - az)
                    if q > z[y, x]:
                        z[y, x] = q
                        k[y, x] = t
    return k


# Light from over the viewer's left shoulder, in (right, up, towards the viewer);
# src/scripts/viewer.ts shades the same way.
LIGHT = np.array([-0.35, 0.9, 1.0]) / np.linalg.norm([-0.35, 0.9, 1.0])


def shade(n):
    """Brightness of faces with these normals (in light space, facing the viewer)."""
    return 0.6 + 0.4 * np.clip(n @ LIGHT, 0, None)


def colour(hex_):
    return np.array([int(hex_[i:i + 2], 16) for i in (1, 3, 5)], float)


@njit(cache=True)
def visible(z, x, y, d, eps):
    """Is the point in front of the surface at any of the pixels around it?"""
    H, W = z.shape
    xi = int(round(x)); yi = int(round(y))
    for j in range(yi - 1, yi + 2):
        for i in range(xi - 1, xi + 2):
            if i < 0 or j < 0 or i >= W or j >= H or z[j, i] <= d + eps:
                return True
    return False


@njit(cache=True)
def on_outline(z, x, y, r):
    H, W = z.shape
    for k in range(16):
        a = k * np.pi / 8
        i = int(round(x + r * np.cos(a))); j = int(round(y + r * np.sin(a)))
        if i < 0 or j < 0 or i >= W or j >= H or z[j, i] < -1e17:
            return True
    return False


@njit(cache=True)
def label_spot(mine):
    """The pixel furthest from the edge of a region, and how far that is."""
    H, W = mine.shape
    d = np.zeros((H, W), np.int32)
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if mine[y, x]:
                d[y, x] = min(d[y - 1, x - 1], d[y - 1, x], d[y - 1, x + 1], d[y, x - 1]) + 1
    best = (0, 0, 0)
    for y in range(H - 2, 0, -1):
        for x in range(W - 2, 0, -1):
            if mine[y, x]:
                d[y, x] = min(d[y, x], min(d[y + 1, x - 1], d[y + 1, x], d[y + 1, x + 1], d[y, x + 1]) + 1)
                if d[y, x] > best[2]:
                    best = (x, y, d[y, x])
    return best


SHARP = np.cos(np.radians(24))


def topology(t):
    """Weld a mesh. Returns its vertices, faces and face normals, its edges as
    vertex pairs with the two faces each one joins, and the edges that don't
    join exactly two faces."""
    key = np.round(t.reshape(-1, 3) / 2e-3).astype(np.int64)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    f = inv.reshape(-1, 3)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    ln = np.linalg.norm(n, axis=1)
    ok = (ln > 1e-9) & (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])
    f, n = f[ok], n[ok] / ln[ok, None]
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    face = np.tile(np.arange(len(f)), 3)
    e = np.sort(e, axis=1)
    order = np.lexsort((e[:, 1], e[:, 0]))
    e, face = e[order], face[order]
    start = np.flatnonzero(np.r_[True, np.any(e[1:] != e[:-1], axis=1)])
    count = np.diff(np.r_[start, len(e)])
    two = start[count == 2]
    return uniq * 2e-3, f, n, e[two], face[two], face[two + 1], e[start[count != 2]]


def feature_edges(t, view):
    """The sharp and turning edges of a mesh: (n, 2, 3), facing the viewer."""
    v, f, n, e, a, b, odd = topology(t)
    facing = n @ view
    sharp = np.sum(n[a] * n[b], axis=1) < SHARP
    fa, fb = facing[a] > 1e-4, facing[b] > 1e-4
    return v[np.concatenate([e[(sharp & (fa | fb)) | (fa != fb)], odd])]


def squash(table):
    flat = table.T.reshape(-1).astype(np.int64)
    d = np.diff(flat, prepend=0)
    d = np.where(d < 0, -2 * d - 1, 2 * d).astype('<u4')      # small numbers, either sign
    return d.view(np.uint8).reshape(-1, 4).T.tobytes()


def pack(name, pieces, view, colors):
    """Write a model for the 3D view: gzip of a JSON header (length first, as a
    uint32) and then, for each piece, its
      vertices  3 columns, in steps of `q` mm from the centre of the model
      faces     3 columns
      sharp     2 columns, edges that are always drawn
      soft      4 columns, edges of curved surfaces: the edge, and the far
                corner of the face on each side. Drawn only when both corners
                are on the same side of it on screen, where the surface turns away.
    Each table is int32, stored to compress well: column by column, each number
    as its difference from the one before, all the low bytes first.
    """
    allp = np.concatenate([t.reshape(-1, 3) for _, t, _ in pieces])
    lo, hi = allp.min(0), allp.max(0)
    centre = (lo + hi) / 2
    q = float((hi - lo).max() / 2 / 32000)
    head, body = [], b''
    for pid, t, bought in pieces:
        v, f, n, e, a, b, odd = topology(t)
        dot = np.sum(n[a] * n[b], axis=1)
        sharp = np.concatenate([e[dot < SHARP], odd])
        s = (dot >= SHARP) & (dot < np.cos(np.radians(.5)))
        far = [f[k[s]].sum(1) - e[s].sum(1) for k in (a, b)]
        soft = np.column_stack([e[s], *far])
        vq = np.round((v - centre) / q)
        head.append(dict(id=pid, bought=bought, color=colors.get(pid, '#c8c8c8'), vertices=len(vq), faces=len(f), sharp=len(sharp), soft=len(soft)))
        # the order of rows carries nothing, so sort them
        body += b''.join(squash(x[np.lexsort(x.T[::-1])] if i else x) for i, x in enumerate((vq, f, sharp, soft)))
    view = np.array(view, float)
    h = json.dumps(dict(q=q, radius=round(float(np.linalg.norm(allp - centre, axis=1).max()), 2),
                        view=(view / np.linalg.norm(view)).round(4).tolist(), pieces=head)).encode()
    h += b' ' * (-len(h) % 4)
    MODELS.mkdir(parents=True, exist_ok=True)
    data = gzip.compress(len(h).to_bytes(4, 'little') + h + body, 9, mtime=0)
    (MODELS / f'{name}.mesh').write_bytes(data)
    print(f'{name}: {sum(p["faces"] for p in head)} faces, {len(data) // 1024} KB')


def chain(segs):
    """Join segments that share ends into polylines, on an integer grid."""
    ends = {}
    segs = {tuple(sorted((tuple(a), tuple(b)))) for a, b in segs if tuple(a) != tuple(b)}
    for s in segs:
        for p in s:
            ends.setdefault(p, set()).add(s)
    lines = []
    while segs:
        s = segs.pop()
        for p in s:
            ends[p].discard(s)
        line = list(s)
        for _ in range(2):
            while True:
                p = line[-1]
                nxt = ends.get(p)
                if not nxt:
                    break
                d = np.subtract(line[-1], line[-2])
                def turn(q):
                    o = np.subtract(q[0] if q[1] == p else q[1], p)
                    return -np.dot(d, o) / (np.linalg.norm(d) * np.linalg.norm(o))
                q = min(nxt, key=turn)
                if turn(q) > -0.5:
                    break
                segs.discard(q)
                for r in q:
                    ends[r].discard(q)
                line.append(q[0] if q[1] == p else q[1])
            line.reverse()
        lines.append(simplify(line))
    return lines


def simplify(p, tol=0.6):
    if len(p) < 3:
        return p
    a, b = np.array(p[0], float), np.array(p[-1], float)
    q = np.array(p, float)
    d = b - a
    L = np.hypot(*d)
    dist = np.hypot(*(q - a).T) if L < 1e-9 else np.abs(d[0] * (q[:, 1] - a[1]) - d[1] * (q[:, 0] - a[0])) / L
    i = int(dist.argmax())
    if dist[i] <= tol:
        return [p[0], p[-1]]
    return simplify(p[:i + 1], tol)[:-1] + simplify(p[i:], tol)


def draw(name, pieces, view, colors, up=(0, 0, 1), width=1000, title=''):
    """pieces: [(id, triangles, bought)]; colors: id -> '#rrggbb'. Returns the
    index entry, the SVG and the WebP of the faces."""
    view = np.array(view, float); view /= np.linalg.norm(view)
    right = np.cross(up, view); right /= np.linalg.norm(right)
    upv = np.cross(view, right)
    M = np.stack([right, -upv, view], axis=1)
    allp = np.concatenate([t.reshape(-1, 3) for _, t, _ in pieces]) @ M
    lo, hi = allp.min(0), allp.max(0)
    size = hi - lo
    s = min(width / size[0], width / size[1])     # drawing units per mm
    pad = 4
    up_px = 2                                     # depth-map pixels per drawing unit
    W = int(np.ceil((size[0] * s + 2 * pad) * up_px)); H = int(np.ceil((size[1] * s + 2 * pad) * up_px))

    def project(p):
        q = p @ M
        return np.stack([((q[..., 0] - lo[0]) * s + pad) * up_px, ((q[..., 1] - lo[1]) * s + pad) * up_px, q[..., 2]], -1)

    z = zbuffer(np.concatenate([project(t) for _, t, _ in pieces]), W, H)
    fill = faces(pieces, colors, project, M, W, H, up_px)
    eps = 2.2 / (s * up_px) + 0.02
    groups = {'o': [], 'e': [], 'b': []}
    anchors = {}
    for pid, t, bought in pieces:
        e = project(feature_edges(t, view))
        for a, b in e:
            L = np.hypot(b[0] - a[0], b[1] - a[1])
            if L < 0.7:
                continue
            k = max(2, int(L / 2) + 1)
            f = np.linspace(0, 1, k)
            pts = a + (b - a) * f[:, None]
            vis = np.array([visible(z, p[0], p[1], p[2], eps) for p in pts])
            i = 0
            while i < k:
                if not vis[i]:
                    i += 1; continue
                j = i
                while j + 1 < k and vis[j + 1]:
                    j += 1
                if j > i and (j - i + 1 == k or (j - i) * L / (k - 1) > 3):
                    m = pts[(i + j) // 2]
                    cls = 'o' if on_outline(z, m[0], m[1], 4) else ('b' if bought else 'e')
                    seg = (np.round(pts[i, :2] * 5 / up_px).astype(int).tolist(), np.round(pts[j, :2] * 5 / up_px).astype(int).tolist())
                    groups[cls].append(seg)
                i = j + 1
        # where a callout can point: the middle of the piece's largest visible patch
        if len(pieces) > 1:
            x, y, r = label_spot((z > -1e17) & (zbuffer(project(t), W, H) >= z - 0.01))
            anchors[pid] = [round(x / up_px, 1), round(y / up_px, 1)] if r >= 6 else None
        else:
            anchors[pid] = None
    paths = []
    for cls in 'beo':
        d = ''
        for line in chain(groups[cls]):
            pts = np.array(line)
            closed = len(pts) > 3 and (pts[0] == pts[-1]).all()
            d += 'M%d %d' % tuple(pts[0]) + 'l' + ' '.join('%d %d' % tuple(x) for x in np.diff(pts[:-1] if closed else pts, axis=0)) + ('z' if closed else '')
        if d:
            paths.append(f'<path class="{cls}" d="{d.replace(" -", "-")}"/>')
    w, h = W / up_px, H / up_px
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}">{STYLE}<g transform="scale(.2)">' + ''.join(paths) + '</g></svg>\n'
    entry = {'w': w, 'h': h, 'pad': pad, 'scale': round(s, 4), 'mm': [round(float(x), 1) for x in size[:2]], 'anchors': anchors}
    return entry, svg, fill


def faces(pieces, colors, project, M, W, H, up_px):
    """The faces, each piece in its colour and shaded by which way it faces, at
    the drawing's size (the depth map is drawn larger, and scaled down)."""
    tri = np.concatenate([t for _, t, _ in pieces])
    rgb = np.concatenate([np.repeat(colour(colors.get(pid, '#c8c8c8'))[None], len(t), 0) for pid, t, _ in pieces])
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) @ M
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    n[n[:, 2] < 0] *= -1
    n[:, 1] *= -1                     # M's second axis points down the page
    lit = np.clip(rgb * shade(n)[:, None], 0, 255)
    k = facets(project(tri), W, H)
    img = np.zeros((H, W, 4), np.uint8)
    img[k >= 0, :3] = lit[k[k >= 0]].round()
    img[k >= 0, 3] = 255
    pic = Image.fromarray(img, 'RGBA').resize((round(W / up_px), round(H / up_px)), Image.LANCZOS)
    buf = __import__('io').BytesIO()
    pic.save(buf, 'WEBP', quality=88, method=6)
    return buf.getvalue()


def write(name, drawn):
    entry, svg, fill = drawn
    (OUT / f'{name}.svg').write_text(svg)
    (OUT / f'{name}.webp').write_bytes(fill)
    return entry


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    catalog = Path(sys.argv[1]).expanduser().resolve()
    only = sys.argv[2:]
    OUT.mkdir(parents=True, exist_ok=True)
    idx_file = OUT / 'index.json'
    index = json.loads(idx_file.read_text()) if idx_file.exists() else {}
    for slug in PARTS:
        if only and slug not in only:
            continue
        text = (catalog / 'website/content/parts' / f'{slug}.md').read_text()
        model = yaml.safe_load(text.split('---')[1])['model']
        pieces, printed, colors = [], [], {}
        for p in model['pieces']:
            if p['id'] in SKIP or p.get('mode') in ('off', 'ghost'):
                continue
            t = export(catalog, p['scad'], p.get('set', {})) if 'scad' in p else read_stl(catalog / p['stl'])
            pieces.append((p['id'], t, bool(p.get('bought'))))
            colors[p['id']] = p.get('color', '#c8c8c8')
        printed = [p for p in pieces if not p[2]]
        index[slug] = write(slug, draw(slug, pieces, model.get('iso', [-1, -1.4, .95]), colors))
        size = np.concatenate([t.reshape(-1, 3) for _, t, _ in printed])
        pack(slug, pieces, model.get('iso', [-1, -1.4, .95]), colors)
        index[slug]['size'] = [round(float(x), 1) for x in size.max(0) - size.min(0)]
        # Of each pair of opposite views, keep the one with more to see.
        for v, u, sides in (('top', (0, 1, 0), {'Top': (0, 0, 1), 'Underneath': (0, 0, -1)}),
                            ('front', (0, 0, 1), {'Front': (0, -1, 0), 'Back': (0, 1, 0)}),
                            ('side', (0, 0, 1), {'Right side': (1, 0, 0), 'Left side': (-1, 0, 0)})):
            name, best = f'{slug}-{v}', None
            for label, d in sides.items():
                entry, svg, fill = draw(name, printed, d, colors, u, width=500)
                if best is None or len(svg) > 1.1 * len(best[1]):
                    best = ({**entry, 'label': label}, svg, fill)
            index[name] = write(name, best)
    for slug, r in ROBOTS.items():
        if only and slug not in only:
            continue
        pieces = [(f.stem, read_stl(f), f.stem not in r['printed'])
                  for f in sorted((catalog / r['dir']).glob('*.stl')) if f.stem not in r['skip']]
        # the colours the catalog's own viewer for this robot uses
        colors = dict(re.findall(r'\["([a-z_]+)", ?"(#[0-9a-fA-F]{6})"\]', (catalog / r['colors']).read_text()))
        index[slug] = write(slug, draw(slug, pieces, r['iso'], colors, width=1400))
        pack(slug, pieces, r['iso'], colors)
    idx_file.write_text(json.dumps(index, indent=1, sort_keys=True) + '\n')


main()
