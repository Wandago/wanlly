import cv2, sys, numpy as np
rows=[]
for n in map(int, sys.argv[2:]):
    c=cv2.VideoCapture(f'clips/clip{n:02d}.mp4'); N=int(c.get(7)); fr=[]
    for k in (0, N//2, N-1):
        c.set(1,k); ok,f=c.read(); fr.append(cv2.resize(f,(240,426)))
    rows.append(np.hstack(fr))
cv2.imwrite(sys.argv[1], np.hstack(rows) if len(rows)<3 else np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows)-len(rows)%2,2)]))
