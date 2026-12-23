import struct,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def find_tables(d,lim=None):
    r=[]; lim=lim or min(len(d)-16,0x40000)
    for o in range(0,lim,1):
        n=d[o]|d[o+1]<<8
        if not 2<=n<=200: continue
        for hd in(2,4):
            for ent in(4,2):
                f='<I' if ent==4 else '<H'
                a=struct.unpack_from(f,d,o+hd)[0]
                if a in(hd+ent*n,hd+ent*(n+1)):
                    k=(a-hd)//ent; p=struct.unpack_from('<%d%s'%(k,f[1]),d,o+hd)
                    if all(x<=y for x,y in zip(p,p[1:])) and p[-1]>p[0]: r.append((o,n,hd,ent,p[-1]))
    return r
