"""Continuous 'film' assembler: no hard cuts and no zoom whips.
Each cut is a camera move that carries from one shot into the next:
  pan   - horizontal camera pan: outgoing shot slides out, incoming slides in beside it,
          directional motion blur, feathered seam (location changes)
  tilt  - same, vertical (time jumps / sky<->ground)
  drift - both shots keep drifting the same way while they cross-dissolve (same location)
Inside a shot the camera only makes smooth eased drifts / pushes.

usage: python3 flow.py <project_root> [--segment i n]  (renders frames, then --join)
"""
import json, os, sys, subprocess, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from engine import finish, caption, OW, OH, ease

ROOT = sys.argv[1]
FPS = 30
shots = json.load(open(f'{ROOT}/plan/shots.json'))
words = json.load(open(f'{ROOT}/audio/words.json'))
TOTAL = int(round(shots[-1]['t1'] * FPS))
B = [int(round(s['t0'] * FPS)) for s in shots] + [TOTAL]

# ------------------------------------------------------------- transition plan
def set_key(s):
    return s['set'].split(',')[0].split(' ')[0].lower()

TRANS = []           # for boundary k (between shot k-1 and k), k>=1
pan_dir = 1
for k in range(1, len(shots)):
    a, b = shots[k - 1], shots[k]
    if set_key(a) == set_key(b):
        same_run = len(TRANS) and TRANS[-1][0] == 'drift'
        if same_run:   # vary: a short in-room camera pan between subjects
            TRANS.append(('pan', (pan_dir, 0), 8)); pan_dir = -pan_dir
        else:
            TRANS.append(('drift', (pan_dir, 0), 6))      # half-length in frames
    elif any(w in b['set'] for w in ('throne', 'hourglass')) and b['framing'] == 'INSERT' or 'back' in b['words'].lower() and 'years' in b['words'].lower():
        TRANS.append(('tilt', (0, -1), 9))
    else:
        TRANS.append(('pan', (pan_dir, 0), 9))
        pan_dir = -pan_dir

# ------------------------------------------------------------- captions
def chunks():
    out, cur = [], []
    for w in words:
        cur.append(w)
        end = w['w'][-1] in '.,?!;:"'
        if len(cur) == 3 or end or (len(cur) == 2 and len(w['w']) > 7):
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        t0 = c[0]['t0']
        t1 = out[i + 1][0]['t0'] if i + 1 < len(out) else c[-1]['t1'] + 0.5
        res.append((t0, t1, ' '.join(x['w'] for x in c)))
    return res
CAPS = chunks()
def cap_at(t):
    for t0, t1, txt in CAPS:
        if t0 <= t < t1:
            return txt, int(round((t - t0) * FPS))
    return None, 0

# ------------------------------------------------------------- in-shot camera (smooth only)
def cam(kind, u):
    e = ease(u)
    k = kind.lower()
    if 'pull' in k:
        return 1.12 - 0.08 * e, 0, 0
    if 'orbit' in k:
        return 1.08, -28 + 56 * e, -6 + 12 * e
    if 'right' in k or 'pan' in k:
        return 1.09, -34 + 68 * e, 0
    if 'left' in k:
        return 1.09, 34 - 68 * e, 0
    if 'up' in k:
        return 1.09, 0, 30 - 60 * e
    if 'down' in k or 'top-down' in k:
        return 1.09, 0, -30 + 60 * e
    if 'drift' in k or 'whip' in k:
        return 1.08, -24 + 48 * e, -8 + 16 * e
    if 'punch' in k:                      # quicker but eased dolly, no snap
        return 1.03 + 0.10 * ease(min(1, u * 1.6)), 0, 0
    return 1.03 + 0.08 * e, 0, 0          # push-in

# ------------------------------------------------------------- clip access
_clips = {}
def clip(n):
    if n not in _clips:
        if len(_clips) > 3:
            _clips.pop(next(iter(_clips)))
        cap = cv2.VideoCapture(f'{ROOT}/clips/clip{n:02d}.mp4')
        fps = cap.get(cv2.CAP_PROP_FPS) or 24
        fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f)
        _clips[n] = (fr, fps)
    return _clips[n]

