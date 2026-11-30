"""Wanlly channel branding: banner (2560x1440) + logo (800x800, stylized W)."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '../garbo/channel')
ANTON='/root/.fonts/Anton.ttf'; OSW='/root/.fonts/Oswald-700.ttf'
def title(base, text, font, size, cx, y, top, bot, stroke=12, glow=(255,170,60), glow_a=0.35, track=0):
    f=ImageFont.truetype(font,size); d=ImageDraw.Draw(Image.new('L',(1,1)))
    # letter-spaced layout
    ws=[d.textbbox((0,0),c,font=f) for c in text]; adv=[f.getlength(c)+track for c in text]
    w=int(sum(adv)-track); bb=d.textbbox((0,0),text,font=f); h=bb[3]-bb[1]; pad=160
    m=Image.new('L',(w+2*pad,h+2*pad),0); dm=ImageDraw.Draw(m); x0=pad
    for c,a in zip(text,adv): dm.text((x0,pad-bb[1]),c,font=f,fill=255); x0+=a
    g=np.linspace(0,1,m.height)[:,None,None]
    fill=Image.fromarray(((np.array(top)*(1-g)+np.array(bot)*g)*np.ones((1,m.width,1))).astype(np.uint8))
    st=m.filter(ImageFilter.MaxFilter(stroke*2+1))
    x=int(cx-m.width/2); yy=int(y-pad)
    base.paste(Image.new('RGB',m.size,glow),(x,yy),st.filter(ImageFilter.GaussianBlur(30)).point(lambda v:int(v*glow_a)))
    base.paste(Image.new('RGB',m.size,(0,0,0)),(x+8,yy+14),st.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*0.8)))
    base.paste(Image.new('RGB',m.size,(26,10,6)),(x,yy),st)
    base.paste(fill,(x,yy),m)
def grain(im,amt=0.012,seed=1):
    a=np.asarray(im).astype(np.float32)/255; a+=np.random.RandomState(seed).randn(*a.shape[:2],1)*amt
    return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
GOLD=((255,236,140),(232,150,28)); CREAM=((255,246,226),(240,212,168))

if 'banner' in sys.argv:
    art=Image.open('banner_art_generic.png').convert('RGB').resize((2560,1429),Image.LANCZOS)
    B=Image.new('RGB',(2560,1440),(18,22,60)); B.paste(art,(0,5))
    # soften the centre so the title pops
    a=np.asarray(B).astype(np.float32); yy,xx=np.mgrid[0:1440,0:2560]
    r=np.sqrt(((xx-1280)/700)**2+((yy-700)/260)**2); a*=(1-0.28*np.clip(1.4-r,0,1))[...,None]
    B=Image.fromarray(a.astype(np.uint8))
    title(B,'WANLLY',ANTON,270,1280,540,*GOLD,stroke=14,track=18)
    title(B,'STORIES WORTH TELLING, DRAWN BY HAND',OSW,58,1280,850,*CREAM,stroke=7,glow_a=0.25)
    B=grain(B); B.save('banner_2560x1440.jpg',quality=93)
    P=B.copy(); d=ImageDraw.Draw(P)
    d.rectangle([(2560-1546)//2,(1440-423)//2,(2560+1546)//2,(1440+423)//2],outline=(0,255,120),width=6)
    P.resize((1280,720)).save('banner_safe_area_check.jpg',quality=85)

if 'logo' in sys.argv:
    a=Image.open('logo_art.png').convert('RGB').resize((800,800),Image.LANCZOS)
    a=grain(a,0.008,2); a.save('logo_800.jpg',quality=95)
    prev=Image.new('RGB',(800,800),(15,15,15)); mask=Image.new('L',(800,800),0); ImageDraw.Draw(mask).ellipse([0,0,799,799],fill=255)
    prev.paste(a,(0,0),mask); prev.save('logo_circle_preview.jpg',quality=90)
print('ok')
