"""Drawing kit: hand-inked cartoon cel look, drawn fully in code.

Every line is a filled variable-width polygon (never an SVG stroke).
Every part reseeds its own RNG so it redraws identically on every frame.
"""
import hashlib
import io
import subprocess

import numpy as np
from PIL import Image

# ---------------------------------------------------------------- palette
INK = "#170b08"        # warm sepia-black
INK_FINE = "#4d140a"   # dark red for the finest strokes
COBALT = "#2f47a3"
COBALT_DK = "#1d2a66"  # shadow side of cobalt (sets only)
SKIN = "#b04c2c"       # one warm skin tone for the whole cast (orange-red)
SKIN_SH = "#7a2f1c"    # where something throws shade
SKIN_LT = "#d97650"    # where fat or bone catches light
LILAC = "#e3d4ee"      # the pale: eye whites, moon, plume, highlights
GOLD = "#e7a72c"       # accent 1: saffron wrap, brass, lamp flame
RED = "#c4261b"        # accent 2: blood, Lwanda's wrap
SALMON = "#e8866c"     # night-lit surfaces (warm family)
SKY_DAY = "#a9c3e6"    # pale day sky

PALETTE = [
    ("ink", INK), ("ink fine", INK_FINE), ("cobalt", COBALT), ("cobalt shade", COBALT_DK),
    ("skin", SKIN), ("skin shade", SKIN_SH), ("skin light", SKIN_LT),
    ("lilac", LILAC), ("gold", GOLD), ("red", RED), ("salmon (lit)", SALMON),
]


def rng(name):
    """Fixed RNG per part name: the same part always redraws identically."""
    h = int(hashlib.md5(name.encode()).hexdigest()[:8], 16)
    return np.random.default_rng(h)


# ---------------------------------------------------------------- geometry
def catmull(points, closed=False, per_seg=14):
    p = np.asarray(points, float)
    if len(p) < 2:
        return p
    if closed:
        p = np.vstack([p[-1], p, p[0], p[1]])
    else:
        p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    t = np.linspace(0, 1, per_seg, endpoint=False)[:, None]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        a = 2 * p1
        b = p2 - p0
        c = 2 * p0 - 5 * p1 + 4 * p2 - p3
        d = -p0 + 3 * p1 - 3 * p2 + p3
        out.append(0.5 * (a + b * t + c * t ** 2 + d * t ** 3))
    out = np.vstack(out)
    if not closed:
        out = np.vstack([out, p[-2]])
    return out


def _normals(c, closed=False):
    if closed:
        d = np.roll(c, -1, 0) - np.roll(c, 1, 0)
    else:
        d = np.gradient(c, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return n


def _smooth_noise(r, n, freq=3.0):
    """Low-frequency 1-D noise in [-1, 1] of length n."""
    k = max(2, int(freq) + 2)
    knots = r.uniform(-1, 1, k)
    x = np.linspace(0, k - 1, n)
    return np.interp(x, np.arange(k), knots)


def jitter(points, amount, r):
    p = np.asarray(points, float)
    return p + r.normal(0, amount, p.shape)


def path_d(poly, closed=True):
    s = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in poly)
    return s + (" Z" if closed else "")


# ---------------------------------------------------------------- ink
def ink(points, w=4.0, seed="ink", taper=(0.18, 0.18), swell=0.45,
        wobble=0.6, color=INK, opacity=1.0, smooth=True):
    """Dip-pen stroke as a filled polygon: swells with pressure, pointed ends."""
    r = rng(seed)
    c = catmull(points) if smooth and len(points) > 2 else np.asarray(points, float)
    if len(c) < 2:
        return ""
    seg = np.linalg.norm(np.diff(c, axis=0), axis=1)
    L = seg.sum()
    if L < 0.5:
        return ""
    # resample evenly
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(8, int(L / 2.0))
    ss = np.linspace(0, L, n)
    c = np.stack([np.interp(ss, s, c[:, 0]), np.interp(ss, s, c[:, 1])], 1)
    t = ss / L
    nrm = _normals(c)
    c = c + nrm * (_smooth_noise(r, n, 2 + L / 120) * wobble)[:, None]
    press = 1 - swell + swell * np.sin(np.pi * t) * (0.8 + 0.2 * _smooth_noise(r, n, 4))
    t0, t1 = taper
    env = np.ones(n)
    if t0 > 0:
        env = np.minimum(env, np.clip(t / t0, 0, 1) ** 0.7)
    if t1 > 0:
        env = np.minimum(env, np.clip((1 - t) / t1, 0, 1) ** 0.7)
    width = w * press * (0.12 + 0.88 * env)
    left = c + nrm * (width / 2)[:, None]
    right = c - nrm * (width / 2)[:, None]
    poly = np.vstack([left, right[::-1]])
    op = f' fill-opacity="{opacity}"' if opacity < 1 else ""
    return f'<path d="{path_d(poly)}" fill="{color}"{op}/>'


def ink_loop(points, w=4.0, seed="loop", wobble=0.5, color=INK, smooth=True):
    """Closed outline: a ring polygon of varying width (no tapers)."""
    r = rng(seed)
    c = catmull(points, closed=True) if smooth else np.asarray(points, float)
    n = len(c)
    nrm = _normals(c, closed=True)
    c = c + nrm * (_smooth_noise(r, n, 5) * wobble)[:, None]
    width = w * (0.75 + 0.35 * _smooth_noise(r, n, 7))
    outer = c + nrm * (width / 2)[:, None]
    inner = c - nrm * (width / 2)[:, None]
    d = path_d(outer) + " " + path_d(inner[::-1])
    return f'<path d="{d}" fill="{color}" fill-rule="evenodd"/>'


