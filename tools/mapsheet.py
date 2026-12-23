import sys,hashlib; sys.path.insert(0,'tools')
import tim
from PIL import Image,ImageDraw
Q=[]; seen=set(); T=[]; 
for i in range(96,189):
    b=open(f'dec/{i}.bin','rb').read()
    for o,x in tim.scan(b):
        if x['img'].shape!=(256,256) or x['bpp']!=8: continue
        h=hashlib.md5(x['img'].tobytes()).digest()
        if h in seen: continue
        seen.add(h)
        import numpy as np
        g=np.asarray(tim.render(x)).astype(int)
        if (g.sum(2)>60).mean()<.04: continue
        q=g[::4,::4].reshape(-1)
        if any((np.abs(q-z)<12).mean()>.985 for z in Q): continue
        Q.append(q); T.append((i,o,x))
print(len(T))
N=40
for s in range(0,len(T),N):
    C=Image.new('RGB',(8*240,5*250),(60,0,60)); d=ImageDraw.Draw(C)
    for k,(i,o,x) in enumerate(T[s:s+N]):
        C.paste(tim.render(x).resize((238,238),Image.LANCZOS),(k%8*240,k//8*250+11)); d.text((k%8*240,k//8*250),f'{i}:{o:x}',fill=(255,255,0))
    C.save(f'mame/map{s//N:02d}.png')
