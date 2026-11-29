import sys, time, numpy as np, cv2
from multiprocessing import Pool
from sets import SETS
from engine import cached
def flat_set(name):
    t=time.time()
    S=SETS[name](); W,H=S['size']
    out=np.zeros((int(H*1.5),int(W*1.5),4),np.float32)
    for lname,fn,depth in S['layers']:
        arr,_=cached(f'set:{name}:{lname}',fn)
        a=arr.astype(np.float32)/255
        out=a+out*(1-a[...,3:4])
    img=(out[...,:3]*255).astype(np.uint8)
    img=cv2.resize(img,(W//4,H//4),interpolation=cv2.INTER_AREA)
    return name,img,time.time()-t
if __name__=='__main__':
    names=sys.argv[1:] or list(SETS)
    with Pool(4) as p: res=p.map(flat_set,names)
    for n,_,t in res: print(n,round(t,1))
    tiles=[r[1] for r in res]
    while len(tiles)%5: tiles.append(np.zeros_like(tiles[0]))
    rows=[np.hstack(tiles[i:i+5]) for i in range(0,len(tiles),5)]
    cv2.imwrite('/tmp/claude-0/-home-user-wanlly/fa17ec4e-5908-574a-b2f1-d13617b0aa13/scratchpad/sets.png',cv2.cvtColor(np.vstack(rows),cv2.COLOR_RGB2BGR))
