"""Rebuild the pure vector assembly beneath the TeX labels in Fig. 2."""

import json
import math
from collections import defaultdict

import numpy as np
import shapely as sh
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


def dot(a, b):
    return np.einsum("ij,ij->i", a, b)


def normals(p):
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    return n / np.linalg.norm(n, axis=1, keepdims=True)


def visible_surfaces(x, f, oid, names):
    # Screen y is down. Front-facing surfaces have a negative z normal.
    n = normals(x[f])
    ok = n[:, 2] < -1.0e-8
    f, n, oid = f[ok], n[ok], oid[ok]
    t = x[f]
    bias = dot(n, t[:, 0])
    tri = sh.polygons(t[:, :, :2])
    spatial = sh.STRtree(tri)
    print("Front triangles", len(t), flush=True)
    # Form continuous surface patches for smooth sides, helical wire and blades.
    patch = np.arange(len(t))

    def root(i):
        while patch[i] != i:
            patch[i] = patch[patch[i]]
            i = patch[i]
        return i

    edge = {}
    rim = []
    for i, (a, b, c) in enumerate(f):
        for v, w in [(a, b), (b, c), (c, a)]:
            pair = min(v, w), max(v, w)
            j = edge.pop(pair, None)
            if j is None:
                edge[pair] = i
            elif n[i] @ n[j] > 0.847:
                patch[root(i)] = root(j)
            else:
                rim.append(pair)
    patch = np.array([root(i) for i in range(len(t))])
    branches = x[np.array(rim + list(edge))][:, :, :2]
    print("Patches, segments", len(np.unique(patch)), len(branches), flush=True)
    # Add curves at joints where one solid enters another.
    left, right = spatial.query(tri)
    mx = t.max(1)
    mn = t.min(1)
    mask = (
        (left < right)
        & (oid[left] != oid[right])
        & (mx[left, 2] > mn[right, 2] + 1e-6)
        & (mx[right, 2] > mn[left, 2] + 1e-6)
    )
    a, b = left[mask], right[mask]

    def plane_test(a, b):
        return np.einsum("ijk,ik->ij", t[a], n[b]) - bias[b, None]

    da, db = plane_test(a, b), plane_test(b, a)
    keep = (da.max(1) > 1e-7) & (da.min(1) < -1e-7) & (db.max(1) > 1e-7) & (db.min(1) < -1e-7)
    a, b = a[keep], b[keep]

    def section(p, dist):
        s = np.where(dist > 0, 1, -1)
        ii, jj = np.where(s != np.roll(s, -1, axis=1))
        kk = (jj + 1) % 3
        alpha = dist[ii, jj] / (dist[ii, jj] - dist[ii, kk])
        return (p[ii, jj] + (p[ii, kk] - p[ii, jj]) * alpha[:, None]).reshape(-1, 2, 3)

    if len(a):
        aa = section(t[a], da[keep])
        bb = section(t[b], db[keep])
        v = aa[:, 1] - aa[:, 0]
        u0 = dot(bb[:, 0] - aa[:, 0], v) / dot(v, v)
        u1 = dot(bb[:, 1] - aa[:, 0], v) / dot(v, v)
        u = np.maximum(0, np.minimum(u0, u1))
        w = np.minimum(1, np.maximum(u0, u1))
        both = np.stack([aa[:, 0] + v * u[:, None], aa[:, 0] + v * w[:, None]], axis=1)
        branches = np.concatenate([branches, both[w - u > 1e-7, :, :2]])
    print("Cut segments", len(branches) - len(rim) - len(edge), flush=True)
    # Split at crossings. Sample each closed region against the full camera-depth mesh.
    mesh = sh.union_all(sh.linestrings(branches), grid_size=0.001)
    pieces = sh.get_parts(sh.polygonize(sh.get_parts(mesh)))
    pieces = pieces[sh.area(pieces) > 0.000002]
    sample = sh.point_on_surface(pieces)
    xy = sh.get_coordinates(sample)
    i, j = spatial.query(sample, predicate="within")
    z = (bias[j] - dot(xy[i], n[j, :2])) / n[j, 2]
    zorder = np.lexsort((z, i))
    i, j = i[zorder], j[zorder]
    closest = np.full(len(pieces), -1, dtype=int)
    last = np.r_[i[1:] != i[:-1], True]
    closest[i[last]] = j[last]
    print("Planar faces", len(pieces), "empty", sum(closest < 0), flush=True)

    def group_by(key):
        groups = defaultdict(list)
        for k, p in zip(key, pieces):
            if k >= 0:
                groups[k].append(p)
        return {k: sh.union_all(pp, grid_size=0.001) for k, pp in groups.items()}

    # Build shared boundaries once. Thick silhouettes, medium object boundaries and fine creases.
    surfaces = group_by(np.where(closest >= 0, patch[closest], -1))
    objects = group_by(np.where(closest >= 0, oid[closest], -1))
    entire = sh.union_all(list(objects.values()), grid_size=0.001)

    def outline(g):
        return sh.union_all([p.boundary for p in g.values()], grid_size=0.001)

    def lines(geom):
        return [x.simplify(0.045) for x in sh.get_parts(sh.line_merge(geom)) if x.length > 0.38]

    bounds = outline(objects)
    creases = lines(outline(surfaces).difference(bounds))
    seams = lines(bounds.difference(entire.boundary))
    bold = lines(entire.boundary)
    print("Paths:", len(bold), len(seams), len(creases), flush=True)
    # A helix can occlude itself even when both visible pieces belong to the same patch.
    # Retain only the forward lip at a fold, clipping each silhouette segment against
    # the projected front triangles, including the centre rod and the mounting seats.
    wire = np.array([e for e, j in edge.items() if names[oid[j]][1].startswith("06")])
    q = x[wire]
    seg = sh.linestrings(q[:, :, :2])
    ai, bi = spatial.query(seg)
    aa = q[ai]
    tt = t[bi]

    def clip_eval(pt):
        diff = pt[:, None, :2] - tt[:, :, :2]
        edges = np.roll(tt[:, :, :2], -1, axis=1) - tt[:, :, :2]
        inside = diff[:, :, 0] * edges[:, :, 1] - diff[:, :, 1] * edges[:, :, 0]
        front = (dot(pt, n[bi]) - bias[bi]) / (-n[bi, 2])
        return np.column_stack((inside, front - 0.0001))

    lo = clip_eval(aa[:, 0])
    hi = clip_eval(aa[:, 1])
    dv = hi - lo
    a0 = -lo / np.where(abs(dv) < 1e-12, 1, dv)
    start = np.maximum(0, np.max(np.where(dv > 1e-12, a0, -1), axis=1))
    end = np.minimum(1, np.min(np.where(dv < -1e-12, a0, 2), axis=1))
    valid = (start + 1.0e-6 < end) & (~np.any((np.abs(dv) <= 1e-12) & (lo < -1.0e-9), axis=1))
    off = defaultdict(list)
    for ii, p0, p1 in zip(ai[valid], start[valid], end[valid]):
        off[ii].append((p0, p1))
    wireparts = []
    for ir, (p, q1) in enumerate(q[:, :, :2]):
        begin = 0
        for t0, t1 in sorted(off[ir]) + [(1, 1)]:
            if t0 - begin > 1.0e-6:
                wireparts.append([p + begin * (q1 - p), p + t0 * (q1 - p)])
            begin = max(begin, t1)
    vis = sh.union_all(sh.linestrings(wireparts), grid_size=0.001)
    folds = lines(vis.difference(bounds.buffer(0.10)))
    print("Fold paths:", len(folds), sum(g.length for g in folds), flush=True)
    return objects, bold, seams, creases, folds


