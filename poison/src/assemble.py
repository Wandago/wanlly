"""Assemble GARBO: Higgsfield clips -> timed shots with camera, whips, old-cartoon finish,
captions; per-shot mp4 (CRF 17) -> concat (stream copy) -> add narration + SFX."""
import json, os, subprocess, sys, math
import numpy as np, cv2
sys.path.insert(0, '/home/user/wanlly/garbo/src')
from engine import finish, caption, OW, OH, ease, spring

ROOT = '/home/user/wanlly/poison'
FPS = 30
shots = json.load(open(f'{ROOT}/plan/shots.json'))
words = json.load(open(f'{ROOT}/audio/words.json'))
WHIP = 5          # frames of zoom/blur whip at each end of a cut
OUT = f'{ROOT}/render'
os.makedirs(f'{OUT}/shots', exist_ok=True)

# ------------------------------------------------------------ captions: 1-3 word chunks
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

# ------------------------------------------------------------ camera moves per shot
def cam(kind, u):
    """returns (zoom, dx, dy, rot) for normalised time u in [0,1]. Never still."""
    e = ease(u)
    k = kind.lower()
    if 'punch' in k:
        z = 1.0 + 0.14 * spring(u * 0.9) if u > 0.08 else 1.0 + 0.01 * u
        return z, 0, 0, 0
    if 'pull' in k:
        return 1.12 - 0.10 * e, 0, 0, 0
    if 'orbit' in k:
        return 1.07 + 0.02 * e, -30 + 60 * e, 0, -0.8 + 1.6 * e
    if 'drift right' in k or 'pan' in k:
        return 1.08, -36 + 72 * e, 0, 0
    if 'drift left' in k:
        return 1.08, 36 - 72 * e, 0, 0
    if 'drift up' in k:
        return 1.08, 0, 30 - 60 * e, 0
    if 'drift down' in k or 'top-down' in k:
        return 1.08, 0, -30 + 60 * e, 0
    if 'whip' in k:
        return 1.10, -60 + 120 * e, 0, 0
    if 'drift' in k:
        return 1.07, -22 + 44 * e, -10 + 20 * e, 0
    # push-in default
    return 1.02 + 0.09 * e, 0, 0, 0

def apply_cam(img, z, dx, dy, rot):
    M = cv2.getRotationMatrix2D((OW / 2, OH / 2), rot, z)
    M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def whip(img, s):
    """zoom-blur whip; s in [0,1] strength"""
    if s <= 0: return img
    acc = np.zeros_like(img)
    n = 7
    for i in range(n):
        z = 1 + s * 0.35 * i / (n - 1)
        M = cv2.getRotationMatrix2D((OW / 2, OH / 2), 0, z)
        acc += cv2.warpAffine(img, M, (OW, OH), borderMode=cv2.BORDER_REFLECT)
    out = acc / n
    k = int(1 + s * 40) | 1
    out = cv2.blur(out, (k, 1))
    return out

# ------------------------------------------------------------ read clip frames
def read_clip(path):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    return fr, fps

def fit(f):
    h, w = f.shape[:2]
    s = max(OW / w, OH / h)
    f = cv2.resize(f, (int(w * s + 0.5), int(h * s + 0.5)), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
    y = (f.shape[0] - OH) // 2; x = (f.shape[1] - OW) // 2
    return f[y:y + OH, x:x + OW]

def render_shot(s):
    n = s['n']
    src = f'{ROOT}/clips/clip{n:02d}.mp4'
    frames, sfps = read_clip(src)
    nf = int(round(s['t1'] * FPS)) - int(round(s['t0'] * FPS))
    clip_len = len(frames) / sfps
    # use the clip from ~0.15s in (skip any static first frame); stretch if too short
    start = min(0.15, max(0, clip_len - s['dur']))
    speed = min(1.0, (clip_len - start) / max(s['dur'], 0.1))
    out_path = f'{OUT}/shots/s{n:02d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', out_path], stdin=subprocess.PIPE)
    g0 = int(round(s['t0'] * FPS))
    for i in range(nf):
        t_src = start + (i / FPS) * speed
        fi = min(len(frames) - 1, int(t_src * sfps))
        img = fit(frames[fi]).astype(np.float32)[..., ::-1] / 255.0   # RGB
        img = np.ascontiguousarray(img)
        u = i / max(1, nf - 1)
        z, dx, dy, rot = cam(s['camera'], u)
        img = apply_cam(img, z, dx, dy, rot)
        # whips at shot boundaries (in & out), not on the very first/last shot edges
        if n > 1 and i < WHIP:
            img = whip(img, 1 - i / WHIP)
        if n < len(shots) and i >= nf - WHIP:
            img = whip(img, (i - (nf - WHIP) + 1) / WHIP)
        img = finish(img, g0 + i)
        u8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
        txt, age = cap_at((g0 + i) / FPS)
        if txt:
            u8 = caption(u8, txt, dim=age < 3, size=64, y=1480)
        p.stdin.write(u8.tobytes())
    p.stdin.close(); p.wait()
    return out_path

if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or [s['n'] for s in shots]
    for s in shots:
        if s['n'] in which:
            print('shot', s['n'], render_shot(s), flush=True)
