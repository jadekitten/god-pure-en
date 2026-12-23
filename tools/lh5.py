"""LHA -lh5- decoder (13-bit window)."""
def decode(src,outsize,p=0,DIC=13):
    NC=510;NP=DIC+1;NT=19;TB=5;PB=4;CB=9
    data=int.from_bytes(src[p:],'big'); total=(len(src)-p)*8; pos=0
    # chunked bit reader for speed
    b=src[p:]+b'\0'*16
    def peek(n):
        i=pos>>3; return (int.from_bytes(b[i:i+4],'big')>>(32-(pos&7)-n))&((1<<n)-1)
    def get(n):
        nonlocal pos
        if n==0: return 0
        v=peek(n); pos+=n; return v
    def table(lens):
        code=0; t={}
        for L in range(1,17):
            for s,l in enumerate(lens):
                if l==L: t[(L,code)]=s; code+=1
            code<<=1
        return t
    def sym(t):
        nonlocal pos
        if isinstance(t,int): return t
        v=peek(16)
        for L in range(1,17):
            s=t.get((L,v>>(16-L)))
            if s is not None: pos+=L; return s
        raise ValueError('bad code')
    def readpt(nn,nbit,special):
        n=get(nbit)
        if n==0: return get(nbit)
        ls=[]
        while len(ls)<n:
            c=get(3)
            if c==7:
                while get(1): c+=1
            ls.append(c)
            if len(ls)==special: ls+= [0]*get(2)
        return table(ls)
    out=bytearray()
    while len(out)<outsize:
        bs=get(16)
        pt=readpt(NT,TB,3)
        n=get(CB)
        if n==0: ct=get(CB)
        else:
            ls=[]
            while len(ls)<n:
                c=sym(pt)
                if c==0: ls.append(0)
                elif c==1: ls+=[0]*(get(4)+3)
                elif c==2: ls+=[0]*(get(CB)+20)
                else: ls.append(c-2)
            ct=table(ls)
        dt=readpt(NP,PB,-1)
        for _ in range(bs or 65536):
            c=sym(ct)
            if c<256: out.append(c)
            else:
                l=c-253; j=sym(dt)
                d=(j if j<2 else (1<<(j-1))+get(j-1))+1
                for _ in range(l): out.append(out[-d] if d<=len(out) else 32)
            if len(out)>=outsize: break
    return bytes(out[:outsize]),p+(pos+7)//8
