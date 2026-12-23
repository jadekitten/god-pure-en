"""Menu / minigame / title pictures in English. build() -> {entry: raw bytes}"""
import sys,struct,os; sys.path.insert(0,'tools')
import numpy as np,cv2,tim,god,lh5enc,lh5
from PIL import Image,ImageDraw,ImageFont
from signs import paint,textmask,dark,light,redd,either,F
from concurrent.futures import ProcessPoolExecutor
class Pic:
    def __init__(s,e,o,row=0,b=None):
        s.e,s.o=e,o; s.b=b if b is not None else bytearray(open(f'dec/{e}.bin','rb').read()); t=s.t=tim.parse(bytes(s.b),o); n=1<<t['bpp']
        s.raw=t['clut'].reshape(-1)[row*n:row*n+n]; s.pal=tim.rgb(s.raw).astype(float); s.idx=t['img'].astype(int).copy(); s.rgb=s.pal[s.idx]
    def put(s,new):
        d=np.abs(new-s.rgb).max(2)>2; ys,xs=np.nonzero(d); ok=np.union1d(np.nonzero(s.raw)[0],[np.bincount(s.idx.reshape(-1)).argmax()]); c=new[ys,xs]
        for k in range(0,len(ys),4000): s.idx[ys[k:k+4000],xs[k:k+4000]]=ok[((c[k:k+4000,None]-s.pal[ok][None])**2*np.array([.3,.59,.11])).sum(2).argmin(1)]
        s.rgb=s.pal[s.idx]; return s
    def save(s):
        a=s.idx.astype('u1'); a=(a[:,::2]|a[:,1::2]<<4) if s.t['bpp']==4 else a
        s.b[s.t['ofs']:s.t['ofs']+a.size]=a.tobytes(); return s.b
def q(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def orbs(b,o):
    p=Pic(0,o,0,b); I=p.idx; N=['KI','MIND','HEAL','SPIRIT','SUN','JOY','POWER']; S=['K','M','H','Sp','Su','J','P']
    for y,z,names,hgt in((0,16,S,9),(16,32,N,12)):
        O=np.stack([I[y:y+z,k*z:k*z+z] for k in range(7)]); ink=O==15; ink=np.stack([cv2.dilate(a.astype('u1'),np.ones((3,3),'u1'))>0 for a in ink]) 
        V=np.where(ink,np.nan,O); import warnings; warnings.simplefilter('ignore'); m=np.nanmedian(V,0); hole=np.isnan(m); w=(~hole).astype(float); mm=np.where(hole,0,m); 
        f=cv2.GaussianBlur(mm,(0,0),1.5)/np.maximum(cv2.GaussianBlur(w,(0,0),1.5),1e-3); m=np.where(hole,f,m)
        for k,t in enumerate(names):
            C=np.round(m).clip(0,14); W=dict(KI=14,MIND=26,HEAL=26,SPIRIT=28,SUN=21,JOY=21,POWER=29).get(t,{1:7,2:11}.get(len(t))); W=min(W,z-2)
            A=np.zeros((z,z)); M=textmask(t,W,hgt,'arialbd'); M=cv2.resize(M,(W,hgt),interpolation=cv2.INTER_AREA)/255.; x=(z-W)//2; yy=(z-hgt)//2; A[yy:yy+hgt,x:x+W]=M
            on=A>.5; hal=(cv2.dilate(on.astype('u1'),np.ones((3,3),'u1'))>0)&~on&(m>0); C=np.where(hal,np.minimum(C,2),C); C=np.where(on,15,C); C[(m<.5)&~on]=0; I[y:y+z,k*z:k*z+z]=C
    r=I[161:177,69:130]; ink=(r<11); ink=cv2.dilate(ink.astype('u1'),np.ones((3,3),'u1'))>0; w=(~ink).astype(float); f=cv2.GaussianBlur(r*w,(0,0),2.5)/np.maximum(cv2.GaussianBlur(w,(0,0),2.5),1e-3); r=np.where(ink,np.round(f).clip(11,15),r)
    for t,y in(('TASTE',0),('MEMORY',8)):
        W=36 if y==0 else 44; M=cv2.resize(textmask(t,W,7,'arialbd'),(W,7),interpolation=cv2.INTER_AREA)>110; x=(61-W)//2; r[y+1:y+8,x:x+W][M]=7
    I[161:177,69:130]=r; p.save()
def hand(e,items,clear=None,ell=None):
    """items: (text,cx,cy,maxw,size,font,color,angle)"""
    p=Pic(e,0); C=p.rgb.copy(); bg=p.pal[np.bincount(p.idx.reshape(-1)).argmax()]
    if clear is None: C[:]=bg
    else:
        m=np.zeros(C.shape[:2],'u1'); [cv2.fillPoly(m,[np.int32(c)],1) for c in clear]; z=np.zeros_like(m); cv2.ellipse(z,ell[:2],ell[2:],0,0,360,1,-1); C[(m&z)>0]=bg
        n,lb,st,_=cv2.connectedComponentsWithStats((np.abs(C-bg).max(2)>2).astype('u1'))
        for k in range(1,n):
            if st[k,4]<90 and (st[k,1]>=132 or st[k,1]+st[k,3]<=109): C[lb==k]=bg
    for t,cx,cy,mw,sz,fn,col,an in items:
        f=ImageFont.truetype(F+fn,sz*4); bb=f.getbbox(t); im=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8)); ImageDraw.Draw(im).text((4-bb[0],4-bb[1]),t,255,font=f,stroke_width=3 if sz>16 else 1,stroke_fill=255)
        if im.width/4>mw: im=im.resize((mw*4,im.height),Image.LANCZOS)
        if an: im=im.rotate(an,expand=True,resample=Image.BICUBIC)
        L=Image.new('L',(1024,1024)); L.paste(im,(int(cx*4-im.width/2),int(cy*4-im.height/2))); a=np.asarray(L.resize((256,256),Image.BOX))[...,None]/255.; a=np.clip(a*1.2,0,1); C=C*(1-a)+np.array(col)*a
    p.put(C); return p.save()
