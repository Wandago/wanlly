import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from cast import *
from sets import SETS
from engine import finish, cached
OUT='/home/user/wanlly/garbo/design_sheet.png'
W,H=2400,6400
sheet=Image.new('RGBA',(W,H),PAL['cream_l'])
dr=ImageDraw.Draw(sheet)
F=lambda s: ImageFont.truetype('/root/.fonts/Nunito-900.ttf',s)
def title(t,y,x=60,s=54): dr.text((x,y),t,font=F(s),fill=PAL['ink'])
def paste(img,piv,x,y,scale=1.0):
    if scale!=1.0:
        img=img.resize((int(img.width*scale),int(img.height*scale)),Image.LANCZOS); piv=(piv[0]*scale,piv[1]*scale)
    sheet.alpha_composite(img,(int(x-piv[0]),int(y-piv[1])))
title('GARBO  -  design sheet',40,s=80)
# palette
title('Locked palette',170)
sw=[('cobalt','blue'),('skin','skin (whole cast)'),('cream','pale'),('gold','accent'),('red','accent')]
for i,(k,lab) in enumerate(sw):
    x=60+i*460
    for j,suf in enumerate(['_d','','_l']):
        dr.rectangle([x+j*120,250,x+j*120+110,370],fill=PAL[k+suf],outline=PAL['ink'],width=3)
    dr.text((x,380),f'{lab}  {PAL[k]}',font=F(28),fill=PAL['ink'])
for i,k in enumerate(['ink','ink_r','lilac']):
    dr.rectangle([60+i*260,430,160+i*260,490],fill=PAL[k],outline=PAL['ink'],width=3)
    dr.text((170+i*260,440),{'ink':'ink #170b08','ink_r':'fine ink #4d140a','lilac':'eye whites'}[k],font=F(24),fill=PAL['ink'])
# cast lineup (scaled character assemblies)
title('Cast',540)
def assemble(body,head,arms,collar,expr,scale):
    b,bp=body; h,hp=head(expr); c,cp=collar
    canvas=Image.new('RGBA',(2400,3400),(0,0,0,0)); N=(1200,700)
    for (img,piv,dx,dy) in arms:
        canvas.alpha_composite(img,(int(N[0]+dx*2-piv[0]),int(N[1]+dy*2-piv[1])))
    canvas.alpha_composite(b,(int(N[0]-bp[0]),int(N[1]-bp[1])))
    canvas.alpha_composite(h,(int(N[0]-hp[0]),int(N[1]-hp[1]+20)))
    canvas.alpha_composite(c,(int(N[0]-cp[0]),int(N[1]-cp[1])))
    return canvas,N
cy=1000
# Juan (thin)
arms=[]
for s,(sa,ea,pose,lit) in [(-1,(8,6,'open',True)),(1,(8,10,'open',False))]:
    a,ap=sleeve_arm(f'ds_j{s}',sa,ea,wid=64,pose=pose,lit=lit,side=s,hand_s=1.7); arms.append((a,ap,s*142,70))
cv_,N=assemble(juan_body('full'),juan_head,arms,juan_collar(),'smug',1)
paste(cv_,N,330,cy,0.42)
arms=[]
for s in (-1,1):
    a,ap=sleeve_arm(f'ds_k{s}',10,8,upper=330,fore=300,wid=118,fill=PAL['cobalt_d'],fill_d=PAL['cobalt_dd'],pose='open',lit=s<0,ring=(s>0),hand_s=2.3,cuff=PAL['cobalt_dd'],side=s)
    arms.append((a,ap,s*300,100))
cv_,N=assemble(kuhl_body('full'),kuhl_head,arms,kuhl_collar(),'neutral',1)
paste(cv_,N,960,cy+10,0.42)
arms=[]
for s in (-1,1):
    a,ap=sleeve_arm(f'ds_h{s}',12,10,upper=220,fore=200,wid=84,fill=PAL['cobalt'],fill_d=PAL['cobalt_d'],pose='open',lit=s<0,hand_s=1.6,cuff=PAL['cream_l'],side=s,ring=(s>0))
    arms.append((a,ap,s*250,80))
