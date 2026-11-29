"""Hand-inked cel kit: every mark is a filled polygon, never an SVG stroke.

Coordinates are in 'design px' (1080-wide frame scale). Parts are rendered at
2x through the SVG viewBox.
"""
import math, random, subprocess, os, hashlib, io
import numpy as np
from PIL import Image

# ---------------------------------------------------------------- palette
# Locked palette for "Garbo".  Five story colours + derived tones.
PAL = dict(
    cobalt='#3d4ba6',  cobalt_d='#2a3278', cobalt_dd='#1e2458', cobalt_l='#6372c4', peri='#8d97d8',
    skin='#f2907c',    skin_d='#d66a5c',   skin_l='#fbb8a2',
    cream='#f3e4bb',   cream_d='#d8c493',  cream_l='#fbf3dc',
    gold='#e9b52f',    gold_d='#bf8a1c',   gold_l='#f7d872',
    red='#c9382c',     red_d='#93231c',    red_l='#e5644f',
    lilac='#e3d6f2',   lilac_d='#b9a9d6',
    ink='#170b08',     ink_r='#4d140a',
    black='#1c100c',   salmon='#f59a83',  salmon_l='#fbc2a6',
)
INK = PAL['ink']; INKR = PAL['ink_r']

# ---------------------------------------------------------------- rng

class R:
    """Deterministic per-part RNG.  Reseed at the start of every body part."""
    r = random.Random(0)

def seed(name):
    h = int(hashlib.md5(str(name).encode()).hexdigest()[:8], 16)
    R.r = random.Random(h)

def rnd(a=0.0, b=1.0):
    return R.r.uniform(a, b)

def gauss(s=1.0):
    return R.r.gauss(0, s)

# ---------------------------------------------------------------- geometry

def catmull(pts, n=None, closed=False, step=2.5):
    P = [np.array(p, float) for p in pts]
    if len(P) < 2:
        return np.array(P)
    if closed:
        P = [P[-1]] + P + [P[0], P[1]]
    else:
        P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        seg = np.linalg.norm(p2 - p1)
        k = n if n else max(2, int(seg / step))
        for j in range(k):
            t = j / k
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-2])
    return np.array(out)


def _normals(c):
    d = np.gradient(c, axis=0)
    l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    d = d / l
    return np.stack([-d[:, 1], d[:, 0]], 1)


def _noise1(n, freq=3.0, oct=2):
    """smooth 1-D noise in [-1,1] using random sines (deterministic via R)."""
    t = np.linspace(0, 1, n)
    v = np.zeros(n)
    amp = 1.0
    for o in range(oct):
        f = freq * (2 ** o) * rnd(0.7, 1.3)
        v += amp * np.sin(2 * math.pi * (f * t + rnd()))
        amp *= 0.5
    return v / 1.5


def fmt(a):
    return ' '.join(f'{x:.1f},{y:.1f}' for x, y in a)


def poly_d(a):
    return 'M' + fmt(a) + 'Z'

# ---------------------------------------------------------------- SVG doc

class Doc:
    def __init__(self, w, h, scale=2.0):
        self.w, self.h, self.scale = w, h, scale
        self.el = []
        self.defs = []
        self._id = 0

    def uid(self, p='c'):
        self._id += 1
        return f'{p}{self._id}'

    def add(self, s):
        self.el.append(s)

    def path(self, d, fill, op=1.0, extra=''):
        o = f' fill-opacity="{op:.2f}"' if op < 1 else ''
        self.el.append(f'<path d="{d}" fill="{fill}"{o} {extra}/>')

    def poly(self, a, fill, op=1.0):
        self.path(poly_d(a), fill, op)

    def group(self, inner_fn, clip_pts=None, transform=None, opacity=None):
        """Run inner_fn with output captured into a <g>, optionally clipped."""
        saved = self.el
        self.el = []
        inner_fn()
        body = ''.join(self.el)
        self.el = saved
        attrs = ''
        if clip_pts is not None:
            cid = self.uid('clip')
            d = clip_pts if isinstance(clip_pts, str) else poly_d(clip_pts)
            self.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
            attrs += f' clip-path="url(#{cid})"'
        if transform:
            attrs += f' transform="{transform}"'
        if opacity is not None:
            attrs += f' opacity="{opacity:.2f}"'
        self.el.append(f'<g{attrs}>{body}</g>')

    def blur_group(self, inner_fn, sd):
        fid = self.uid('f')
        self.defs.append(f'<filter id="{fid}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{sd}"/></filter>')
        saved = self.el
        self.el = []
        inner_fn()
        body = ''.join(self.el)
        self.el = saved
        self.el.append(f'<g filter="url(#{fid})">{body}</g>')

    def svg(self):
        W, H = self.w * self.scale, self.h * self.scale
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" '
                f'viewBox="0 0 {self.w} {self.h}"><defs>{"".join(self.defs)}</defs>{"".join(self.el)}</svg>')

    def render(self):
        p = subprocess.run(['rsvg-convert', '-f', 'png'], input=self.svg().encode(), capture_output=True)
        if p.returncode:
            raise RuntimeError(p.stderr.decode()[:500])
        return Image.open(io.BytesIO(p.stdout)).convert('RGBA')