def build_raw():
    R={}
    for e,o in((5,0x5c),(16,0x7050),(17,0x20)): b=bytearray(open(f'dec/{e}.bin','rb').read()); orbs(b,o); R[e]=b
    p=Pic(17,0x6240,0,R[17]); C=p.rgb.copy(); C=paint(C,'Network',q(28,22,57,30),dict(ink=light(120),col=(230,230,230),font='arialbd',region=q(27,21,64,31))); p.put(C); p.save()
    for e in range(8,15):
        p=Pic(e,0); C=p.rgb.copy(); C=paint(C,'SCRATCH 3 OF A-I/WITH A COIN',q(31,189,121,210),dict(ink=dark(95),col=(0,0,0),font='arialbd',region=q(20,185,132,212),gap=.18)); p.put(C); R[e]=p.save()
    p=Pic(18,0); C=p.rgb.copy(); O=C.copy(); g=cv2.GaussianBlur(C,(0,0),1); H,W=C.shape[:2]; x0,y0,x1,y1=69,200,229,220
    # rebuild plain gold by blending the rows above and below the lettering
    top=cv2.GaussianBlur(C[y0-4:y0].mean(0),(1,0*2+15),0); bot=cv2.GaussianBlur(C[y1:y1+4].mean(0),(1,15),0); k=np.linspace(0,1,y1-y0)[:,None,None]; rs=np.random.RandomState(3)
    C[y0:y1,x0:x1]=((1-k)*top+k*bot)[:,x0:x1]+rs.normal(0,3,(y1-y0,x1-x0,1))
    M=textmask('A Voice Calls: "Awaken!"',148,13,'georgiab'); a=cv2.resize(M,(148,13),interpolation=cv2.INTER_AREA)/255.; A=np.zeros((H,W)); A[204:217,75:223]=a
    hi=np.clip(A-np.roll(A,(-1,-1),(0,1)),0,1)[...,None]; sh=np.clip(A-np.roll(A,(1,1),(0,1)),0,1)[...,None]
    C=C*(1-.22*A[...,None]); C=C*(1-.45*sh); C=C+(np.array([250,235,150])-C)*hi*.85; p.put(C.clip(0,255)); R[18]=p.save()
    p=Pic(42,0); C=Image.fromarray(p.rgb.astype('u1')); d=ImageDraw.Draw(C); bg=tuple(int(v) for v in p.rgb[232,5]); d.rectangle((212,204,319,217),fill=bg); d.rectangle((40,218,300,232),fill=bg); f=ImageFont.truetype(F+'arial.ttf',11); d.text((218,204),'(C) Third Stage',(0,0,0),font=f); d.text((160,218),'(C) Music Chase   (C) Tatsuya Egawa',(0,0,0),font=f,anchor='ma'); Z=np.asarray(C).astype(float); y=slice(204,232); g=Z[y].mean(2,keepdims=True); m=np.zeros(Z.shape[:2],bool); m[204:218,212:]=1; m[218:232,40:300]=1; g=np.round((g-bg[0])/(-bg[0])*3)/3; Z[y]=np.where(m[y][...,None],bg[0]*(1-g),Z[y]); p.put(Z); R[42]=p.save()
    WH=(250,250,250); SB='segoeprb.ttf'; SP='segoepr.ttf'
    c=lambda e:(lambda p:tuple(p.pal[max(range(1,16),key=lambda i:(p.pal[i].max()-p.pal[i].min(),p.pal[i].sum()))]))(Pic(e,0))
    R[34]=hand(34,[('FAIL!',128,105,210,66,SB,c(34),4),("Look out, I'm throwing",128,158,190,17,SB,WH,0),('an ashtray!',128,178,170,17,SB,WH,0)])
    R[35]=hand(35,[('GAME OVER',128,100,235,46,SB,WH,2),('Too bad, huh?',128,160,170,20,SB,WH,0)])
    R[36]=hand(36,[('PASS!',128,82,200,62,SB,c(36),4),("You're a STAR!",128,155,225,34,SB,WH,3)])
    R[37]=hand(37,[('Glub...  cough...',105,70,170,20,SB,WH,3),('Th-the hot water...',150,108,185,20,SB,WH,0),('BLACKED OUT!',128,160,230,34,SB,WH,0)])
    r=c(38); R[38]=hand(38,[('GAME',132,72,62,17,SB,r,0),('ETHICS',132,87,84,17,SB,r,0),("That's as far",131,143,86,11,SB,r,0),('as you go!',133,157,72,11,SB,r,0)],[q(0,0,255,108),q(0,136,255,255)],(133,121,58,59))
    r=c(39); R[39]=hand(39,[('GAME',136,72,62,17,SB,r,0),('ETHICS',136,87,84,17,SB,r,0),('I SAID',136,142,70,18,SB,r,0),('NO!!',136,164,60,22,SB,r,0)],[q(0,0,255,105),q(0,132,255,255)],(137,117,66,62))
    R[40]=hand(40,[('MASTER',128,75,190,42,SB,WH,2),('SWIMMER!',128,117,230,42,SB,WH,2),('...You naughty thing.',128,168,200,18,SB,WH,0)])
    R[41]=hand(41,[('GO HOME',118,105,190,42,SB,c(41),28),('ALREADY!',148,140,200,42,SB,c(41),28)])
    b=bytearray(open('dec/15.bin','rb').read()); p=Pic(15,0x451834,0,b); C=p.rgb.copy()
    C=paint(C,'ED',[(1,86),(15,88),(15,102),(1,101)],dict(ink=redd(25),col=(200,40,36),font='ariblk',region=[(0,84),(17,85),(17,104),(0,104)])); C=paint(C,'KEE',[(238,77),(255,79),(255,92),(238,90)],dict(ink=redd(20),col=(200,40,36),font='ariblk',region=[(237,75),(255,77),(255,93),(237,92)])); p.put(C); R[15]=p.save()
    return R
