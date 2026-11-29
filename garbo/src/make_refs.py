import numpy as np, cv2, sys
sys.path.insert(0,'src')
from PIL import Image
# 1) style frames with captions removed
for n in ['medal_2','spy_50','spy_80']:
    im=cv2.imread(f'refs/{n}.png'); h,w=im.shape[:2]
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    band=np.zeros((h,w),np.uint8); band[int(h*.5):int(h*.9)]=1
    yellow=((hsv[...,0]>18)&(hsv[...,0]<38)&(hsv[...,1]>120)&(hsv[...,2]>170)).astype(np.uint8)*band
    m=cv2.dilate(yellow,np.ones((15,15),np.uint8),iterations=3)
    # keep only text-shaped regions: rows that contain lots of yellow
    out=cv2.inpaint(im,m*255,9,cv2.INPAINT_TELEA)
    cv2.imwrite(f'refs/style_{n}.png',out)
# 2) character reference sheets from the code-drawn cast
from cast import *
def sheet(name, body, headfn, arms, collar, exprs, bg=PAL['cream_l']):
    W,H=2400,2000
    S=Image.new('RGBA',(W,H),bg)
    b,bp=body; c,cp=collar
    cv=Image.new('RGBA',(2400,3600),(0,0,0,0)); N=(1200,760)
    for img,piv,dx,dy in arms: cv.alpha_composite(img,(int(N[0]+dx*2-piv[0]),int(N[1]+dy*2-piv[1])))
    cv.alpha_composite(b,(int(N[0]-bp[0]),int(N[1]-bp[1])))
    h,hp=headfn(exprs[0]); cv.alpha_composite(h,(int(N[0]-hp[0]),int(N[1]-hp[1]+20)))
    cv.alpha_composite(c,(int(N[0]-cp[0]),int(N[1]-cp[1])))
    bb=cv.getbbox(); cv=cv.crop(bb); sc=1900/cv.height; cv=cv.resize((int(cv.width*sc),1900),Image.LANCZOS)
    S.alpha_composite(cv,(max(0,500-cv.width//2),50))
    for i,e in enumerate(exprs[1:]):
        h,hp=headfn(e); bb=h.getbbox(); h=h.crop(bb); sc=600/h.height; h=h.resize((int(h.width*sc),600),Image.LANCZOS)
        S.alpha_composite(h,(1100+(i%2)*640, 60+(i//2)*650))
    S.convert('RGB').save(f'refs/char_{name}.png')
arms=[]
for s,lit in [(-1,True),(1,False)]:
    a,ap=sleeve_arm(f'r_j{s}',8,8,wid=64,pose='open',lit=lit,side=s,hand_s=1.7); arms.append((a,ap,s*142,70))
sheet('juan',juan_body('full'),juan_head,arms,juan_collar(),['smug','neutral','shock','joy','anger','blink'])
arms=[]
for s in (-1,1):
    a,ap=sleeve_arm(f'r_k{s}',10,8,upper=330,fore=300,wid=118,fill=PAL['cobalt_d'],fill_d=PAL['cobalt_dd'],pose='open',lit=s<0,ring=(s>0),hand_s=2.3,cuff=PAL['cobalt_dd'],side=s); arms.append((a,ap,s*300,100))
sheet('handler_de',kuhl_body('full'),kuhl_head,arms,kuhl_collar(),['neutral','joy','shock','grief','anger','smug'])
arms=[]
for s in (-1,1):
    a,ap=sleeve_arm(f'r_h{s}',12,10,upper=220,fore=200,wid=84,fill=PAL['cobalt'],fill_d=PAL['cobalt_d'],pose='open',lit=s<0,hand_s=1.6,cuff=PAL['cream_l'],side=s,ring=(s>0)); arms.append((a,ap,s*250,80))
sheet('handler_uk',harris_body('full'),harris_head,arms,harris_collar(),['neutral','joy','shock','anger','blink','smug'])
arms=[]
for s in (-1,1):
    a,ap=sleeve_arm(f'r_hi{s}',16,6,upper=240,fore=230,wid=74,fill=PAL['cobalt_d'],fill_d=PAL['cobalt_dd'],pose='fist',lit=s<0,hand_s=1.5,cuff=PAL['cobalt_dd'],side=s); arms.append((a,ap,s*205,70))
sheet('dictator',hitler_body(),hitler_head,arms,hitler_collar(),['neutral','smug','anger','shock','blink','neutral'])
# agents
S=Image.new('RGBA',(1500,1000),PAL['cream_l'])
for i,k in enumerate(['waiter','student','welsh']):
    img,p=paper_agent(k); bb=img.getbbox(); img=img.crop(bb); sc=900/img.height; img=img.resize((int(img.width*sc),900),Image.LANCZOS)
    S.alpha_composite(img,(60+i*480,50))
S.convert('RGB').save('refs/char_agents.png')
print('ok')