# ---------------------------------------------------------------- INK

def ink_poly(pts, w=4.0, taper=(0.18, 0.28), pressure=0.35, wobble=0.6, step=2.0, closed=False, wmin=0.0):
    """Point list -> variable-width filled polygon (dip-pen stroke)."""
    c = catmull(pts, closed=closed, step=step)
    if len(c) < 3:
        return None
    n = len(c)
    nrm = _normals(c)
    if wobble:
        c = c + nrm * (_noise1(n, freq=max(1.5, n / 60), oct=2) * wobble)[:, None]
    t = np.linspace(0, 1, n)
    prs = 1 + pressure * _noise1(n, freq=1.2, oct=1)
    if closed:
        env = np.ones(n)
    else:
        a, b = taper
        env = np.ones(n)
        if a > 0:
            env = np.minimum(env, np.clip(t / a, 0, 1) ** 0.6)
        if b > 0:
            env = np.minimum(env, np.clip((1 - t) / b, 0, 1) ** 0.6)
    width = np.maximum(w * prs * env, wmin) / 2
    L = c + nrm * width[:, None]
    Rr = c - nrm * width[:, None]
    if closed:
        return 'M' + fmt(L) + 'Z M' + fmt(Rr[::-1]) + 'Z'
    return poly_d(np.vstack([L, Rr[::-1]]))


def ink(doc, pts, w=4.0, color=INK, op=1.0, **kw):
    d = ink_poly(pts, w=w, **kw)
    if d:
        rule = ' fill-rule="evenodd"' if kw.get('closed') else ''
        doc.path(d, color, op, rule)


def fine(doc, pts, w=2.0, **kw):
    """finest strokes: dark red, slightly see-through"""
    ink(doc, pts, w=w, color=INKR, op=0.78, **kw)


def densify(pts, step=3.0, closed=True):
    P = [np.array(p, float) for p in pts]
    if closed:
        P = P + [P[0]]
    out = []
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step))
        for j in range(n):
            out.append(a + (b - a) * j / n)
    return np.array(out)


def jitter_closed(pts, amt=1.2, step=3.0, smooth=True):
    c = catmull(pts, closed=True, step=step) if smooth else densify(pts, step)
    n = len(c)
    nrm = _normals(c)
    c = c + nrm * (_noise1(n, freq=max(2, n / 40), oct=2) * amt)[:, None]
    return c


def shape(doc, pts, fill, line=3.4, lc=INK, jit=1.0, op=1.0, outline=True, broken=True, smooth=None):
    """Hand-cut filled shape with a dip-pen outline whose weight swells.
    Few-point shapes keep hard corners unless smooth=True."""
    if smooth is None:
        smooth = len(pts) > 6
    c = jitter_closed(pts, jit, smooth=smooth)
    doc.poly(c, fill, op)
    if outline and line > 0:
        outline_pts(doc, c, line, lc, broken)
    return c


def outline_pts(doc, c, line=3.4, lc=INK, broken=True):
    n = len(c)
    if broken and n > 20:
        # break the outline into 2-3 overlapping pen strokes, each tapered
        k = R.r.choice([2, 3])
        cuts = sorted(R.r.sample(range(n), k))
        for i in range(k):
            a, b = cuts[i], cuts[(i + 1) % k]
            idx = list(range(a, b + 3)) if b > a else list(range(a, n)) + list(range(0, b + 3))
            seg = c[[j % n for j in idx]]
            if len(seg) > 3:
                d = ink_poly(seg, w=line, taper=(0.06, 0.06), pressure=0.45, wobble=0.35, step=4.0)
                if d:
                    doc.path(d, lc)
    else:
        d = ink_poly(c[::2], w=line, closed=True, pressure=0.4, wobble=0.3)
        if d:
            doc.path(d, lc, 1, 'fill-rule="evenodd"')


def blob(doc, pts, fill, jit=0.8, op=1.0):
    c = jitter_closed(pts, jit)
    doc.poly(c, fill, op)
    return c

# ---------------------------------------------------------------- marks

