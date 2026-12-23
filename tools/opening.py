"""English frames for OPENNING.STR -> mov/new/NNNN.png"""
import numpy as np,cv2,os,sys
from PIL import Image,ImageDraw,ImageFont
FD='C:/Windows/Fonts/'; TX='The Great King of Terror descended'; V='1999 JULY'
L=lambda k:np.asarray(Image.open(f'mov/op/OPENNING.str[0][{k:04d}].png').convert('RGB')).astype(float)
os.makedirs('mov/new',exist_ok=True)
def save(k,a): Image.fromarray(np.clip(a,0,255).round().astype('u1')).save(f'mov/new/{k:04d}.png')
def text(t,w,h,fn='timesbd.ttf',ss=4):
    """tight mask of t fitted into w x h"""
    f=ImageFont.truetype(FD+fn,400); b=f.getbbox(t); im=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(im).text((-b[0],-b[1]),t,255,font=f); return np.asarray(im.resize((int(w),int(h)),Image.LANCZOS if w<b[2] else Image.BICUBIC))/255.
def natural(t,size,fn='timesbd.ttf'):
    f=ImageFont.truetype(FD+fn,size*4); a,d=f.getmetrics(); im=Image.new('L',(int(f.getlength(t))+16,a+d)); ImageDraw.Draw(im).text((8,0),t,255,font=f); return np.asarray(im.resize((im.width//4,im.height//4),Image.LANCZOS))/255.
def vstrip(pitch,size,gap,W=320):
    n=len(V)-1; H=int(n*pitch+gap); S=np.zeros((H,W)); y=0
    for c in V:
        if c==' ': y+=gap; continue
        m=natural(c,size); m=m[:, :]; ys=np.nonzero(m.max(1)>.05)[0]; xs=np.nonzero(m.max(0)>.05)[0]; m=m[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
        yy=int(y+(pitch-m.shape[0])/2); xx=int(W/2-m.shape[1]/2); S[yy:yy+m.shape[0],xx:xx+m.shape[1]]=np.maximum(S[yy:yy+m.shape[0],xx:xx+m.shape[1]],m[:H-yy]); y+=pitch
    return S
def comp(bg,M,col=0): return bg*(1-M[...,None])+col*M[...,None]
def white(): return np.full((240,320,3),np.median(L(567)))
def pos(M,x,y):
    """paste M at integer x,y on 240x320 canvas"""
    C=np.zeros((240,320)); h,w=M.shape; x0,y0=max(0,x),max(0,y); x1,y1=min(320,x+w),min(240,y+h)
    if x1>x0 and y1>y0: C[y0:y1,x0:x1]=M[y0-y:y1-y,x0-x:x1-x]
    return C
def main():
    out=[]
    S=vstrip(165,215,90)
    for k in range(567,599): save(k,comp(white(),pos(S,0,int(240-(k-567)*(240+S.shape[0])/30.5)))); out.append(k)
    H=natural(TX,168); sp=(320+H.shape[1])/29.5
    for k in range(615,646): save(k,comp(white(),pos(H,int(320-(k-615.3)*sp),int(120-H.shape[0]*.5)))); out.append(k)
    vs=vstrip(24.5,31,30); h=natural(TX,17); h=cv2.resize(h,(272,int(h.shape[0]*272/h.shape[1])),interpolation=cv2.INTER_AREA)
    Vs=pos(vs,0,120-vs.shape[0]//2); Hs=pos(h,160-h.shape[1]//2,120-h.shape[0]//2)
    for a in(706,817,932): save(a,comp(white(),np.clip(Vs*1.15,0,1))); save(a+1,comp(white(),np.clip(Hs*1.25,0,1))); out+=[a,a+1]
    h2=cv2.resize(natural(TX,19),(296,None) if 0 else (296,27),interpolation=cv2.INTER_AREA); v2=vstrip(25.5,32,32)
    T=np.clip(np.maximum(pos(v2,0,120-v2.shape[0]//2),pos(h2,12,120-13))*1.25,0,1)
    M0=L(1123).mean(2)/255.; hard=M0>.85; mask=(cv2.dilate((M0>.08).astype('u1'),np.ones((5,5),'u1'))>0).astype('u1')
    for k in range(1097,1134):
        F=L(k); t=np.median(F[hard],0)
        if k<=1123: G=np.broadcast_to(np.median(F[~mask.astype(bool)],0),F.shape).copy()
        else: G=cv2.GaussianBlur(cv2.inpaint(F.round().astype('u1'),mask,5,cv2.INPAINT_TELEA).astype(float),(0,0),1.2)
        save(k,comp(G,T,t)); out.append(k)
    sub=natural('A Voice Calls: “Awaken!”',13); ys=np.nonzero(sub.max(1)>.1)[0]; sub=np.clip(sub[ys[0]:ys[-1]+1]*1.3,0,1); W=sub.shape[1]; x0=160-W//2
    for k in range(1486,1599):
        F=L(k); g=np.median(F[200:].mean(2))-F.mean(2); g[:178 if k<1546 else 0]=0; g[:,:80]=0; g[:,240:]=0; d=g>(9 if k>=1546 else max(12,.16*np.median(F[200:]))); al=min(1,np.percentile(g[g>4],97)/190) if k>=1546 and (g>4).sum()>20 else 1
        if d.sum()<6: continue
        r=np.nonzero(d.any(1))[0]; xs=np.nonzero(d.any(0))[0]; full=k>1518; f=1. if full else (xs[-1]-92)/(200-92)
        bg=np.median(F[200:],(0,1)); F=F.copy(); F[max(0,r[0]-4):r[-1]+5,80:240]=bg
        yb=r[-1] if r[0]>0 else r[-1]; m=sub.copy()
        if f<1: xx=np.arange(W); m*=np.clip((f*W+4-xx)/10,0,1)[None]
        P=pos(m,x0,yb-sub.shape[0]+1+(1 if full or 1 else 0)); save(k,comp(F,P*al,np.array([10,10,10.])*(bg/248))); out.append(k)
    open('mov/new/list.txt','w').write(' '.join(map(str,out))); print(len(out),out[0],out[-1]); return out
if __name__=='__main__':
    o=main(); R=[569,572,575,578,582,586,590,594,617,620,623,626,630,634,638,642,706,707,1119,1121,1123,1127,1131,1133]+[k for k in o if k>1480][::9]
    C=Image.new('RGB',(8*242,((len(R)+7)//8)*194)); d=ImageDraw.Draw(C)
    for i,k in enumerate(R): C.paste(Image.open(f'mov/new/{k:04d}.png').resize((240,180),Image.LANCZOS),(i%8*242,i//8*194+12)); d.text((i%8*242,i//8*194),str(k),fill=(255,255,0))
    C.save('mov/sheet/o3.png')
