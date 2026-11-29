"""Code-generated SFX (no pack supplied), placed on impact frames, mixed under the voice.
Then concat shot files (stream copy) and mux audio (video copied)."""
import json, subprocess, numpy as np
ROOT = '/home/user/wanlly/garbo'
SR = 48000
shots = json.load(open(f'{ROOT}/plan/shots.json'))
rng = np.random.RandomState(7)

def env(n, a=0.005, r=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / r)

def whoosh(d=0.35):
    n = int(d * SR); x = rng.randn(n)
    # band-pass sweep via moving FFT filter approximation: filter noise with rising cutoff
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((f - 1800) / 1500) ** 2) + 0.3 * np.exp(-((f - 500) / 400) ** 2)
    y = np.fft.irfft(X, n)
    t = np.linspace(0, 1, n); y *= np.sin(np.pi * t) ** 1.5
    return 0.5 * y / (np.abs(y).max() + 1e-9)

def hit(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (90 * np.exp(-t * 8) + 45) * t) * env(n, 0.002, 0.12)
    y += 0.3 * rng.randn(n) * env(n, 0.001, 0.02)
    return 0.8 * y / np.abs(y).max()

def sting(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 5.5 * t) * 0.02) for f in (311, 370, 466, 622))
    y *= np.minimum(1, t / 0.03) * np.exp(-t / 0.45)
    return 0.45 * y / np.abs(y).max()

def chime(d=1.4):
    n = int(d * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for k, f in enumerate((1318, 1760, 2637)):
        y += np.sin(2 * np.pi * f * t) * np.exp(-t / (0.5 - k * 0.1)) * (t > k * 0.06)
    return 0.35 * y / np.abs(y).max()

def tick(d=0.08):
    n = int(d * SR); return 0.4 * rng.randn(n) * env(n, 0.0005, 0.01)

def place(buf, snd, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(snd))
    if i < len(buf): buf[i:j] += snd[:j - i] * g

def build_sfx(total):
    buf = np.zeros(int(total * SR) + SR)
    # whoosh peaking on every cut (whips)
    for s in shots[1:]:
        place(buf, whoosh(), s['t0'] - 0.17, 0.55)
    ev = {5: ('sting', 0.25), 9: ('hit', 0.35), 11: ('hit', 0.45), 17: ('sting', 0.2), 18: ('hit', 0.3),
          24: ('hit', 0.1), 28: ('tick', 0.3), 29: ('hit', 0.4), 32: ('chime', 0.4), 33: ('chime', 0.5),
          36: ('chime', 0.3), 9.5: None}
    S = {s['n']: s for s in shots}
    for n, v in ev.items():
        if v is None: continue
        kind, off = v
        f = dict(sting=sting, hit=hit, chime=chime, tick=tick)[kind]
        place(buf, f(), S[n]['t0'] + off, 0.6)
    # morse key ticks in the radio shots
    for n in (2, 25):
        t = S[n]['t0'] + 0.2
        while t < S[n]['t1'] - 0.2:
            place(buf, tick(), t, 0.35); t += rng.choice([0.09, 0.09, 0.27])
    # soft room tone / film hiss
    buf += 0.004 * rng.randn(len(buf))
    return buf

def main():
    total = shots[-1]['t1']
    sfx = build_sfx(total)
    st = np.stack([sfx, sfx], 1).astype(np.float32)
    st.tofile(f'{ROOT}/render/sfx.f32')
    lst = '\n'.join(f"file 'shots/s{s['n']:02d}.mp4'" for s in shots)
    open(f'{ROOT}/render/list.txt', 'w').write(lst + '\n')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{ROOT}/render/list.txt', '-c', 'copy', f'{ROOT}/render/video_only.mp4'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{ROOT}/render/video_only.mp4', '-i', f'{ROOT}/audio/voice.wav',
                    '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{ROOT}/render/sfx.f32',
                    '-filter_complex', '[1:a]volume=1.0,asplit=2[v][vk];[2:a]volume=0.55[s];[s][vk]sidechaincompress=threshold=0.05:ratio=4:attack=5:release=200[sd];[v][sd]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{ROOT}/GARBO_final.mp4'], check=True)
    print('done')

if __name__ == '__main__':
    main()
