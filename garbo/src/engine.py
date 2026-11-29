"""Compositor: cut-out rigs + layered sets + camera + old-cartoon finish + captions."""
import math, os, pickle, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

OW, OH = 1080, 1920
CACHE = '/home/user/wanlly/garbo/cache'
os.makedirs(CACHE, exist_ok=True)
_mem = {}


def cached(key, fn, *a, **kw):
    """Render-once cache for parts/layers (memory + disk)."""
    if key in _mem:
        return _mem[key]
    p = os.path.join(CACHE, hashlib.md5(key.encode()).hexdigest() + '.pkl')
    if os.path.exists(p):
        with open(p, 'rb') as f:
            v = pickle.load(f)
    else:
        img, piv = fn(*a, **kw)
        arr = np.asarray(img.convert('RGBA')).astype(np.float32)
        arr[..., :3] *= arr[..., 3:4] / 255.0  # premultiply
        v = (np.clip(arr + 0.5, 0, 255).astype(np.uint8), piv)
        with open(p, 'wb') as f:
            pickle.dump(v, f, protocol=4)
    _mem[key] = v
    return v

# ---------------------------------------------------------------- affine helpers

def A(a=1, b=0, c=0, d=0, e=1, f=0):
    return np.array([[a, b, c], [d, e, f], [0, 0, 1]], np.float64)


def Tr(x, y):
    return A(1, 0, x, 0, 1, y)


def Sc(s, sy=None):
    return A(s, 0, 0, 0, s if sy is None else sy, 0)