cv_,N=assemble(harris_body('full'),harris_head,arms,harris_collar(),'joy',1)
paste(cv_,N,1600,cy+200,0.42)
arms=[]
for s in (-1,1):
    a,ap=sleeve_arm(f'ds_hi{s}',16,6,upper=240,fore=230,wid=74,fill=PAL['cobalt_d'],fill_d=PAL['cobalt_dd'],pose='fist',lit=s<0,hand_s=1.5,cuff=PAL['cobalt_dd'],side=s)
    arms.append((a,ap,s*205,70))
cv_,N=assemble(hitler_body(),hitler_head,arms,hitler_collar(),'anger',1)
paste(cv_,N,2120,cy+120,0.42)
for x,t in [(220,'JUAN PUJOL "GARBO"\nthin / egg dome /\npencil moustache'),(880,'THE ABWEHR HANDLER\nhuge / monocle /\njowls, peaked cap'),(1560,'THE MI5 HANDLER\nshort & round / bowler /\nwalrus moustache'),(2040,'HITLER (cameo)\nhistorical caricature')]:
    dr.multiline_text((x-120,cy+1200),t,font=F(28),fill=PAL['ink'],spacing=4)
# expressions
y0=cy+1360
title('Expressions (each lead: one head per expression)',y0)
rows=[(juan_head,['neutral','blink','anger','smug','joy','shock','fear','grief']),(kuhl_head,['neutral','blink','anger','joy','shock','grief']),
      (harris_head,['neutral','blink','anger','joy','shock','smug']),(hitler_head,['neutral','smug','anger','shock'])]
yy=y0+90
for fn,exs in rows:
    for i,e in enumerate(exs):
        img,p=fn(e); sc=260/img.height*1.0
        paste(img,(img.width/2,0),160+i*290,yy,sc)
        dr.text((110+i*290,yy+262),e,font=F(26),fill=PAL['ink'])
    yy+=320
# paper agents + props
title('The 27 agents who never existed (paper cut-outs)  +  props',yy+10)
yy+=60
for i,k in enumerate(['waiter','student','welsh']):
    img,p=paper_agent(k); paste(img,p,170+i*230,yy+700,0.42)
pd=Doc(1500,500,1.0)
seed('ds_props')
iron_cross(pd,120,200,90); mbe_medal(pd,380,200,80)
glint(pd,150,150,16); glint(pd,400,160,14)
# hands
hand(pd,620,220,s=1.6,ang=-0.6,pose='open',lit=True,ring=True)
hand(pd,820,240,s=1.6,ang=-1.2,pose='fist',lit=False)
hand(pd,1020,240,s=1.6,ang=-0.2,pose='point',lit=True)
# reichsmark note + telegram
shape(pd,[(1150,120),(1450,110),(1460,260),(1160,270)],PAL['cream_d'],line=3)
medallion(pd,1230,190,40,PAL['cream'])
for k in range(4): fine(pd,[(1290,150+k*24),(1430,148+k*24)],w=1.8)
p_img=pd.render(); sheet.alpha_composite(p_img,(860,yy+80))
yy+=760
# sets
title('Sets (depth layers, with the old-cartoon finish)',yy)
names=list(SETS)
for i,n in enumerate(names):
    S=SETS[n](); Wd,Hd=S['size']
    out=np.zeros((int(Hd*1.5),int(Wd*1.5),4),np.float32)
    for lname,fn,depth in S['layers']:
        arr,_=cached(f'set:{n}:{lname}',fn); a=arr.astype(np.float32)/255; out=a+out*(1-a[...,3:4])
    img=cv2.resize(out[...,:3],(1080,1920),interpolation=cv2.INTER_AREA)
    img=finish(img,i)
    th=Image.fromarray((img*255).astype(np.uint8)).resize((440,782),Image.LANCZOS)
    sheet.alpha_composite(th.convert('RGBA'),(60+(i%5)*464,yy+80+(i//5)*830))
    dr.text((60+(i%5)*464,yy+870+(i//5)*830-6),n.replace('_',' '),font=F(26),fill=PAL['ink'])
sheet=sheet.crop((0,0,W,min(H,yy+80+2*830+40)))
sheet.convert('RGB').save(OUT,quality=92)
print(sheet.size)
