"""Redraw Japanese signs in the map pictures. patched(i) -> bytes of dec/i.bin with signs in English.
sign = (map, [page offsets TL,TR,BL,BR], text, quad(TL,TR,BR,BL in canvas px), opts)"""
import sys,os; sys.path.insert(0,'tools')
import numpy as np,cv2,tim,glob
from PIL import Image,ImageDraw,ImageFont
F='C:/Windows/Fonts/'
def lum(a): return a@np.array([.3,.59,.11])
def dark(t): return lambda a:lum(a)<t
def light(t): return lambda a:lum(a)>t
def red(a): return (a[...,0]-np.maximum(a[...,1],a[...,2]))>18
def redd(t): return lambda a:(a[...,0]-np.maximum(a[...,1],a[...,2]))>t
def mag(a): return (np.minimum(a[...,0],a[...,2])-a[...,1])>25
def allp(a): return np.ones(a.shape[:2],bool)
def either(*f): return lambda a:np.logical_or.reduce([g(a) for g in f])
A96=[0x2f004,0x3f228,0x4f44c,0x5f670]; S96=[0x14b44c,0x15b670]
C1=[0xc7804,0xd7a28,0xe7c4c,0xf7e70]; C2=[0x1b3804,0x1c3a28,0x1d3c4c,0x1e3e70]; C3=[0x28f804,0x29fa28]
S=[
(96,A96,'SOBA',[(63,22),(108,22),(107,34),(64,34)],dict(ink=dark(58),col=(28,16,8),font='ariblk',region=[(56,20),(114,20),(112,37),(58,37)])),
(96,A96,'CLINIC',[(230,28),(279,28),(279,39),(230,38)],dict(ink=dark(125),col=(50,52,44),font='arialbd',pad=1)),
(96,A96,'SLOW',[(248,117),(215,117),(215,95),(248,95)],dict(ink=light(175),col=(248,248,248),font='ariblk')),
(96,A96,'SLOW',[(204,262),(238,262),(238,284),(204,284)],dict(ink=light(175),col=(248,248,248),font='ariblk')),
(97,[0x32c4c],'BEWARE',[(189,77),(231,79),(231,87),(189,86)],dict(ink=dark(120),col=(24,40,16),font='ariblk')),
(97,[0x32c4c],'BOAR!',[(189,87),(214,87),(214,96),(189,96)],dict(ink=either(redd(5),dark(125)),col=(190,60,30),font='ariblk')),
(98,[0x2e004],'TSUKUBANE',[(165,57),(244,69),(244,79),(165,70)],dict(ink=dark(48),col=(20,14,14),font='ariblk',pad=1)),
(98,[0x3e228],'GIFTS',[(177,170),(212,170),(207,180),(180,179)],dict(ink=dark(88),col=(56,10,0),font='ariblk',region=[(171,169),(180,167),(200,167),(217,173),(210,182),(200,179),(180,180)])),
(105,C1,'HOSPITAL',[(166,69),(196,71),(195,83),(165,80)],dict(ink=dark(105),col=(28,16,16),font='arialbd',region=[(165,67),(197,69),(196,85),(164,82)])),
(105,C1,'DANGER!',[(238,75),(278,76),(277,87),(237,85)],dict(ink=redd(30),col=(190,20,30),font='ariblk',halo=(225,205,120))),
(105,C2,'SHOPPING SPREE',[(17,79),(114,38),(122,64),(33,104)],dict(ink=either(light(95),dark(22)),col=(225,205,175),font='ariblk',shadow=(20,0,0),pad=2)),
(105,C2,'NANIWA HOTEL',[(66,248),(127,212),(134,222),(74,257)],dict(ink=dark(110),col=(45,10,15),font='ariblk',pad=1)),
(105,C2,'TSUTENKAKU',[(358,29),(421,56),(415,72),(352,46)],dict(ink=either(redd(40),light(165),lambda a:(a[...,1]-a[...,0])>45),col=(255,10,10),font='ariblk',shadow=(200,255,215))),
(105,C3,'WAR ROOM',[(58,52),(89,110),(72,114),(47,58)],dict(ink=dark(52),col=(12,6,12),font='ariblk',pad=1)),
(105,C3,'BLESS HQ',[(363,155),(394,89),(410,99),(380,168)],dict(ink=dark(50),col=(12,8,26),font='ariblk',pad=1)),
(105,C3,'KEEP OUT',[(222,127),(284,131),(285,142),(222,138)],dict(ink=lambda a:(a[...,0]>110)&(a[...,1]<62),col=(165,20,24),font='ariblk')),
(106,[0x9f004],'REC ROOM',[(70,4),(103,4),(103,14),(70,14)],dict(ink=mag,col=(184,40,168),font='arialbd',flat=1)),
(106,[0x9f004],'No.1 GYM',[(134,3),(169,3),(169,14),(134,14)],dict(ink=dark(165),col=(24,24,24),font='arialbd')),
(106,[0xaf228],'DOJO',[(12,2),(54,2),(54,14),(12,14)],dict(ink=dark(165),col=(16,16,16),font='ariblk')),
(106,[0xaf228],'RESTAURANT',[(11,31),(54,31),(54,41),(11,41)],dict(ink=allp,flat=(240,248,240),col=(40,140,24),font='arialbd')),
(106,[0xaf228],'CASINO',[(9,68),(53,68),(53,75),(9,75)],dict(ink=allp,flat=(248,248,240),col=(190,110,16),font='ariblk')),
(106,[0xaf228],'ROYAL HOTEL',[(8,98),(58,98),(58,106),(8,106)],dict(ink=allp,flat=(248,240,248),col=(180,24,72),font='arialbd')),
(106,[0xf3004],'CASINO',[(196,35),(236,35),(236,46),(196,46)],dict(ink=allp,flat=(8,4,8),col=(248,32,32),font='ariblk',ital=1)),
(106,[0x1fdc4c],'CAPITAL',[(31,35),(31,73),(20,73),(20,35)],dict(ink=dark(150),col=(24,24,24),font='arialbd')),
(109,[0x18804,0x28a28],'CLOSED',[(21,134),(71,134),(71,155),(21,155)],dict(ink=redd(10),col=(178,30,36),font='ariblk',region=[(19,131),(78,131),(78,157),(19,157)])),
(109,[0x18804,0x28a28],'KEEP OUT',[(262,130),(317,132),(317,148),(263,147)],dict(ink=either(redd(6),dark(110)),col=(178,40,44),font='ariblk')),
(109,[0x18804,0x28a28],'STOP!',[(269,148),(294,149),(294,157),(269,157)],dict(ink=dark(125),col=(60,64,72),font='ariblk')),
(113,[0x55228],'OSORE INN',[(9,56),(54,34),(58,45),(12,64)],dict(ink=dark(88),col=(44,38,32),font='ariblk',region=[(3,58),(50,33),(58,35),(58,47),(12,66),(3,66)])),
(115,[0x4aa28],'MIRAGE',[(126,234),(162,234),(162,244),(126,244)],dict(ink=dark(100),col=(56,20,20),font='ariblk')),
(119,[0x54804],'MARKET',[(67,182),(113,169),(114,181),(68,194)],dict(ink=dark(34),col=(18,6,2),font='ariblk',region=[(65,181),(116,167),(117,182),(67,196)])),
(119,[0x54804,0x64a28,0x74c4c,0x84e70],'SNOW HOTEL',[(317,158),(393,174),(393,189),(317,172)],dict(ink=mag,col=(224,64,232),font='ariblk',inp=1)),
(124,[0x62804],'B',[(71,89),(90,89),(90,107),(71,107)],dict(ink=dark(105),col=(58,50,44),font='ariblk')),
(124,[0x62804],'A',[(98,92),(117,92),(117,108),(98,108)],dict(ink=dark(105),col=(58,50,44),font='ariblk')),
(124,[0x62804],'T',[(126,89),(145,89),(145,107),(126,107)],dict(ink=dark(105),col=(58,50,44),font='ariblk')),
(124,[0x62804],'H',[(153,89),(172,89),(172,107),(153,107)],dict(ink=dark(105),col=(58,50,44),font='ariblk')),
(124,[0x62804],'MEN',[(75,141),(93,141),(93,156),(75,156)],dict(ink=light(88),col=(190,190,190),font='ariblk')),
(124,[0x62804],'WO/MEN',[(147,139),(163,139),(163,157),(147,157)],dict(ink=light(88),col=(190,190,190),font='ariblk')),
(124,[0x51228],'W',[(45,2),(53,2),(53,10),(45,10)],dict(ink=light(100),col=(220,220,232),font='arialbd')),
(124,[0x51228],'M',[(76,2),(84,2),(84,10),(76,10)],dict(ink=light(100),col=(220,220,232),font='arialbd')),
(124,[0x72a28,0x82c4c],'LOOK AFTER/YOURSELF!',[(149,22),(211,19),(211,37),(149,40)],dict(ink=dark(105),col=(56,44,40),font='ariblk')),
(124,[0x72a28],'LADIES',[(80,102),(136,87),(137,112),(82,125)],dict(ink=dark(48),col=(18,16,24),font='ariblk',pad=1)),
(124,[0x82c4c,0x92e70],'NO PEEPING!',[(186,21),(239,51),(239,66),(186,38)],dict(ink=dark(90),col=(36,26,22),font='ariblk',pad=1)),
(124,[0x82c4c,0x92e70],'NO LOOKING!',[(247,60),(277,103),(277,118),(247,76)],dict(ink=dark(62),col=(20,12,8),font='ariblk')),
(124,[0x82c4c],'NO!',[(123,85),(141,81),(141,88),(123,92)],dict(ink=dark(95),col=(28,26,30),font='ariblk')),
(124,[0x82c4c],'NO!',[(88,103),(103,97),(104,104),(89,109)],dict(ink=dark(80),col=(28,26,30),font='ariblk')),
(124,[0x92e70],'SOAK UP TO/YOUR NECK!',[(30,168),(73,180),(73,196),(30,186)],dict(ink=dark(120),col=(60,56,60),font='arialbd')),
(106,[0x1fdc4c],'MAYOR',[(197,76),(197,112),(186,112),(186,76)],dict(ink=dark(150),col=(24,24,24),font='arialbd')),
(106,[0x1fdc4c],'M',[(98,90),(125,90),(125,115),(98,115)],dict(ink=lambda a:(a[...,2]>66)&(a[...,1]<100),col=(196,72,112),font='ariblk',keep=lambda a:a[...,1]>74,region=[(97,88),(127,88),(131,102),(127,117),(97,117),(93,102)])),
(106,[0x9f004],'REC ROOM',[(158,68),(191,68),(191,78),(158,78)],dict(ink=mag,col=(184,40,168),font='arialbd',flat=1)),
(106,[0x9f004],'No.1 GYM',[(62,115),(97,115),(97,126),(62,126)],dict(ink=dark(165),col=(24,24,24),font='arialbd')),
(148,[0xd8804],'TEMP',[(4,99),(43,99),(43,115),(4,115)],dict(ink=dark(150),col=(8,8,8),font='ariblk')),
(175,[0x1d004,0x2d228],'BUN',[(199,216),(221,216),(221,226),(199,226)],dict(ink=redd(12),col=(228,60,60),font='ariblk',nodil=1,region=[(203,210),(217,210),(223,215),(224,221),(222,227),(216,232),(204,232),(198,227),(196,221),(198,214)])),
(175,[0x1d004,0x2d228],'WE BUY/RARE BUNS',[(317,66),(287,136),(263,131),(293,63)],dict(ink=dark(62),col=(24,20,24),font='ariblk',pad=2)),
(175,[0x3d44c],'NOT/FOR/SALE',[(110,2),(147,2),(147,84),(112,84)],dict(ink=redd(25),col=(176,20,12),font='ariblk',gap=.12)),
(175,[0x5f004],'BUN KING',[(128,38),(175,42),(173,55),(127,51)],dict(ink=either(dark(60),lambda a:(a[...,0]>190)&(a[...,1]>95)),col=(255,214,60),font='ariblk',shadow=(60,0,0))),
]
for k,(y,p) in enumerate([(158,0),(214,0),(14,1),(70,1)]):
    o=[0x1fdc4c,0x20de70][p]; S.append((106,[o],'M',[(98,y-12),(125,y-12),(125,y+13),(98,y+13)],dict(ink=lambda a:a[...,2]>66,col=(196,72,112),font='ariblk',region=[(97,y-14),(127,y-14),(131,y),(127,y+15),(97,y+15),(93,y)])))