def Ro(deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return A(c, -s, 0, s, c, 0)


def blit(canvas, arr, M, blur=0.0, alpha=1.0):
    """Premultiplied 'over' of arr (HxWx4) into canvas with 3x3 affine M (src px -> out px)."""
    H, W = canvas.shape[:2]
    # bounding box of the transformed source to limit work
    h, w = arr.shape[:2]
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64).T
    oc = M @ corners
    x0, y0 = np.floor(oc[0].min()) - 2, np.floor(oc[1].min()) - 2
    x1, y1 = np.ceil(oc[0].max()) + 2, np.ceil(oc[1].max()) + 2
    x0, y0 = int(max(0, x0)), int(max(0, y0))
    x1, y1 = int(min(W, x1)), int(min(H, y1))
    if x1 <= x0 or y1 <= y0:
        return
    M2 = Tr(-x0, -y0) @ M
    # choose interpolation: area-ish when shrinking a lot
    sc = math.sqrt(abs(np.linalg.det(M[:2, :2])))
    src = arr
    if sc < 0.45:
        k = int(1 / sc / 1.6)
        if k >= 2:
            src = cv2.resize(arr, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA)
            M2 = M2 @ Sc(w / src.shape[1], h / src.shape[0])
    out = cv2.warpAffine(src, M2[:2], (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    out = out.astype(np.float32) * (1 / 255.0)
    if blur > 0.3:
        out = cv2.GaussianBlur(out, (0, 0), blur)
    if alpha < 1:
        out = out * alpha
    reg = canvas[y0:y1, x0:x1]
    reg[...] = out + reg * (1 - out[..., 3:4])

# ---------------------------------------------------------------- springs & easing

def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = min(1, max(0, t))
    return 1 - (1 - t) ** 3


def spring(t, k=1.0):
    """0->1 with an overshoot (snap in one frame, overshoot, settle)."""
    if t <= 0:
        return 0.0
    if t >= 0.6:
        return 1.0
    return 1 - math.exp(-t * 14) * math.cos(t * 26) * k


def lerp(a, b, t):
    return a + (b - a) * t

# ---------------------------------------------------------------- finish pass

_grain_cache = {}


def finish(img, f, seed=0):
    """old-cartoon pass on float RGB [0,1] OHxOWx3."""
    x = img.astype(np.float32)
    # soften ink ~1px
    x = cv2.GaussianBlur(x, (0, 0), 0.75)
    # unsharp radius 5, 60%  -> faint pale rim around strokes
    bl = cv2.GaussianBlur(x, (0, 0), 2.6)
    x = np.clip(x + 0.6 * (x - bl), 0, 1)
    # slow slight mottling on flat fills
    sm = _mottle(f)
    x = x * (1 + sm[..., None] * 0.035)
    # colour channels blurred more than brightness, shifted 2px off-register
    ycc = cv2.cvtColor(np.clip(x, 0, 1), cv2.COLOR_RGB2YCrCb)
    ycc[..., 1] = cv2.GaussianBlur(ycc[..., 1], (0, 0), 1.8)
    ycc[..., 2] = cv2.GaussianBlur(ycc[..., 2], (0, 0), 1.8)
    ycc[..., 1] = np.roll(ycc[..., 1], 2, axis=1)
    ycc[..., 2] = np.roll(ycc[..., 2], -1, axis=0)
    x = cv2.cvtColor(ycc, cv2.COLOR_YCrCb2RGB)
    # gentle bloom
    lum = x.mean(2, keepdims=True)
    br = np.clip((x - 0.72) * 2.0, 0, 1) * (lum > 0.6)
    br = cv2.GaussianBlur(br, (0, 0), 14)
    x = x + br * 0.22
    # warm tone
    x = x * np.array([1.03, 1.0, 0.94], np.float32)
    # blacks lifted to deep brown
    brown = np.array([0.105, 0.055, 0.045], np.float32)
    x = brown + x * (1 - brown * 0.9)
    # vignette
    x = x * _vig()[..., None]
    # fine grain in brightness only
    g = _grain(f)
    x = x + g[..., None] * 0.022
    return np.clip(x, 0, 1)


_vigc = None


def _vig():
    global _vigc
    if _vigc is None:
        yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
        r = np.sqrt(((xx - OW / 2) / (OW * 0.62)) ** 2 + ((yy - OH / 2) / (OH * 0.62)) ** 2)
        _vigc = np.clip(1 - 0.28 * np.clip(r - 0.55, 0, 1) ** 1.4 * 2, 0.6, 1).astype(np.float32)
    return _vigc


def _grain(f):
    k = f % 12
    if k not in _grain_cache:
        rs = np.random.RandomState(1000 + k)
        g = rs.randn(OH, OW).astype(np.float32)
        _grain_cache[k] = cv2.GaussianBlur(g, (0, 0), 0.6)
    return _grain_cache[k]


_mot = {}


def _mottle(f):
    # slowly evolving low-frequency mottling: blend of two fields
    period = 90
    a = f // period
    t = (f % period) / period
    def field(i):
        if i not in _mot:
            rs = np.random.RandomState(500 + i)
            sm = rs.randn(OH // 24, OW // 24).astype(np.float32)
            sm = cv2.resize(sm, (OW, OH), interpolation=cv2.INTER_CUBIC)
            _mot[i] = cv2.GaussianBlur(sm, (0, 0), 30) * 1.6
        return _mot[i]
    return field(a) * (1 - t) + field(a + 1) * t

# ---------------------------------------------------------------- captions

FONT = '/root/.fonts/Nunito-900.ttf'
_fonts = {}


def caption(img_u8, text, dim=False, size=66, y=1500):
    """Bold rounded yellow caption with a dark outline, lower middle."""
    if not text:
        return img_u8
    im = Image.fromarray(img_u8)
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    font = _fonts[size]
    dr = ImageDraw.Draw(im)
    bb = dr.textbbox((0, 0), text, font=font, stroke_width=7)
    w = bb[2] - bb[0]
    x = (OW - w) // 2
    # soft drop shadow
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 3, y + 6), text, font=font, fill=(25, 10, 6, 150), stroke_width=8, stroke_fill=(25, 10, 6, 150))
    sh = sh.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(5))
    im = im.convert('RGBA')
    im.alpha_composite(sh)
    dr = ImageDraw.Draw(im)
    fill = (255, 226, 26) if not dim else (150, 128, 40)
    stroke = (33, 14, 8) if not dim else (40, 22, 14)
    dr.text((x, y), text, font=font, fill=fill, stroke_width=7, stroke_fill=stroke)
    return np.asarray(im.convert('RGB'))
