from extract import *
import re
from concurrent.futures import ProcessPoolExecutor as P
def scan(a):
    which,s,e=a; d=EN if which=='EN' else JP; r=[]
    p=s
    while p<e:
        # raw LZ stream? header variants: try decode at p, demand clean 'bad0' or size prefix; validate as event block
        for hd in(0,2,4):
            q=p+hd
            if q>=len(d)-64: continue
            f=d[q]
            if f<0xc0: continue
            try: o,en_,st=lz(d,q,64)
            except IndexError: continue
            if len(o)<64: continue
            n=struct.unpack_from('<H',o)[0]
            if 1<=n<=200 and struct.unpack_from('<I',o,2)[0]==2+4*(n+1): r.append((q,hd,n)); break
            if b'\x22\x1a\x1c\x16' in o[2:7]: r.append((q,hd,-1)); break
        p+=1
    return which,r
if __name__=='__main__':
    J=[]
    for w,d in(('JP',JP),('EN',EN)):
        for s in range(0x100000,min(len(d),0x350000),0x8000): J.append((w,s,s+0x8000))
    out={'JP':[],'EN':[]}
    with P(20) as ex:
        for w,r in ex.map(scan,J): out[w]+=r
    for w in out:
        print(w,len(out[w]),[(hex(a),b,c) for a,b,c in out[w][:12]],hex(out[w][-1][0]) if out[w] else '')
    for w,d in(('JP',JP),('EN',EN)):
        h=[m.start() for m in re.finditer(rb'\x22\x1a\x1c\x16|\x22\x22\x1a\x05',d)]; print(w,'raw events',len(h),[hex(x) for x in h[:5]],hex(h[-1]) if h else '')
        import collections; print(sorted(collections.Counter(hex(x>>15<<15) for x in h).items()))
