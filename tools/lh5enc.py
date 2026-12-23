"""LHA -lh5- encoder (limits of the GAME decoder at 0x8002e440: 2 KB window, max match 255, 509 codes, 12 distance codes), output matches tools/lh5.decode"""
import heapq
from collections import Counter
def lens_of(freq,n,maxl=16):
    s=[(f,i) for i,f in freq.items() if f]
    if len(s)==1: return None,s[0][1]
    f=dict((i,f) for f,i in s)
    while 1:
        h=[(v,i,(i,)) for i,v in f.items()]; heapq.heapify(h); L=Counter(); k=n
        while len(h)>1:
            a=heapq.heappop(h); b=heapq.heappop(h); m=a[2]+b[2]
            for x in m: L[x]+=1
            heapq.heappush(h,(a[0]+b[0],k,m)); k+=1
        if max(L.values())<=maxl: break
        f={i:(v+1)//2 for i,v in f.items()}
    return [L.get(i,0) for i in range(n)],None
def codes(ls):
    c=0; r={}
    for L in range(1,17):
        for s,l in enumerate(ls):
            if l==L: r[s]=(c,L); c+=1
        c<<=1
    return r
def lz(b,WIN=2048,chain=400):
    n=len(b); head={}; prev=[-1]*n; i=0; out=[]
    def find(i):
        best=2; bd=0; mx=min(255,n-i)
        if mx<3: return 0,0
        j=head.get(b[i:i+3],-1); c=chain
        while j>=0 and i-j<=WIN-1 and c:
            if best>=mx: break
            if b[j+best]==b[i+best] and b[j:j+best]==b[i:i+best]:
                l=best
                while l<mx and b[j+l]==b[i+l]: l+=1
                if l>best: best=l; bd=i-j
            j=prev[j]; c-=1
        return (best,bd) if bd else (0,0)
    def ins(i):
        if i+3<=n: k=b[i:i+3]; prev[i]=head.get(k,-1); head[k]=i
    m=find(0)
    while i<n:
        l,d=m; ins(i)
        if l and l<64:
            m2=find(i+1) if i+1<n else (0,0)
            if m2[0]>l: out.append((b[i],0)); i+=1; m=m2; continue
        if l:
            out.append((l+253,d-1))
            for k in range(i+1,i+l): ins(k)
            i+=l
        else: out.append((b[i],0)); i+=1
        m=find(i) if i<n else (0,0)
    return out
def encode(b,**k):
    T=lz(bytes(b),**k); acc=0; nb=0; out=bytearray()
    def put(v,n):
        nonlocal acc,nb
        acc=acc<<n|v; nb+=n
        while nb>=8: nb-=8; out.append(acc>>nb&255)
        acc&=(1<<nb)-1
    def dc(d): return d.bit_length()
    def wpt(ls,one,nbit,special):
        if ls is None: put(0,nbit); put(one,nbit); return
        n=len(ls)
        while n and not ls[n-1]: n-=1
        put(n,nbit); i=0
        while i<n:
            c=ls[i]; i+=1
            if c<7: put(c,3)
            else: put(7,3); [put(1,1) for _ in range(c-7)]; put(0,1)
            if i==special:
                z=0
                while z<3 and i<n and ls[i]==0: z+=1; i+=1
                put(z,2)
    for s in range(0,len(T),16000):
        B=T[s:s+16000]; put(len(B),16)
        cl,c1=lens_of(Counter(c for c,_ in B),510); dl,d1=lens_of(Counter(dc(d) for c,d in B if c>255) or Counter({0:1}),14)
        if cl is None: wpt(None,0,5,3); put(0,9); put(c1,9); cc=None
        else:
            n=510
            while not cl[n-1]: n-=1
            seq=[]; i=0
            while i<n:
                if cl[i]: seq.append((cl[i]+2,0,0)); i+=1; continue
                z=0
                while i<n and not cl[i]: z+=1; i+=1
                while z:
                    if z>=20: t=min(z,531); seq.append((2,t-20,9))
                    elif z>=3: t=min(z,18); seq.append((1,t-3,4))
                    else: t=1; seq.append((0,0,0))
                    z-=t
            pl,p1=lens_of(Counter(x[0] for x in seq),19); wpt(pl,p1,5,3); pc=codes(pl) if pl else None; put(n,9)
            for c,e,w in seq:
                if pc: put(*pc[c])
                if w: put(e,w)
            cc=codes(cl)
        wpt(dl,d1,4,-1); dcod=codes(dl) if dl else None
        for c,d in B:
            if cc: put(*cc[c])
            if c>255:
                k=dc(d)
                if dcod: put(*dcod[k])
                if k>1: put(d-(1<<(k-1)),k-1)
    if nb: put(0,8-nb)
    return bytes(out)
if __name__=='__main__':
    import sys,time; from lh5 import decode; import god
    from concurrent.futures import ProcessPoolExecutor
    ids=[5,7,8,12,16,17,34,35,36,37,38,39,40,41,42,43]
    with ProcessPoolExecutor(4) as ex:
        for i,e in zip(ids,ex.map(encode,[open(f'dec/{i}.bin','rb').read() for i in ids])):
            b=open(f'dec/{i}.bin','rb').read(); print(i,len(b),'orig',len(god.raw(i)),'mine',len(e),decode(e,len(b))[0]==b)
