import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1620
art=Image.open('art.png').convert('RGB').resize((W,H),Image.LANCZOS)
def darken_top(im,frac=0.30):
    a=np.asarray(im).astype(np.float32)
    y=np.linspace(0,1,H)[:,None,None]
    k=np.clip((frac-y)/frac,0,1)**1.4*0.55
    return Image.fromarray((a*(1-k)+np.array([10,8,24])*k).astype(np.uint8))
def gradient_text(size,text,font,top,bot):
    f=ImageFont.truetype(font,size)
    d=ImageDraw.Draw(Image.new('L',(1,1)))
    bb=d.textbbox((0,0),text,font=f); w,h=bb[2]-bb[0],bb[3]-bb[1]
    pad=130; m=Image.new('L',(w+2*pad,h+2*pad),0)
    ImageDraw.Draw(m).text((pad-bb[0],pad-bb[1]),text,font=f,fill=255)
    g=np.linspace(0,1,m.height)[:,None]
    col=(np.array(top)*(1-g)[...,None]+np.array(bot)*g[...,None])*np.ones((1,m.width,1))
    fill=Image.fromarray(col.astype(np.uint8)).convert('RGB')
    return m,fill,pad
def stamp(base,text,font,size,y,top,bot,stroke=10,track=0,maxw=1000):
    while True:
        m,fill,pad=gradient_text(size,text,font,top,bot)
        if m.width-2*pad<=maxw: break
        size-=4
    x=(W-m.width)//2; y=y-pad+40
    # glow + shadow + stroke
    st=m.filter(ImageFilter.MaxFilter(stroke*2+1))
    glow=st.filter(ImageFilter.GaussianBlur(22))
    sh=st.filter(ImageFilter.GaussianBlur(8))
    base.paste(Image.new('RGB',m.size,(255,170,60)),(x,y),glow.point(lambda v:int(v*0.32)))
    base.paste(Image.new('RGB',m.size,(0,0,0)),(x+6,y+12),sh.point(lambda v:int(v*0.8)))
    base.paste(Image.new('RGB',m.size,(26,10,6)),(x,y),st)
    base.paste(fill,(x,y),m)
    # thin inner highlight line
    return base
def make(small,big,out,big_col=((255,236,140),(232,150,28))):
    im=darken_top(art,0.45)
    im=stamp(im,small,'/root/.fonts/Oswald-700.ttf',84,215,(255,246,226),(242,214,170),stroke=7,maxw=700)
    im=stamp(im,big,'/root/.fonts/Anton.ttf',230,290,big_col[0],big_col[1],stroke=11,maxw=820)
    # light film grain + vignette to match the video
    a=np.asarray(im).astype(np.float32)/255
    yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/(W*.7))**2+((yy-H/2)/(H*.7))**2)
    a*=np.clip(1-0.3*np.clip(r-0.6,0,1)*2,0.7,1)[...,None]
    a+=np.random.RandomState(3).randn(H,W,1)*0.012
    Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(out,quality=95)
make('THE PIRATE THEY','COULDN\'T CATCH','thumb_couldnt_catch.jpg',((255,120,90),(200,34,30)))
make('SHE BEAT','3 EMPIRES','thumb_3_empires.jpg')
make('SHE RETIRED','UNDEFEATED','thumb_undefeated.jpg')
im=[Image.open(f).resize((360,540)) for f in ('thumb_couldnt_catch.jpg','thumb_3_empires.jpg','thumb_undefeated.jpg')]
s=Image.new('RGB',(1080,540)); [s.paste(x,(i*360,0)) for i,x in enumerate(im)]; s.save('/tmp/claude-0/-home-user-wanlly/fa17ec4e-5908-574a-b2f1-d13617b0aa13/scratchpad/pth3.jpg')
