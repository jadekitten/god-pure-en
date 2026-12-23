import numpy as np,struct
from PIL import Image,ImageDraw,ImageFont
import tim
P='C:/Windows/Fonts/DejaVuSansCondensed.ttf'
def glyphs(size,base,h,cw):
    """-> {code:(h x cw bool)}, widths ; base = baseline row"""
    f=ImageFont.truetype(P,size); G={};W={}
    for c in range(0x21,0x7f):
        im=Image.new('L',(40,40),0); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((10,20),chr(c),fill=255,font=f,anchor='ls')
        a=np.array(im)>0; xs=np.flatnonzero(a.any(0)); x0,x1=xs[0],xs[-1]+1
        g=np.zeros((h,cw),bool); s=a[20-base:20-base+h,x0:x1]; w=min(cw-1,s.shape[1]); g[:,:w]=s[:,:w]; G[c]=g; W[c]=w+1
    # tidy spacing
    if size==11: g=G[ord('f')]; g[0]=False; g[0,1:3]=True; W[ord('f')]=4
    G[0x20]=np.zeros((h,cw),bool); W[0x20]=4 if size>11 else 3
    return G,W
def put16(b):
    t=tim.parse(b); im=t['img'].copy(); G,W=glyphs(12,11,15,16); w=[14]*256; w[0x34]=4
    for c,g in G.items():
        k=c; y,x=(k>>4)*16,(k&15)*16; cell=im[y:y+16,x:x+16]; cell&=0xe; cell[:15]|=g.astype('u1'); w[k]=W[c]
    return pack(b,t,im),w
def put12(b):
    t=tim.parse(b); im=t['img'].copy(); G,W=glyphs(11,9,11,12); w=[12]*256
    for c,g in G.items():
        y,x=(c//21)*11,(c%21)*12; cell=im[y:y+11,x:x+12]; cell&=0xe; cell|=g.astype('u1'); w[c]=W[c]
    return pack(b,t,im),w
def pack(b,t,im):
    d=(im[:,0::2]|im[:,1::2]<<4).astype('u1').tobytes(); return b[:t['ofs']]+d+b[t['ofs']+len(d):]
LOW='''
a:.....|.....|####.|...##|.####|##.##|.####|.....
b:##...|##...|####.|##.##|##.##|##.##|####.|.....
c:....|....|.###|##..|##..|##..|.###|....
d:...##|...##|.####|##.##|##.##|##.##|.####|.....
e:.....|.....|.###.|##.##|#####|##...|.####|.....
f:.###|##..|####|##..|##..|##..|##..|....
g:.....|.....|.####|##.##|##.##|.####|...##|####.
h:##...|##...|####.|##.##|##.##|##.##|##.##|.....
i:##|..|##|##|##|##|##|..
j:.##|...|.##|.##|.##|.##|.##|##.
k:##...|##...|##.##|####.|###..|####.|##.##|.....
l:##|##|##|##|##|##|##|..
m:.......|.......|######.|##.#.##|##.#.##|##.#.##|##.#.##|.......
n:.....|.....|####.|##.##|##.##|##.##|##.##|.....
o:.....|.....|.###.|##.##|##.##|##.##|.###.|.....
p:.....|.....|####.|##.##|##.##|####.|##...|##...
q:.....|.....|.####|##.##|##.##|.####|...##|...##
r:....|....|##.#|####|##..|##..|##..|....
s:....|....|.###|##..|####|..##|###.|....
t:##..|##..|####|##..|##..|##..|.###|....
u:.....|.....|##.##|##.##|##.##|##.##|.####|.....
v:.....|.....|##.##|##.##|##.##|.###.|..#..|.....
w:.......|.......|##.#.##|##.#.##|##.#.##|#######|.##.##.|.......
x:.....|.....|##.##|.###.|..#..|.###.|##.##|.....
y:.....|.....|##.##|##.##|##.##|.####|...##|####.
z:.....|.....|#####|..##.|.##..|##...|#####|.....
'''
def put8(b):
    """palette: 1-5 ink (vertical shade), 6 shadow, 7 transparent"""
    t=tim.parse(b); im=t['img'].copy(); w=[8]*96
    H=im[8:16,8*8:8*9]; rowc=[int(np.bincount(r[r<6]).argmax()) if (r<6).any() else 1 for r in H]
    def sh(ink):
        n=np.full((8,8),7,'u1'); m=ink!=0
        for y,x in zip(*np.nonzero(m)):
            for dy,dx in((0,1),(1,0),(1,1)):
                if y+dy<8 and x+dx<8: n[y+dy,x+dx]=6
        n[m]=ink[m]; return n
    for c in list(range(0x41,0x5b))+[ord(x) for x in "!'\",.()?-:"]:
        k=c-32; y,x=k//32*8,k%32*8; g=im[y:y+8,x:x+8]; g=np.where(g<6,g,0); xs=np.flatnonzero(g.any(0))
        if not len(xs): continue
        n=np.zeros((8,8),'u1'); n[:,:xs[-1]-xs[0]+1]=g[:,xs[0]:xs[-1]+1]; im[y:y+8,x:x+8]=sh(n); w[k]=min(8,xs[-1]-xs[0]+2)
    im[16:24,:]=7
    for l in LOW.strip().split('\n'):
        c=ord(l[0])-32; rs=l[2:].split('|'); y,x=c//32*8,c%32*8; n=np.zeros((8,8),'u1')
        for j,r in enumerate(rs):
            for i,v in enumerate(r):
                if v=='#': n[j,i]=rowc[j]
        im[y:y+8,x:x+8]=sh(n); w[c]=len(rs[0])+1
    w[0x5f-32]=4; w[0]=8
    return pack(b,t,im),w