def fit(f):
    h, w = f.shape[:2]
    s = max(OW / w, OH / h)
    f = cv2.resize(f, (int(w * s + 0.5), int(h * s + 0.5)), interpolation=cv2.INTER_CUBIC)
    y = (f.shape[0] - OH) // 2; x = (f.shape[1] - OW) // 2
    return f[y:y + OH, x:x + OW]

def shot_frame(k, i):
    """frame i (may be <0 or >= length) of shot k with its camera move, float RGB."""
    s = shots[k]
    fr, sfps = clip(s['n'])
    nf = B[k + 1] - B[k]
    clip_len = len(fr) / sfps
    start = min(0.15, max(0, clip_len - s['dur']))
    speed = min(1.0, (clip_len - start) / max(s['dur'] + 0.6, 0.1))
    t_src = start + (i / FPS) * speed
    fi = int(np.clip(t_src * sfps, 0, len(fr) - 1))
    img = fit(fr[fi])[..., ::-1].astype(np.float32) / 255.0
    u = np.clip(i / max(1, nf - 1), -0.15, 1.15)
    z, dx, dy = cam(s['camera'], float(np.clip(u, 0, 1)))
    # carry a little momentum past the ends so motion never stops at a cut
    if u < 0: dx += u * 40; dy += 0
    if u > 1: dx += (u - 1) * 40
    M = cv2.getRotationMatrix2D((OW / 2, OH / 2), 0, z)
    M[0, 2] += dx; M[1, 2] += dy
    return np.ascontiguousarray(cv2.warpAffine(img, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))

def mblur(img, vx, vy):
    L = int(min(80, math.hypot(vx, vy)))
    if L < 3: return img
    ker = np.zeros((L, L), np.float32)
    c = L // 2
    ang = math.atan2(vy, vx)
    for t in np.linspace(-c, c, L * 2):
        x = int(round(c + t * math.cos(ang))); y = int(round(c + t * math.sin(ang)))
        if 0 <= x < L and 0 <= y < L: ker[y, x] = 1
    ker /= ker.sum()
    return cv2.filter2D(img, -1, ker)

def smooth(p):
    p = min(1, max(0, p)); return p * p * p * (p * (6 * p - 15) + 10)

