"""zoom.py out scale  map:ofs:x0,y0,x1,y1 ...   -> labelled crops with 8px grid ticks"""
import sys; sys.path.insert(0,'tools')
import tim
from PIL import Image,ImageDraw
import os
def img(m,o,en=None): f=f'dec_en/{m:03d}.bin'; return tim.render(tim.parse(open(f if (en if en is not None else 'JP' not in os.environ) and os.path.exists(f) else f'dec/{m}.bin','rb').read(),o))
if __name__=='__main__':
    out,sc=sys.argv[1],int(sys.argv[2]); X=[]
    for a in sys.argv[3:]:
        m,o,r=a.split(':'); r=[int(v) for v in r.split(',')]; X.append((f'{m}:{o}',r,img(int(m),int(o,16)).crop(r)))
    W=1900; x=y=0; h=0; P=[]
    for n,r,im in X:
        w=im.width*sc+34; hh=im.height*sc+24
        if x+w>W: x=0; y+=h; h=0
        P.append((x,y)); x+=w; h=max(h,hh)
    C=Image.new('RGB',(W,y+h),(50,0,50)); d=ImageDraw.Draw(C)
    for (n,r,im),(x,y) in zip(X,P):
        C.paste(im.resize((im.width*sc,im.height*sc),0),(x+28,y+22)); d.text((x+28,y),n,fill=(255,255,0))
        for v in range((r[0]+9)//10*10,r[2],10): d.line((x+28+(v-r[0])*sc,y+18,x+28+(v-r[0])*sc,y+21),fill=(255,255,255)); d.text((x+28+(v-r[0])*sc-6,y+9),str(v),fill=(170,255,170))
        for v in range((r[1]+9)//10*10,r[3],10): d.line((x+24,y+22+(v-r[1])*sc,x+27,y+22+(v-r[1])*sc),fill=(255,255,255)); d.text((x+2,y+16+(v-r[1])*sc),str(v),fill=(170,255,170))
    C.save(out)
