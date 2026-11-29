import json, os
from PIL import Image, ImageDraw, ImageFont
ROOT='/home/user/wanlly/poison'
shots=json.load(open(f'{ROOT}/plan/shots.json'))
F=ImageFont.truetype('/root/.fonts/Nunito-900.ttf',22); F2=ImageFont.truetype('/root/.fonts/Nunito-800.ttf',17)
tw,th=300,533; cols=8; rows=(len(shots)+cols-1)//cols
S=Image.new('RGB',(cols*(tw+12)+12,rows*(th+96)+12),'#f3e4bb'); d=ImageDraw.Draw(S)
for i,s in enumerate(shots):
    x=12+(i%cols)*(tw+12); y=12+(i//cols)*(th+96)
    p=f"{ROOT}/keyframes/kf{s['n']:02d}.png"
    if os.path.exists(p): S.paste(Image.open(p).convert('RGB').resize((tw,th),Image.LANCZOS),(x,y))
    else: d.rectangle([x,y,x+tw,y+th],fill='#5b5bb4'); d.text((x+90,y+250),'rendering…',font=F,fill='#f3e4bb')
    d.text((x,y+th+4),f"{s['n']}. {s['framing']}  {s['t0']:.1f}-{s['t1']:.1f}s",font=F,fill='#170b08')
    w=s['words']; w=w if len(w)<38 else w[:36]+'…'
    d.text((x,y+th+32),'"'+w+'"',font=F2,fill='#4d140a')
    d.text((x,y+th+56),(s['acting']+' / '+s['camera'])[:40],font=F2,fill='#3c3a86')
S.save(f'{ROOT}/contact_sheet.jpg',quality=88)
