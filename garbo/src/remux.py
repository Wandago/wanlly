"""Remix a project's audio WITHOUT transition whooshes and mux onto render/video_only.mp4.
usage: python3 remux.py <project> <out.mp4>   (project = garbo | poison | pirate)"""
import sys, importlib.util, subprocess, numpy as np
proj, out = sys.argv[1], sys.argv[2]
ROOT = f'/home/user/wanlly/{proj}'
spec = importlib.util.spec_from_file_location('snd', f'{ROOT}/src/sound.py')
snd = importlib.util.module_from_spec(spec); spec.loader.exec_module(snd)
snd.whoosh = lambda d=0.35: np.zeros(1)          # no whoosh on transitions
sfx = snd.build_sfx(snd.shots[-1]['t1'])
np.stack([sfx, sfx], 1).astype(np.float32).tofile(f'{ROOT}/render/sfx_nowhoosh.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{ROOT}/render/video_only.mp4', '-i', f'{ROOT}/audio/voice.wav',
                '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', f'{ROOT}/render/sfx_nowhoosh.f32',
                '-filter_complex', '[1:a]volume=1.0,asplit=2[v][vk];[2:a]volume=0.45[s];[s][vk]sidechaincompress=threshold=0.05:ratio=4:attack=5:release=200[sd];[v][sd]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-crf', '22', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{ROOT}/{out}'], check=True)
print('done', out)