def transition(kind, d, H, A, Bimg, p):
    """p in [0,1] across the transition window"""
    if kind == 'drift':
        a = smooth(p)
        sh = (p - 0.5) * 30
        Ma = np.float32([[1, 0, -d[0] * sh], [0, 1, 0]])
        A2 = cv2.warpAffine(A, Ma, (OW, OH), borderMode=cv2.BORDER_REFLECT)
        B2 = cv2.warpAffine(Bimg, Ma, (OW, OH), borderMode=cv2.BORDER_REFLECT)
        return A2 * (1 - a) + B2 * a
    # pan / tilt: a continuous camera move across two adjacent 'spaces'
    s = smooth(p)
    span = OW if d[0] else OH
    off = s * span                                     # how far the camera travelled
    vel = (smooth(min(1, p + 0.02)) - smooth(max(0, p - 0.02))) / 0.04 * span / (2 * H)
    W2 = OW if d[0] else OH
    canvas_w = (OW * 2) if d[0] else OW
    canvas_h = OH if d[0] else OH * 2
    feather = 160
    if d[0]:
        strip = np.zeros((OH, OW * 2, 3), np.float32)
        if d[0] > 0:   # camera moves right: A on left, B on right
            strip[:, :OW] = A; strip[:, OW:] = Bimg
            seam = OW
        else:
            strip[:, :OW] = Bimg; strip[:, OW:] = A
            seam = OW
        # feathered seam: cross-blend a band around the seam
        band = slice(seam - feather, seam + feather)
        left = (A if d[0] > 0 else Bimg); right = (Bimg if d[0] > 0 else A)
        w = np.linspace(0, 1, 2 * feather, dtype=np.float32)[None, :, None]
        strip[:, band] = np.concatenate([left[:, OW - feather:], right[:, :feather]], 1) * 0  # placeholder
        strip[:, band] = (1 - smooth_arr(w)) * np.concatenate([left[:, OW - feather:], left[:, OW - feather:][:, ::-1]], 1) + \
                         smooth_arr(w) * np.concatenate([right[:, :feather][:, ::-1], right[:, :feather]], 1)
        x0 = int(off) if d[0] > 0 else int(OW - off)
        out = strip[:, x0:x0 + OW]
        out = mblur(out, vel * 0.9, 0)
    else:
        strip = np.zeros((OH * 2, OW, 3), np.float32)
        if d[1] < 0:   # camera tilts up: B above A
            strip[:OH] = Bimg; strip[OH:] = A
        else:
            strip[:OH] = A; strip[OH:] = Bimg
        top = strip[:OH].copy(); bot = strip[OH:].copy()
        band = slice(OH - feather, OH + feather)
        w = np.linspace(0, 1, 2 * feather, dtype=np.float32)[:, None, None]
        strip[band] = (1 - smooth_arr(w)) * np.concatenate([top[OH - feather:], top[OH - feather:][::-1]], 0) + \
                      smooth_arr(w) * np.concatenate([bot[:feather][::-1], bot[:feather]], 0)
        y0 = int(OH - off) if d[1] < 0 else int(off)
        out = strip[y0:y0 + OH]
        out = mblur(out, 0, vel * 0.9)
    # soft luminance dissolve in the middle so the seam never reads as a wipe
    mid = math.exp(-((p - 0.5) / 0.18) ** 2) * 0.35
    ref = A if p < 0.5 else Bimg
    return out * (1 - mid) + ref * mid

def smooth_arr(w):
    return w * w * w * (w * (6 * w - 15) + 10)

def frame(f):
    k = max(i for i in range(len(shots)) if B[i] <= f) if f < TOTAL else len(shots) - 1
    i = f - B[k]
    # incoming transition (boundary k) or outgoing (boundary k+1)?
    if k >= 1:
        kind, d, H = TRANS[k - 1]
        if i < H:
            p = (i + H) / (2 * H)
            return transition(kind, d, H, shot_frame(k - 1, B[k] - B[k - 1] + i), shot_frame(k, i), p)
    if k + 1 < len(shots):
        kind, d, H = TRANS[k]
        nf = B[k + 1] - B[k]
        if i >= nf - H:
            j = i - nf          # negative
            p = (j + H) / (2 * H)
            return transition(kind, d, H, shot_frame(k, i), shot_frame(k + 1, j), p)
    return shot_frame(k, i)

def render_segment(a, b, out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(a, b):
        img = finish(np.clip(frame(f), 0, 1), f)
        u8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
        txt, age = cap_at(f / FPS)
        if txt:
            u8 = caption(u8, txt, dim=age < 3, size=64, y=1480)
        p.stdin.write(u8.tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/render/flow', exist_ok=True)
    if '--segment' in sys.argv:
        i, n = int(sys.argv[sys.argv.index('--segment') + 1]), int(sys.argv[sys.argv.index('--segment') + 2])
        a, b = TOTAL * i // n, TOTAL * (i + 1) // n
        render_segment(a, b, f'{ROOT}/render/flow/seg{i:02d}.mp4')
        print('segment', i, a, b)
    elif '--join' in sys.argv:
        n = int(sys.argv[sys.argv.index('--join') + 1])
        open(f'{ROOT}/render/flow/list.txt', 'w').write(''.join(f"file 'seg{i:02d}.mp4'\n" for i in range(n)))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{ROOT}/render/flow/list.txt', '-c', 'copy', f'{ROOT}/render/video_only.mp4'], check=True)
        print('joined')
    elif '--plan' in sys.argv:
        for k, t in enumerate(TRANS, 1):
            print(f'{k:2d}->{k+1:2d} {t[0]:5s} {t[1]}  | {shots[k-1]["set"]} -> {shots[k]["set"]}')