def draw(mesh):
    names = json.loads(str(mesh["objects"]))
    objects, bold, seams, creases, folds = visible_surfaces(
        mesh["X"], mesh["F"], mesh["ids"], names
    )
    width, height = mesh["size"]
    # This layer contains paths only. A dynamic initial face prevents ReportLab
    # from inserting an unused, unembedded Helvetica resource on the page.
    pdfmetrics.registerFont(TTFont("Drawing", "Vera.ttf"))
    pdf = canvas.Canvas(
        "landing_assembly.pdf",
        pagesize=(width / 4, height / 4),
        pageCompression=1,
        invariant=1,
        initialFontName="Drawing",
    )
    pdf.setTitle("Landing system | Orthographic assembly")
    pdf.setAuthor("Figure 2")
    pdf.transform(0.25, 0, 0, -0.25, 0, height / 4)
    pdf.setLineCap(1)
    pdf.setLineJoin(1)
    pdf.setFillColor(HexColor("#ffffff"))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    def paint(paths, color, weight=None):
        paths = [p for p in paths if len(p) > 1]
        for start in range(0, len(paths), 120):
            pp = pdf.beginPath()
            for pts in paths[start : start + 120]:
                pp.moveTo(*pts[0])
                for p in pts[1:]:
                    pp.lineTo(*p)
                if weight is None or pts[-1] == pts[0]:
                    pp.close()
            if weight is None:
                pdf.setFillColor(HexColor(color))
            else:
                pdf.setStrokeColor(HexColor(color))
                pdf.setLineWidth(weight)
            pdf.drawPath(pp, fill=weight is None, stroke=weight is not None, fillMode=0)

    ink = "#101010"
    # Numbered materials in assembly.blend distinguish foot pads, springs and collars.
    fills = {"07": ink, "08": ink, "05": ink, "06": "#e9e9e9", "04": "#f3f3f3"}
    for i, region in objects.items():
        title, material = names[i]
        color = fills.get(material[:2])
        if "shoe fastener" in title.lower() or "Bracket fastener" in title:
            color = "#606060"
        if color:
            polygons = []
            for p in sh.get_parts(region):
                if isinstance(p, sh.Polygon) and p.area > 0.015:
                    polygons.append(list(p.exterior.coords))
                    polygons.extend(list(h.coords) for h in p.interiors)
            paint(polygons, color)

    # Dashed surface marks use the four transforms of the contact circles.
    rings = []
    for ax in mesh["axes"]:
        for i in range(14):
            theta = np.linspace(0.02, 0.29, 7) + i * 2 * math.pi / 14
            points = ax @ np.stack(
                [1.405 * np.cos(theta), 1.405 * np.sin(theta), np.ones(len(theta))]
            )
            rings.append(points.T.tolist())
    paint(rings, "#898989", 2.85)

    def curves(g):
        return [list(p.coords) for p in g if p.length > 0.65]

    # Distinguish the long edges of the two plates from internal detail.
    plate = [c for c in creases if c.bounds[1] > 1100 and c.length > 400]
    paint(curves([c for c in creases if c not in plate]), ink, 1.98)
    paint(curves(plate), ink, 2.62)
    paint(curves(folds), ink, 2.15)
    paint(curves(seams), ink, 2.61)
    paint(curves(bold), ink, 3.82)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    # Keep compressed PDF streams binary instead of wrapping them in ASCII85.
    rl_config.useA85 = 0
    with np.load("camera_mesh.npz") as mesh:
        draw(mesh)