def tick(doc, x, y, ang, ln=7, w=2.2, color=INK, op=1.0):
    dx, dy = math.cos(ang) * ln / 2, math.sin(ang) * ln / 2
    bend = gauss(0.8)
    ink(doc, [(x - dx, y - dy), (x + bend * -dy / ln * 2, y + bend * dx / ln * 2), (x + dx, y + dy)],
        w=w, color=color, op=op, taper=(0.35, 0.45), wobble=0.2, step=1.5)


def dot(doc, x, y, r=1.4, color=INK, op=1.0):
    pts = [(x + r * math.cos(a) * rnd(0.8, 1.2), y + r * math.sin(a) * rnd(0.8, 1.2)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
    doc.poly(catmull(pts, closed=True, n=3), color, op)


def scatter_in(poly, n):
    """random points inside polygon"""
    import cv2
    cpoly = np.asarray(poly, np.float32).reshape(-1, 1, 2)
    xs, ys = poly[:, 0], poly[:, 1]
    out = []
    tries = 0
    while len(out) < n and tries < n * 50:
        tries += 1
        q = (rnd(xs.min(), xs.max()), rnd(ys.min(), ys.max()))
        if cv2.pointPolygonTest(cpoly, (float(q[0]), float(q[1])), False) > 0:
            out.append(q)
    return out


def ticks_in(doc, poly, n, ang=0.6, ln=7, w=2.0, color=INK, spread=0.4, op=1.0):
    for (x, y) in scatter_in(np.asarray(poly), n):
        tick(doc, x, y, ang + gauss(spread), ln * rnd(0.7, 1.2), w, color, op)


def dots_in(doc, poly, n, r=1.3, color=INK, op=1.0):
    for (x, y) in scatter_in(np.asarray(poly), n):
        dot(doc, x, y, r * rnd(0.6, 1.2), color, op)


def dash_rows(doc, poly, gap=9, ln=6, ang=0.0, w=2.0, color=INK, op=1.0, row_ang=0.0):
    """rows of short dashes clipped to poly (wool / knit / fur)."""
    poly = np.asarray(poly)
    x0, y0 = poly.min(0) - 10
    x1, y1 = poly.max(0) + 10

    def inner():
        y = y0
        r = 0
        while y < y1:
            x = x0 + (r % 2) * ln * 0.9
            while x < x1:
                yy = y + (x - x0) * math.tan(row_ang)
                tick(doc, x, yy, ang + gauss(0.12), ln * rnd(0.8, 1.15), w, color, op)
                x += ln * 1.9 * rnd(0.85, 1.15)
            y += gap
            r += 1
    doc.group(inner, clip_pts=poly)


def fur(doc, edge_pts, ln=9, w=2.2, color=INK, every=6, out=1):
    c = catmull(edge_pts, step=every)
    nr = _normals(c) * out
    for p, nv in zip(c, nr):
        a = math.atan2(nv[1], nv[0]) + gauss(0.25)
        tick(doc, p[0] + nv[0] * ln * 0.3, p[1] + nv[1] * ln * 0.3, a, ln * rnd(0.6, 1.2), w, color)


def crack(doc, x, y, ang, ln, w=2.4, depth=2, color=INK):
    pts = [(x, y)]
    cx, cy = x, y
    segs = R.r.randint(3, 5)
    for i in range(segs):
        ang += gauss(0.5)
        cx += math.cos(ang) * ln / segs
        cy += math.sin(ang) * ln / segs
        pts.append((cx, cy))
        if depth > 0 and rnd() < 0.35:
            crack(doc, cx, cy, ang + R.r.choice([-1, 1]) * rnd(0.5, 1.1), ln * 0.45, w * 0.7, depth - 1, color)
    ink(doc, pts, w=w, color=color, taper=(0.1, 0.6), wobble=0.4)


def masonry(doc, poly, bw=60, bh=26, w=2.4, color=INK, op=0.9, cracks=4):
    poly = np.asarray(poly)
    x0, y0 = poly.min(0)
    x1, y1 = poly.max(0)

    def inner():
        y = y0
        r = 0
        while y < y1:
            ink(doc, [(x0 - 5, y + gauss(1)), ((x0 + x1) / 2, y + gauss(1.5)), (x1 + 5, y + gauss(1))], w=w, color=color, op=op, taper=(0.02, 0.02))
            x = x0 + (r % 2) * bw / 2
            while x < x1:
                if rnd() < 0.85:  # broken course lines
                    ink(doc, [(x + gauss(1), y), (x + gauss(1.5), y + bh)], w=w * 0.9, color=color, op=op, taper=(0.2, 0.2))
                x += bw * rnd(0.85, 1.2)
            y += bh
            r += 1
        for _ in range(cracks):
            crack(doc, rnd(x0, x1), rnd(y0, y1), rnd(0, 6.28), rnd(30, 70), w * 0.8, color=color)
    doc.group(inner, clip_pts=poly)


def planks(doc, poly, pw=48, ang=0.0, w=2.4, color=INK, grain=True, vertical=False):
    poly = np.asarray(poly)
    x0, y0 = poly.min(0) - 20
    x1, y1 = poly.max(0) + 20

    def inner():
        if vertical:
            x = x0
            while x < x1:
                ink(doc, [(x, y0), (x + gauss(1), (y0 + y1) / 2), (x, y1)], w=w, color=color, taper=(0.01, 0.01))
                if grain:
                    for _ in range(int((y1 - y0) / 40)):
                        tick(doc, x + rnd(6, pw - 6), rnd(y0, y1), math.pi / 2 + gauss(0.05), rnd(8, 18), 1.8, color, 0.8)
                x += pw
        else:
            y = y0
            while y < y1:
                ink(doc, [(x0, y), ((x0 + x1) / 2, y + gauss(1)), (x1, y)], w=w, color=color, taper=(0.01, 0.01))
                xs = x0 + rnd(0, 150)
                while xs < x1:
                    ink(doc, [(xs, y), (xs, y + pw)], w=w * 0.8, color=color, taper=(0.1, 0.1))
                    xs += rnd(150, 320)
                if grain:
                    for _ in range(int((x1 - x0) / 40)):
                        tick(doc, rnd(x0, x1), y + rnd(6, pw - 6), gauss(0.05), rnd(10, 22), 1.8, color, 0.8)
                y += pw
    doc.group(inner, clip_pts=poly)


def plaid(doc, poly, c1, c2, cell=26, w1=5, w2=2.0, ang=0.0, op=0.85):
    poly = np.asarray(poly)
    cx, cy = poly.mean(0)
    R_ = max(np.ptp(poly[:, 0]), np.ptp(poly[:, 1])) * 0.8 + 40

    def inner():
        ca, sa = math.cos(ang), math.sin(ang)
        k = -R_
        while k < R_:
            for (u, v) in [(1, 0), (0, 1)]:
                # line across
                a = (cx + (k * u) * ca - (k * v) * sa, cy + (k * u) * sa + (k * v) * ca)
                dirx, diry = (-sa, ca) if u else (ca, sa)
                p0 = (a[0] - dirx * R_, a[1] - diry * R_)
                p1 = (a[0] + dirx * R_, a[1] + diry * R_)
                ink(doc, [p0, p1], w=w1, color=c1, op=op, taper=(0, 0), pressure=0.1, wobble=0.6)
                q0 = (p0[0] + (ca if u else -sa) * cell / 2, p0[1] + (sa if u else ca) * cell / 2)
                q1 = (p1[0] + (ca if u else -sa) * cell / 2, p1[1] + (sa if u else ca) * cell / 2)
                ink(doc, [q0, q1], w=w2, color=c2, op=op, taper=(0, 0), pressure=0.2, wobble=0.6)
            k += cell
    doc.group(inner, clip_pts=poly)


def scroll(doc, x, y, s=14, color=INK, w=2.2, flip=1):
    """small brocade / wallpaper scroll"""
    pts = []
    for i in range(18):
        a = i * 0.55 * flip
        r = s * (1 - i / 22)
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
    ink(doc, pts, w=w, color=color, taper=(0.2, 0.5))


def floral(doc, x, y, s=10, petal='#000', center='#000', line=INK):
    for k in range(5):
        a = k * 2 * math.pi / 5 + rnd(0, .3)
        px, py = x + math.cos(a) * s * 0.75, y + math.sin(a) * s * 0.75
        pts = [(px + math.cos(a + t) * s * 0.55 * (1 if abs(t) < 2 else 0.6), py + math.sin(a + t) * s * 0.45) for t in np.linspace(0, 2 * math.pi, 7, endpoint=False)]
        doc.poly(catmull(pts, closed=True, n=3), petal)
    dot(doc, x, y, s * 0.28, center)


def medallion(doc, x, y, r, fill, line_c=INK):
    pts = [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    shape(doc, pts, fill, line=2.2, lc=line_c, jit=0.4)
    pts2 = [(x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
    ink(doc, pts2 + [pts2[0]], w=1.8, color=line_c, taper=(0, 0))


def glint(doc, x, y, s=14, color='#fffbe8'):
    """four-point sparkle"""
    pts = []
    for k in range(8):
        a = k * math.pi / 4
        r = s if k % 2 == 0 else s * 0.22
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    doc.poly(np.array(pts), color)


def ellipse_pts(cx, cy, rx, ry, n=16, rot=0.0, lump=0.0):
    out = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        k = 1 + lump * gauss(1) if lump else 1
        x, y = rx * math.cos(a) * k, ry * math.sin(a) * k
        out.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return out

# ---------------------------------------------------------------- face parts

def eye(doc, cx, cy, rx=11, ry=8, mode='neutral', look=(0, 0), lid=0.45, skin=None, lash=4.2, side=1, bags=2, brow=None):
    """Small eye, hooded lid, lilac white, thick lash line.
    mode: neutral|blink|anger|shock|smug|fear|sad
    """
    skin = skin or PAL['skin']
    if mode == 'shock':
        rx2, ry2 = rx * 1.55, ry * 1.9
        pts = ellipse_pts(cx, cy, rx2, ry2, 14)
        shape(doc, pts, PAL['lilac'], line=3.0, jit=0.5)
        dot(doc, cx + look[0] * 2, cy + look[1] * 2, 2.0, INK)
        return
    if mode == 'blink':
        ink(doc, [(cx - rx * 1.05, cy + 1), (cx, cy + ry * 0.55), (cx + rx * 1.05, cy + 1)], w=lash * 0.9, taper=(0.25, 0.25))
        for b in range(bags):
            fine(doc, [(cx - rx * 0.8, cy + ry * (1.2 + b * 0.55)), (cx, cy + ry * (1.55 + b * 0.55)), (cx + rx * 0.8, cy + ry * (1.2 + b * 0.55))], w=1.8)
        return
    if mode in ('anger',):
        lid = 0.55
    if mode in ('smug',):
        lid = 0.62
    if mode == 'fear':
        lid = 0.15
    if mode == 'sad':
        lid = 0.5
    pts = ellipse_pts(cx, cy, rx, ry, 14)
    white = jitter_closed(pts, 0.4)
    doc.poly(white, PAL['lilac'])
    # pupil
    pr = ry * (0.42 if mode not in ('anger', 'fear') else 0.26)
    px, py = cx + look[0] * rx * 0.4, cy + look[1] * ry * 0.3 + ry * 0.15
    doc.group(lambda: dot(doc, px, py, pr, INK), clip_pts=white)
    # hooded lid: skin covers top of eye, with a slant per mode
    tilt = {'anger': 0.55 * side, 'sad': -0.45 * side, 'smug': 0.0, 'fear': -0.2 * side}.get(mode, 0.08 * side)
    ly = cy - ry + 2 * ry * lid
    lid_pts = [(cx - rx * 1.3, cy - ry * 2.2), (cx + rx * 1.3, cy - ry * 2.2),
               (cx + rx * 1.3, ly - tilt * ry), (cx, ly - ry * 0.12), (cx - rx * 1.3, ly + tilt * ry)]
    doc.group(lambda: doc.poly(np.array(lid_pts), skin), clip_pts=white)
    # lash line along lid edge (thick)
    ink(doc, [(cx - rx * 1.15, ly + tilt * ry + 1), (cx - rx * 0.3, ly - ry * 0.08), (cx + rx * 0.5, ly - ry * 0.12 - tilt * ry * 0.5), (cx + rx * 1.15, ly - tilt * ry + 1)],
        w=lash, taper=(0.15, 0.3), pressure=0.25)
    # lid crease above
    fine(doc, [(cx - rx * 0.8, cy - ry * 1.05 - abs(tilt) * 3), (cx, cy - ry * 1.35), (cx + rx * 0.9, cy - ry * 1.05)], w=1.9)
    # lower lid
    ink(doc, [(cx - rx * 0.7, cy + ry * 0.92), (cx + rx * 0.6, cy + ry * 0.95)], w=1.6, taper=(0.4, 0.4))
    # stacked bags
    for b in range(bags):
        fine(doc, [(cx - rx * 0.9, cy + ry * (1.35 + b * 0.6)), (cx - rx * 0.1, cy + ry * (1.75 + b * 0.6)), (cx + rx * 0.8, cy + ry * (1.35 + b * 0.55))], w=1.8)


def brow(doc, cx, cy, ln=26, ang=0.0, thick=6.0, color=INK, side=1, hair=False):
    a = ang * side
    dx, dy = math.cos(a) * ln / 2, math.sin(a) * ln / 2
    ink(doc, [(cx - dx, cy - dy + 2), (cx, cy - 3), (cx + dx, cy + dy + 2)], w=thick, color=color, taper=(0.35 if side > 0 else 0.1, 0.1 if side > 0 else 0.35), pressure=0.2)
    if hair:
        for i in range(6):
            t = i / 5 - 0.5
            tick(doc, cx + dx * 2 * t, cy + dy * 2 * t - 4, -math.pi / 2 + a + gauss(0.3), 6, 1.8, color)


def teeth_row(doc, x0, x1, y, h, n, curve=0.0, up=True, fill='#fbf6e8', line=2.0):
    """individual teeth, one by one."""
    tw = (x1 - x0) / n
    for i in range(n):
        tx = x0 + i * tw
        mid = (i + 0.5) / n - 0.5
        yy = y + curve * (mid ** 2) * 4 * (1 if up else -1) * -1
        hh = h * (1 - abs(mid) * 0.5)
        sg = 1 if up else -1
        pts = [(tx + 0.5, yy), (tx + tw - 0.5, yy), (tx + tw - 0.6, yy + sg * hh * 0.8), (tx + tw * 0.72, yy + sg * hh),
               (tx + tw * 0.28, yy + sg * hh), (tx + 0.6, yy + sg * hh * 0.8)]
        shape(doc, pts, fill, line=line, jit=0.2, broken=False)


def mouth(doc, cx, cy, w=40, mode='neutral', drop=0.0, skin_d=None, teeth_gold=None, lip=None, side=1):
    """Fully drawn mouths. drop = jaw drop in px (opens the mouth)."""
    skin_d = skin_d or PAL['skin_d']
    lip = lip or skin_d
    if mode == 'neutral':
        ink(doc, [(cx - w / 2, cy + 1), (cx - w / 6, cy - 1), (cx + w / 6, cy), (cx + w / 2, cy + 2)], w=3.6, taper=(0.3, 0.3))
        fine(doc, [(cx - w / 5, cy + 9), (cx + w / 5, cy + 9)], w=2.2)
        return
    if mode == 'smug':
        ink(doc, [(cx - w / 2, cy + 2), (cx - w / 8, cy + 2), (cx + w / 3, cy - 3), (cx + w / 2 + 4, cy - 10)], w=3.8, taper=(0.3, 0.2))
        fine(doc, [(cx + w / 2, cy - 14), (cx + w / 2 + 6, cy - 4)], w=2.2)
        fine(doc, [(cx - w / 5, cy + 10), (cx + w / 6, cy + 10)], w=2.2)
        return
    if mode == 'grim':
        ink(doc, [(cx - w / 2, cy + 6), (cx - w / 4, cy), (cx + w / 4, cy), (cx + w / 2, cy + 6)], w=3.8, taper=(0.3, 0.3))
        return
    # open mouths: shock (O), anger (bared, squarish), joy (grin with gums)
    h = max(drop, 8)
    if mode == 'joy':
        w *= 1.3
    if mode == 'shock':
        top = [(cx - w * 0.35, cy), (cx, cy - 4), (cx + w * 0.35, cy)]
        pts = [(cx - w * 0.38, cy), (cx - w * 0.2, cy - 5), (cx + w * 0.2, cy - 5), (cx + w * 0.38, cy),
               (cx + w * 0.3, cy + h * 0.8), (cx, cy + h), (cx - w * 0.3, cy + h * 0.8)]
    elif mode == 'anger':
        pts = [(cx - w * 0.55, cy + 2), (cx - w * 0.2, cy - 4), (cx + w * 0.2, cy - 4), (cx + w * 0.55, cy + 2),
               (cx + w * 0.45, cy + h), (cx, cy + h * 1.05), (cx - w * 0.45, cy + h)]
    else:  # joy
        pts = [(cx - w * 0.62, cy - 6), (cx - w * 0.2, cy), (cx + w * 0.2, cy), (cx + w * 0.62, cy - 6),
               (cx + w * 0.4, cy + h * 0.75), (cx, cy + h), (cx - w * 0.4, cy + h * 0.75)]
    rim = jitter_closed(pts, 0.4)
    doc.poly(rim, '#3a120c')
    gtooth = teeth_gold

    def inside():
        # tongue
        doc.poly(np.array(ellipse_pts(cx + 2, cy + h * 0.95, w * 0.28, h * 0.4, 12)), PAL['red_l'])
        fine(doc, [(cx + 2, cy + h * 0.7), (cx + 2, cy + h * 0.95)], w=1.8)
        if mode in ('joy', 'anger'):
            # gums then upper teeth one by one
            doc.poly(np.array([(cx - w * 0.7, cy - 10), (cx + w * 0.7, cy - 10), (cx + w * 0.7, cy + 4), (cx - w * 0.7, cy + 4)]), PAL['red_l'])
            n = 8 if w > 34 else 6
            teeth_row(doc, cx - w * 0.5, cx + w * 0.5, cy - 1, min(h * 0.38, 13), n, curve=6 if mode == 'joy' else 2, up=True)
            teeth_row(doc, cx - w * 0.4, cx + w * 0.4, cy + h + 1, min(h * 0.3, 10), n - 2, curve=-4, up=False)
            if gtooth is not None:
                k = gtooth
                tw = w / n
                tx = cx - w * 0.5 + k * tw
                shape(doc, [(tx + 0.8, cy - 1), (tx + tw - 0.8, cy - 1), (tx + tw - 1.4, cy + 10), (tx + 1.4, cy + 10)], PAL['gold'], line=1.8, jit=0.2, broken=False)
        elif mode == 'shock':
            teeth_row(doc, cx - w * 0.28, cx + w * 0.28, cy - 4, 6, 5, curve=2, up=True)
            teeth_row(doc, cx - w * 0.22, cx + w * 0.22, cy + h + 1, 5, 4, curve=-2, up=False)
    doc.group(inside, clip_pts=rim)
    outline_pts(doc, rim, 3.4)
    # lip rim / lower lip highlight
    fine(doc, [(cx - w * 0.3, cy + h + 7), (cx, cy + h + 9), (cx + w * 0.3, cy + h + 7)], w=2.4)
    if mode == 'joy':
        # cheek creases for a big grin
        fine(doc, [(cx - w * 0.75, cy - 16), (cx - w * 0.72, cy - 4), (cx - w * 0.6, cy + 8)], w=2.4)
        fine(doc, [(cx + w * 0.75, cy - 16), (cx + w * 0.72, cy - 4), (cx + w * 0.6, cy + 8)], w=2.4)


def nose(doc, x, y, ln=46, wdt=26, kind='long', skin_l=None, flare=0.0, side=1):
    """nose drawn as a few pen marks + light tone on the bridge"""
    skin_l = skin_l or PAL['skin_l']
    if kind == 'long':
        doc.poly(np.array([(x - 2, y - ln * 0.9), (x + 4 * side, y - ln * 0.9), (x + 7 * side, y - 6), (x, y - 4)]), skin_l, 0.9)
        ink(doc, [(x - 6 * side, y - ln), (x - 2 * side, y - ln * 0.5), (x + 6 * side, y - 4), (x + 10 * side, y + 2)], w=3.4, taper=(0.5, 0.15))
        ink(doc, [(x + 10 * side, y + 2), (x + 2 * side, y + 8), (x - 6 * side, y + 6)], w=3.2, taper=(0.1, 0.4))
    else:  # bulb
        pts = ellipse_pts(x, y, wdt / 2, wdt * 0.42, 12)
        shape(doc, pts, PAL['skin'], line=3.2, jit=0.6)
        doc.poly(np.array(ellipse_pts(x - wdt * 0.12, y - wdt * 0.14, wdt * 0.16, wdt * 0.1, 8)), skin_l)
        fine(doc, [(x - 4, y - ln), (x - 6, y - ln * 0.55), (x - wdt * 0.35, y - wdt * 0.3)], w=2.2)
    # nostrils (flare for anger)
    for s in (-1, 1):
        nx = x + s * (wdt * 0.28 + flare * 3) + (3 if kind == 'long' else 0)
        dot(doc, nx, y + (6 if kind == 'long' else wdt * 0.2), 2.4 + flare * 1.2, INK)
        if flare:
            fine(doc, [(nx + s * 4, y - 4), (nx + s * 8, y + 2), (nx + s * 5, y + 8)], w=2.0)


def skin_pores(doc, poly, n=14, color=INKR):
    poly = np.asarray(poly)
    for (x, y) in scatter_in(poly, n):
        if rnd() < 0.5:
            dot(doc, x, y, 1.0, color, 0.7)
        else:
            tick(doc, x, y, rnd(0, 3.14), 4, 1.4, color, 0.7)

# ---------------------------------------------------------------- hands

def hand(doc, x, y, s=1.0, ang=0.0, pose='open', lit=True, ring=None, skin=None, flip=1):
    """Padded fingers, crease ticks, short dark nails stopping at the tip, knuckle bumps.
    Drawn pointing along +x then rotated by ang.  flip mirrors vertically (other hand)."""
    skin = skin or (PAL['skin'] if lit else PAL['skin_d'])
    tf = f'translate({x:.1f},{y:.1f}) rotate({math.degrees(ang):.1f}) scale({s:.3f},{s * flip:.3f})'

    def inner():
        # palm
        palm = [(-26, -22), (2, -24), (14, -20), (16, 18), (0, 24), (-28, 20), (-34, 0)]
        if pose == 'fist':
            palm = [(-24, -24), (14, -26), (26, -16), (28, 16), (12, 26), (-24, 22), (-30, 0)]
        shape(doc, palm, skin, line=3.2, jit=0.5)
        if pose == 'fist':
            # curled fingers as knuckle bumps
            for i in range(4):
                fy = -18 + i * 11.5
                pts = [(14, fy - 5), (26, fy - 6), (32, fy), (26, fy + 6), (14, fy + 5)]
                shape(doc, pts, skin, line=2.8, jit=0.3, broken=False)
                fine(doc, [(22, fy - 3), (24, fy + 3)], w=1.6)
            # thumb across
            shape(doc, [(-10, 14), (14, 10), (26, 16), (14, 22), (-6, 22)], skin, line=2.8, jit=0.3, broken=False)
            doc.poly(np.array([(23, 13), (27, 15), (25, 19), (21, 18)]), PAL['ink_r'])
        else:
            spread = {'open': 0.16, 'hold': 0.05, 'point': 0.1}.get(pose, 0.12)
            for i in range(4):
                if pose == 'point' and i > 0:
                    a = (i - 1.5) * 0.08
                    ln = 22
                    curl = True
                else:
                    a = (i - 1.5) * spread
                    ln = [40, 44, 41, 33][i]
                    curl = pose == 'hold'
                bx, by = 14, -17 + i * 11.5
                finger(doc, bx, by, a, ln, 5.4 - i * 0.3, skin, curl)
            # thumb
            finger(doc, -6, -20, -1.0, 30, 6.2, skin, False)
        # knuckle creases on palm back
        for i in range(3):
            fine(doc, [(4, -14 + i * 12), (8, -12 + i * 12)], w=1.5)
        if ring:
            ry_ = -17 + 11.5 * 3 if pose != 'fist' else 16
            shape(doc, [(18, ry_ - 6), (24, ry_ - 6), (24, ry_ + 6), (18, ry_ + 6)], PAL['gold'], line=2, jit=0.2, broken=False)
            glint(doc, 21, ry_ - 3, 5)
        if not lit:
            pass
    doc.group(inner, transform=tf)


def finger(doc, bx, by, a, ln, r, skin, curl=False):
    ca, sa = math.cos(a), math.sin(a)
    segs = [0.42, 0.32, 0.26]
    pts_top, pts_bot = [], []
    x, y = bx, by
    ang = a
    joints = []
    for k, f in enumerate(segs):
        L = ln * f
        rr = r * (1 - k * 0.12)
        nx, ny = -math.sin(ang), math.cos(ang)
        pts_top.append((x - nx * rr, y - ny * rr))
        pts_bot.append((x + nx * rr * 1.08, y + ny * rr * 1.08))  # padded underside
        mx, my = x + math.cos(ang) * L * 0.5, y + math.sin(ang) * L * 0.5
        pts_top.append((mx - nx * rr * 0.95, my - ny * rr * 0.95))
        pts_bot.append((mx + nx * rr * 1.18, my + ny * rr * 1.18))
        x, y = x + math.cos(ang) * L, y + math.sin(ang) * L
        joints.append((x, y, ang, rr))
        if curl:
            ang += 0.32
    tipx, tipy = x + math.cos(ang) * r * 0.9, y + math.sin(ang) * r * 0.9
    outline = pts_top + [(tipx, tipy)] + pts_bot[::-1]
    shape(doc, outline, skin, line=2.8, jit=0.25, broken=False)
    # crease ticks at the joints
    for (jx, jy, ja, rr) in joints[:-1]:
        nx, ny = -math.sin(ja), math.cos(ja)
        fine(doc, [(jx - nx * rr * 0.5, jy - ny * rr * 0.5), (jx + nx * rr * 0.1, jy + ny * rr * 0.1)], w=1.5)
    # nail: short, dark, stops before the tip
    jx, jy, ja, rr = joints[-1]
    px_, py_ = jx - math.cos(ja) * 1.5, jy - math.sin(ja) * 1.5
    nx, ny = -math.sin(ja), math.cos(ja)
    px_, py_ = jx - math.cos(ja) * 2.5, jy - math.sin(ja) * 2.5
    nail = [(px_ - math.cos(ja) * 5.5 - nx * rr * 0.55, py_ - math.sin(ja) * 5.5 - ny * rr * 0.55),
            (px_ - nx * rr * 0.5, py_ - ny * rr * 0.5),
            (px_ - nx * rr * 0.12, py_ - ny * rr * 0.12),
            (px_ - math.cos(ja) * 5.5 - nx * rr * 0.15, py_ - math.sin(ja) * 5.5 - ny * rr * 0.15)]
    doc.poly(np.array(nail), PAL['ink_r'], 0.75)

# ---------------------------------------------------------------- image helpers

def to_np(img):
    return np.asarray(img).astype(np.float32) / 255.0