def blob(points, fill, seed="blob", jit=1.2, smooth=True, opacity=1.0):
    """Hand-cut flat fill."""
    r = rng(seed)
    p = jitter(points, jit, r)
    c = catmull(p, closed=True) if smooth else p
    op = f' fill-opacity="{opacity}"' if opacity < 1 else ""
    return f'<path d="{path_d(c)}" fill="{fill}"{op}/>'


def shape(points, fill, seed, w=4.0, jit=1.2, line=True, smooth=True):
    """Flat fill plus its ink outline, sharing the same hand-cut jitter."""
    r = rng(seed + ":j")
    p = jitter(points, jit, r)
    out = blob(p, fill, seed + ":f", jit=0, smooth=smooth)
    if line:
        out += ink_loop(p, w, seed + ":o", smooth=smooth)
    return out


def ellipse_pts(cx, cy, rx, ry, n=16, rot=0.0):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x, y = rx * np.cos(a), ry * np.sin(a)
    cr, sr = np.cos(rot), np.sin(rot)
    return np.stack([cx + x * cr - y * sr, cy + x * sr + y * cr], 1)


# ---------------------------------------------------------------- textures
def inside(poly, pts):
    """Ray-casting point-in-polygon for many points."""
    poly = np.asarray(poly, float)
    x, y = pts[:, 0], pts[:, 1]
    res = np.zeros(len(pts), bool)
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        cond = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi)
        res ^= cond
        j = i
    return res


def scatter_in(poly, n, seed, margin_poly=None):
    r = rng(seed)
    poly = np.asarray(poly, float)
    lo, hi = poly.min(0), poly.max(0)
    pts = r.uniform(lo, hi, (n * 4, 2))
    pts = pts[inside(catmull(poly, closed=True), pts)]
    return pts[:n], r


def ticks(poly, n, seed, length=7, w=1.8, angle=None, spread=0.5, color=INK):
    """Short tick marks (pores, stubble, grain) - never long hatching."""
    pts, r = scatter_in(poly, n, seed)
    out = []
    for i, (x, y) in enumerate(pts):
        a = (angle if angle is not None else r.uniform(0, np.pi)) + r.normal(0, spread)
        l = length * r.uniform(0.6, 1.2)
        dx, dy = np.cos(a) * l / 2, np.sin(a) * l / 2
        out.append(ink([(x - dx, y - dy), (x + dx, y + dy)], w, f"{seed}:{i}",
                       taper=(0.35, 0.35), wobble=0.1, color=color, smooth=False))
    return "".join(out)


def dots(poly, n, seed, rad=1.6, color=INK, opacity=1.0):
    pts, r = scatter_in(poly, n, seed)
    op = f' fill-opacity="{opacity}"' if opacity < 1 else ""
    return "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad * r.uniform(0.6, 1.3):.2f}" fill="{color}"{op}/>'
                   for x, y in pts)


def dash_rows(p0, p1, rows, gap, seed, dash=6, step=9, w=2.0, color=INK, bend=0.0):
    """Rows of small dashes along a direction (beads, fur, knit, weave)."""
    r = rng(seed)
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    u = d / L
    nrm = np.array([-u[1], u[0]])
    out = []
    for k in range(rows):
        off = nrm * (k * gap)
        m = int(L / step)
        for i in range(m):
            t = i / max(1, m - 1)
            c = p0 + d * t + off + nrm * bend * np.sin(np.pi * t) + r.normal(0, 0.6, 2)
            a = u * dash / 2
            out.append(ink([c - a, c + a], w, f"{seed}:{k}:{i}", taper=(0.3, 0.3),
                           wobble=0.1, color=color, smooth=False))
    return "".join(out)


def cracks(start, direction, length, seed, branches=3, w=2.2, color=INK, depth=0):
    """Branching crack lines (stone)."""
    r = rng(f"{seed}:{depth}")
    pts = [np.asarray(start, float)]
    a = np.arctan2(direction[1], direction[0])
    steps = 6
    for i in range(steps):
        a += r.normal(0, 0.45)
        pts.append(pts[-1] + np.array([np.cos(a), np.sin(a)]) * length / steps)
    out = ink(pts, w, f"{seed}:c{depth}", taper=(0.05, 0.5), wobble=0.3, color=color, smooth=False)
    if branches > 0 and depth < 2:
        for b in range(branches):
            k = r.integers(2, steps)
            na = a + r.choice([-1, 1]) * r.uniform(0.5, 1.1)
            out += cracks(pts[k], (np.cos(na), np.sin(na)), length * 0.45, f"{seed}:{b}",
                          branches=branches - 1, w=w * 0.7, color=INK_FINE, depth=depth + 1)
    return out


def sparkle(x, y, s, seed, color=LILAC):
    pts = [(x, y - s), (x + s * .18, y - s * .18), (x + s, y), (x + s * .18, y + s * .18),
           (x, y + s), (x - s * .18, y + s * .18), (x - s, y), (x - s * .18, y - s * .18)]
    return f'<path d="{path_d(pts)}" fill="{color}"/>'


# ---------------------------------------------------------------- render
def svg_doc(w, h, body, bg=None):
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}">{b}{body}</svg>')


def render(w, h, body, scale=1.0, bg=None):
    """Rasterise an SVG body to an RGBA PIL image via rsvg-convert."""
    svg = svg_doc(w, h, body, bg)
    out = subprocess.run(["rsvg-convert", "-z", str(scale), "-f", "png"],
                         input=svg.encode(), capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(out)).convert("RGBA")