for y,p in [(131,0),(187,0),(243,0),(43,1),(99,1)]:
    S.append((106,[[0x1fdc4c,0x20de70][p]],'NUMBER 1',[(90,y-3),(133,y-3),(133,y+5),(90,y+5)],dict(ink=lambda a:a[...,2]>66,col=(196,72,112),font='arialbd')))
def ttf(name,s): return ImageFont.truetype(F+dict(ariblk='ariblk.ttf',impact='impact.ttf').get(name,name+'.ttf'),s)
def textmask(text,w,h,font,gap=.05,ital=0,K=16):
    """tight text block scaled to w x h (returned at K x)"""
    L=text.split('/'); W,H=int(w*K),int(h*K); M=Image.new('L',(W,H)); lh=H*(1-gap*(len(L)-1))/len(L); y=0
    for t in L:
        f=ttf(font,200); bb=f.getbbox(t); im=Image.new('L',(bb[2]-bb[0]+(60 if ital else 0),bb[3]-bb[1])); ImageDraw.Draw(im).text((-bb[0],-bb[1]),t,255,font=f)
        if ital: im=im.transform(im.size,Image.AFFINE,(1,.25,-50,0,1,0),Image.BILINEAR)
        tw=min(W,int(im.width*lh/im.height*1.25)); im=im.resize((max(1,tw),max(1,int(lh))),Image.LANCZOS); M.paste(im,((W-tw)//2,int(y))); y+=lh+H*gap
    return np.asarray(M)
def paint(C,text,quad,o):
    """C float rgb canvas (modified copy returned)"""
    O=C; C=C.copy(); h,w=C.shape[:2]; q=np.float32(quad); reg=np.zeros((h,w),'u1'); r=np.float32(o.get('region',quad)); cv2.fillPoly(reg,[np.int32(np.round(r))],1)
    p=o.get('pad',0)
    if p: reg=cv2.dilate(reg,np.ones((3,3),'u1'),iterations=p)
    ink=(o['ink'](C)&(reg>0)).astype('u1'); fl=o.get('flat')
    if isinstance(fl,tuple): C[ink>0]=fl
    else:
        ink=cv2.dilate(ink,np.ones((3,3),'u1'))&reg if not o.get('nodil') else ink
        src=((reg if not o.get('inp') else np.ones_like(reg))>0)&(ink==0)
        num=np.zeros_like(C); den=np.zeros((h,w))
        for s in (2.,4.,9.):
            m=src.astype(float); n=cv2.GaussianBlur(C*m[...,None],(0,0),s); d=cv2.GaussianBlur(m,(0,0),s); g=(den<.03)&(d>1e-4); num[g]=n[g]/d[g][:,None]; den=np.where(g,d,den)
        rng=np.random.RandomState(7); res=C[src].std(0).mean() if src.any() else 0
        C[ink>0]=np.clip(num[ink>0]+rng.normal(0,min(6,res*.25),(int((ink>0).sum()),1)),0,255)
    W=(np.linalg.norm(q[1]-q[0])+np.linalg.norm(q[2]-q[3]))/2; H=(np.linalg.norm(q[3]-q[0])+np.linalg.norm(q[2]-q[1]))/2
    M=textmask(text,W,H,o['font'],o.get('gap',.08),o.get('ital',0)); K=6
    P=cv2.getPerspectiveTransform(np.float32([(0,0),(M.shape[1],0),(M.shape[1],M.shape[0]),(0,M.shape[0])]),(q)*K)
    big=cv2.warpPerspective(cv2.GaussianBlur(M,(0,0),1),P,(w*K,h*K),flags=cv2.INTER_AREA); al=cv2.resize(big,(w,h),interpolation=cv2.INTER_AREA)/255.; al=np.clip(al*1.25,0,1)
    if 'halo' in o: d=cv2.dilate(al,np.ones((3,3))); C=C*(1-d[...,None]*.7)+np.array(o['halo'])*d[...,None]*.7
    if 'shadow' in o: d=np.roll(al,(1,1),(0,1)); C=C*(1-d[...,None])+np.array(o['shadow'])*d[...,None]
    R=C*(1-al[...,None])+np.array(o['col'])*al[...,None]
    if 'keep' in o: k=cv2.dilate((o['keep'](O)&(reg>0)).astype('u1'),np.ones((3,3),'u1'))>0; R[k]=O[k]
    return R
class Page:
    def __init__(s,m,b,o):
        t=tim.parse(b,o); s.m,s.o=m,o; s.t=t; s.pal=tim.rgb(t['clut'].reshape(-1)[:256]).astype(float); s.raw=t['clut'].reshape(-1)[:256]; s.idx=t['img'].copy(); s.org=s.pal[s.idx]; s.new=s.org.copy(); s.ch=np.zeros(s.idx.shape,bool)
    def commit(s):
        ys,xs=np.nonzero(s.ch)
        if not len(ys): return
        ok=np.nonzero(s.raw)[0]; ok=ok[(s.raw[ok]&0x8000)==0] if (s.raw[s.idx[s.ch]]&0x8000).mean()<.5 else ok
        c=s.new[ys,xs]; z=c.max(1)==0; d=((c[:,None]-s.pal[ok][None])**2*np.array([.3,.59,.11])).sum(2); s.idx[ys,xs]=np.where(z,np.nonzero(s.raw==0)[0][0] if (s.raw==0).any() else 0,ok[d.argmin(1)])
CAVE=((149,3),(164,3))
CURT=[(105,[0x5a804,0x6c804,0x7e804,0x90804,0xa2804,0xb4804],*CAVE),(139,[0x4e804,0x60804],*CAVE),(173,[0x8a804,0x9c804,0x222804,0x234804,0x246804,0x258804,0x26a804,0x27c804,0x28e804,0x2a0804],*CAVE),(115,[0x7d004],(236,35),(12,51))]
def run(out='dec_en'):
    from collections import defaultdict
    os.makedirs(out,exist_ok=True); [os.remove(f) for f in glob.glob(out+'/???.bin')]
    B={}; PG={}
    for i in range(96,189): b=open(f'dec/{i}.bin','rb').read(); B[i]=b; PG[i]=None
    def pages(i):
        if PG[i] is None: PG[i]={o:Page(i,B[i],o) for o,x in tim.scan(B[i]) if x['bpp']==8 and x['img'].shape[0]>=32 and x['clut'] is not None}
        return PG[i]
    changed=[]
    for m,offs,text,quad,o in S:
        P=pages(m); L=[P[x] for x in offs]; W=512 if len(L)>1 else 256; H=512 if len(L)>2 else 256; C=np.zeros((H,W,3))
        for k,p in enumerate(L): C[k//2*256:k//2*256+256,k%2*256:k%2*256+256]=p.new
        N=paint(C,text,quad,o); D=np.abs(N-C).max(2)>3
        for k,p in enumerate(L):
            y,x=k//2*256,k%2*256; d=D[y:y+256,x:x+256]; p.new[d]=N[y:y+256,x:x+256][d]; p.ch|=d
    base=[p for i in PG if PG[i] for p in PG[i].values() if p.ch.any()]
    blocks=[(p,y,x) for p in base for y in range(0,256,16) for x in range(0,256,16) if p.ch[y:y+16,x:x+16].any()]
    # identical full pages in other maps, and cut-out pieces in the same map
    keys={p.org.tobytes():p for p in base}; hits=set(p.m for p in base)
    sig={}
    for p,y,x in blocks:
        b=p.org[y:y+16,x:x+16]
        if b.std()>12: sig[b.tobytes()]=1
    for i in B:
        if i in hits: continue
        for q in pages(i).values():
            H,W=q.org.shape[:2]
            if any(q.org[y:y+16,x:x+16].tobytes() in sig for y in range(0,H-15,16) for x in range(0,W-15,16)): hits.add(i); break
    n=0; LOG=[]; SN=[]; own=set(p.m for p in base); BK=np.stack([p.org[y:y+16,x:x+16] for p,y,x in blocks]).astype('f4').reshape(len(blocks),-1)
    for i in sorted(hits):
        for q in pages(i).values():
            H,W=q.org.shape[:2]; T=[(y,x) for y in range(0,H-15,16) for x in range(0,W-15,16) if q.org[y:y+16,x:x+16].max()>0]
            if not T: continue
            A=np.stack([q.org[y:y+16,x:x+16] for y,x in T]).astype('f4').reshape(len(T),-1); mk=np.repeat(A.reshape(len(T),256,3).max(2)>0,3,1).astype('f4'); cnt=mk.sum(1)
            E=(A*A).sum(1)[:,None]-2*A@BK.T+mk@(BK*BK).T
            mean=mk@BK.T/cnt[:,None]; var=mk@(BK*BK).T/cnt[:,None]-mean**2; e=np.sqrt(np.maximum(E,0)/cnt[:,None]); sd=np.sqrt(np.maximum(var,0))
            ok=(cnt[:,None]>=72)&(sd>12)&((e<4)|((np.array([p.m==i for p,_,_ in blocks]))[None]&(e<22)&(e<sd*.55)))
            e2=np.where(ok,e,1e9)
            for j in np.nonzero(ok.any(1))[0]:
                k=e2[j].argmin(); p,y,x=blocks[k]; ty,tx=T[j]
                if q is p and (ty,tx)==(y,x): continue
                m=mk[j].reshape(16,16,3)[...,0]>0; c=p.ch[y:y+16,x:x+16]&m&~q.ch[ty:ty+16,tx:tx+16]
                if c.any(): q.new[ty:ty+16,tx:tx+16][c]=p.new[y:y+16,x:x+16][c]; q.ch[ty:ty+16,tx:tx+16]|=c; n+=1; LOG.append((p.m,hex(p.o),x,y,i,hex(q.o),tx,ty,round(float(e2[j,k]),1)))
    # Snow Hotel: the cut-out copy follows the shape of the old letters
    q=PG[119][0x84e70]; p=PG[119][0x64a28]; y0,x0=224,48
    old=q.org[y0:256,x0:96]; new=p.new[y0-80:176,x0:96]; po=p.org[y0-80:176,x0:96]; mg=mag(new)&(np.abs(new-po).max(2)>0)|mag(new); w=q.new[y0:256,x0:96]; c=q.ch[y0:256,x0:96]
    er=mag(old); w[er]=0; c|=er; g=mag(new); w[g]=new[g]; c|=g; SN.append((q,y0,x0))
    G=dict(m='#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#',w='#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#')
    for m,offs,men,wom in CURT:
        for o in offs:
            q=pages(m)[o]; hits.add(m)
            for g,c in(('m',men),('w',wom)):
                if not c: continue
                x,y=c; b=q.new[y:y+11,x:x+11]; k=q.ch[y:y+11,x:x+11]; l=b.min(2)>=78; assert 12<l.sum()<70,(m,hex(o),g,l.sum()); b[l]=(58,58,49); k|=l
                for j,r in enumerate(G[g].split('/')):
                    for i2,ch in enumerate(r):
                        if ch=='#': b[2+j,3+i2]=(150,150,150); k[2+j,3+i2]=True
    done=[]
    for i in sorted(hits):
        b=bytearray(B[i])
        for q in pages(i).values():
            if q.ch.any(): q.commit(); h,w=q.idx.shape; b[q.t['ofs']:q.t['ofs']+h*w]=q.idx.tobytes(); done.append((i,q.o))
        if bytes(b)!=B[i]: open(f'{out}/{i:03d}.bin','wb').write(b)
    return n,done,LOG
if __name__=='__main__':
    import time; t=time.time(); n,d,L=run(); [print(*l) for l in L if l[0]!=l[4] and l[-1]>0]; print('copied pieces',n,'time %.0f'%(time.time()-t)); from collections import Counter; print(Counter(i for i,_ in d))
