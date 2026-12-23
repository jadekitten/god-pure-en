import sys,glob,os; sys.path.insert(0,'tools')
import numpy as np,cv2,tim
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
im=np.asarray(Image.open(sorted(glob.glob('mame/snap/vis0/*.png'))[0]).convert('RGB')); T=im[104:119,186:198].copy()
im=np.asarray(Image.open(sorted(glob.glob('mame/snap/vis1/*.png'))[0]).convert('RGB')); T2=im
def f(m):
    r=[]; d=open(f'dec/{m}.bin','rb').read()
    for o,x in tim.scan(d):
        R=np.asarray(tim.render(x).convert('RGB'))
        if R.shape[0]<16 or R.shape[1]<16: continue
        for n,t in(('m',T),):
            s=cv2.matchTemplate(R,t,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(s)
            if v>.8: r.append((m,hex(o),x['bpp'],n,round(float(v),2),p))
    return r
if __name__=='__main__':
    Image.fromarray(T).resize((120,150)).save('mame/z2.png')
    with ProcessPoolExecutor(8) as X:
        for r in X.map(f,[int(os.path.basename(p)[:-4]) for p in glob.glob('dec/*.bin')]):
            for q in r: print(*q)