def pack(i,b):
    r=god.raw(i); b=bytes(b)
    if i in(15,18): return b
    e=lh5enc.encode(b); assert lh5.decode(e,len(b))[0]==b
    if r[:4]==b'UWLZ': return b'UWLZ'+struct.pack('<I',len(b))+e+bytes(4)
    if 8<=i<=14: return pack8(r,b,e)
    return struct.pack('<I',len(b))+e+bytes(4)
def pack8(r,b,e):
    c,=struct.unpack_from('<I',r); al=lambda v:(v+3)&~3; tail=r[al(c+4):]; assert struct.unpack_from('<I',tail)[0]==0x200f,tail[:8].hex()
    h=struct.pack('<II',len(e)+5,len(b))+e+b'\0'; h+=bytes(al(len(e)+9)-len(h)); return h+tail
def _p(a): return a[0],pack(*a)
def build():
    R=build_raw(); os.makedirs('dec_en',exist_ok=True)
    with ProcessPoolExecutor(4) as ex: return dict(ex.map(_p,R.items()))
if __name__=='__main__':
    R=build_raw(); T=[]
    for e,o,row in((5,0x5c,0),(5,0x5c,1),(17,0x6240,0),(8,0,0),(18,0,0),(34,0,0),(35,0,0),(36,0,0),(37,0,0),(38,0,0),(39,0,0),(40,0,0),(41,0,0),(42,0,0),(15,0x451834,0)): T.append(tim.render(tim.parse(bytes(R[e]),o),row))
    C=Image.new('RGB',(1980,1560),(60,0,60))
    for k,im in enumerate(T): C.paste(im.resize((int(im.width*1.5),int(im.height*1.5)),0),(k%5*396,k//5*400) if k<13 else ((k-10)*396+(100 if k==14 else 0),800))
    C.save('mame/z1.png')
    I=[tim.render(tim.parse(bytes(R[5]),0x5c),0).crop((0,0,226,48)).resize((1130,240),0),tim.render(tim.parse(bytes(R[5]),0x5c),0).crop((60,150,140,186)).resize((400,180),0),T[4].crop((60,190,240,225)).resize((900,175),0),T[3].crop((0,180,140,240)).resize((700,300),0)]
    C=Image.new('RGB',(1140,920)); y=0
    for im in I: C.paste(im,(0,y)); y+=im.height+5
    C.save('mame/z2.png')
