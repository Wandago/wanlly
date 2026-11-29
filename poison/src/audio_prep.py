# Tighten pauses, speed up, and align script words to the narration.
import numpy as np, subprocess, json, re, sys
SR=44100
import os
ROOT=os.environ.get('ROOT','/home/user/wanlly/garbo')
A=ROOT+'/audio/'
def load(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
x=load(A+'narration.mp3')
# frame energy
hop=int(SR*0.01); n=len(x)//hop
e=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)+1e-12) for i in range(n)])
db=20*np.log10(e)
sil=db< -40
# find silent runs >= 0.15s
runs=[];i=0
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]: j+=1
        if (j-i)>=15: runs.append((i,j))
        i=j
    else: i+=1
# speech segments
segs=[];prev=0
for a,b in runs:
    if a>prev: segs.append((prev,a))
    prev=b
if prev<n: segs.append((prev,n))
segs=[(a,b) for a,b in segs if b-a>8]
print('speech segments',len(segs))
# rebuild with short fixed gaps; gap depends on original pause length
out=[];newsegs=[];t=0
pad=4  # 40ms keep around speech
for k,(a,b) in enumerate(segs):
    s0=max(0,(a-pad))*hop; s1=min(len(x),(b+pad)*hop)
    chunk=x[s0:s1]
    newsegs.append((t/SR+pad*0.01, (t+len(chunk))/SR-pad*0.01))
    out.append(chunk); t+=len(chunk)
    if k<len(segs)-1:
        orig=(segs[k+1][0]-b)*0.01
        g=0.10 if orig<0.45 else 0.18
        out.append(np.zeros(int(g*SR),np.float32)); t+=int(g*SR)
y=np.concatenate(out)
TEMPO=1.12
open(A+'tight.f32','wb').write(y.astype(np.float32).tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i',A+'tight.f32',
  '-af',f'atempo={TEMPO},apad=pad_dur=0.6','-ar','48000','-ac','2',A+'voice.wav'],check=True)
newsegs=[(a/TEMPO,b/TEMPO) for a,b in newsegs]
# --- align words to segments by DP
txt=open(ROOT+'/src/script.txt').read()
words=txt.split()
L=[len(re.sub(r'[^A-Za-z0-9]','',w))+1.5 for w in words]
punct=[1 if re.search(r'[.,?!;:"]$',w) else 0 for w in words]
W=len(words);S=len(newsegs)
cum=np.concatenate([[0],np.cumsum(L)])
tot_speech=sum(b-a for a,b in newsegs); rate=cum[-1]/tot_speech
INF=1e18
D=np.full((S+1,W+1),INF);B=np.zeros((S+1,W+1),int);D[0,0]=0
for s in range(1,S+1):
    dur=newsegs[s-1][1]-newsegs[s-1][0]
    for w in range(1,W+1):
        best=INF;bk=0
        for v in range(max(0,w-25),w):
            if D[s-1,v]>=INF: continue
            exp=(cum[w]-cum[v])/rate
            c=D[s-1,v]+((exp-dur)/max(dur,0.3))**2*4+(0 if punct[w-1] or w==W else 3)
            if c<best: best=c;bk=v
        D[s,w]=best;B[s,w]=bk
w=W;bounds=[]
for s in range(S,0,-1):
    v=B[s,w];bounds.append((v,w));w=v
bounds=bounds[::-1]
res=[]
for (v,w),(a,b) in zip(bounds,newsegs):
    seg=cum[v:w+1]-cum[v];span=b-a
    for k in range(v,w):
        res.append({'w':words[k],'t0':round(a+span*seg[k-v]/seg[-1],3),'t1':round(a+span*seg[k-v+1]/seg[-1],3)})
json.dump(res,open(A+'words.json','w'),indent=0)
for (v,w),(a,b) in zip(bounds,newsegs): print(f'{a:6.2f}-{b:6.2f}',' '.join(words[v:w]))
print('final dur',len(y)/SR/TEMPO)
