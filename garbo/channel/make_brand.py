import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ANTON='/root/.fonts/Anton.ttf'; OSW='/root/.fonts/Oswald-700.ttf'
def title(base, text, font, size, cx, y, top, bot, stroke=12, glow=(255,170,60), glow_a=0.35):
    f=ImageFont.truetype(font,size); d=ImageDraw.Draw(Image.new('L',(1,1)))
    bb=d.textbbox((0,0),text,font=f); w,h=bb[2]-bb[0],bb[3]-bb[1]; pad=160
    m=Image.new('L',(w+2*pad,h+2*pad),0); ImageDraw.Draw(m).text((pad-bb[0],pad-bb[1]),text,font=f,fill=255)
    g=np.linspace(0,1,m.height)[:,None,None]
    fill=Image.fromarray(((np.array(top)*(1-g)+np.array(bot)*g)*np.ones((1,m.width,1))).astype(np.uint8))
    st=m.filter(ImageFilter.MaxFilter(stroke*2+1))
    x=int(cx-m.width/2); yy=int(y-pad)
    base.paste(Image.new('RGB',m.size,glow),(x,yy),st.filter(ImageFilter.GaussianBlur(30)).point(lambda v:int(v*glow_a)))
    base.paste(Image.new('RGB',m.size,(0,0,0)),(x+8,yy+14),st.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.8)))
    base.paste(Image.new('RGB',m.size,(26,10,6)),(x,yy),st)
    base.paste(fill,(x,yy),m)
    return h
def grain(im,amt=0.012,seed=1):
    a=np.asarray(im).astype(np.float32)/255; a+=np.random.RandomState(seed).randn(*a.shape[:2],1)*amt
    return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
GOLD=((255,236,140),(232,150,28)); CREAM=((255,246,226),(240,212,168))

# ---------------- BANNER 2560x1440 (safe area 1546x423 centred)
art=Image.open('banner_art.png').convert('RGB').resize((2560,1429),Image.LANCZOS)
B=Image.new('RGB',(2560,1440),(18,22,60)); B.paste(art,(0,5))
cx=1280
title(B,'STRANGE INK',ANTON,250,cx,560,*GOLD,stroke=13)
title(B,'TRUE STORIES TOO STRANGE TO MAKE UP',OSW,58,cx,850,*CREAM,stroke=7,glow_a=0.25)
B=grain(B); B.save('banner_2560x1440.jpg',quality=93)
# safe-area preview
P=B.copy(); d=ImageDraw.Draw(P)
d.rectangle([(2560-1546)//2,(1440-423)//2,(2560+1546)//2,(1440+423)//2],outline=(0,255,120),width=6)
d.rectangle([(2560-2560)//2,(1440-423)//2,2560,(1440+423)//2],outline=(255,60,60),width=3)
P.resize((1280,720)).save('banner_safe_area_check.jpg',quality=85)

# ---------------- LOGOS 800x800 (YouTube crops to a circle)
def logo(src,out,fill_corners=False):
    a=Image.open(src).convert('RGB').resize((800,800),Image.LANCZOS)
    if fill_corners:
        arr=np.asarray(a).copy(); yy,xx=np.mgrid[0:800,0:800]; r=np.hypot(xx-400,yy-400)
        bg=np.array([45,72,160]); arr[r>392]=bg; a=Image.fromarray(arr)
    a=grain(a,0.008,2); a.save(out,quality=95)
    prev=Image.new('RGB',(800,800),(15,15,15)); mask=Image.new('L',(800,800),0); ImageDraw.Draw(mask).ellipse([0,0,799,799],fill=255)
    prev.paste(a,(0,0),mask); return prev
p1=logo('logo_art_inkwell.png','logo_inkwell_800.jpg')
p2=logo('logo_art_nib.png','logo_nib_800.jpg',fill_corners=True)
S=Image.new('RGB',(1700,860),(15,15,15)); S.paste(p1,(30,30)); S.paste(p2,(870,30)); S.save('logo_circle_preview.jpg',quality=90)
print('ok')
