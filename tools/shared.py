import numpy as np,glob,collections
from concurrent.futures import ProcessPoolExecutor as P
N=10
J=open(glob.glob('orig/jp/*.sfc')[0],'rb').read()
def h(a):
    a=a.astype('u8'); r=np.zeros(len(a)-N+1,'u8')
    for i in range(N): r=r*np.uint64(1099511628211)+a[i:len(a)-N+1+i]+np.uint64(7)
    return r
def job(f):
    j=np.frombuffer(J,'u1'); hj=h(j)
    var=np.array([len(set(J[i:i+N]))>6 for i in range(0,len(hj))])
    hj=np.where(var,hj,0); s=np.sort(np.unique(hj))
    d=np.fromfile(f,'u1'); 
    if len(d)<N+1: return f,0,None
    x=h(d); m=np.isin(x,s); p=np.flatnonzero(m)
    if not len(p): return f,0,None
    q=int(p[len(p)//2]); idx=int(np.flatnonzero(hj==x[q])[0])
    # snes regions
    pos=np.flatnonzero(np.isin(hj,x[p])); c=collections.Counter((pos>>15).tolist())
    return f,len(p),(hex(int(p[0])),hex(int(p[-1])),hex(q),hex(idx),bytes(d[q:q+24]).hex(' '),[(hex(a<<15),b) for a,b in c.most_common(6)])
if __name__=='__main__':
    fs=glob.glob('dec/*.bin')+['files/SLPS_009.44']; fs=[f for f in fs if not f.endswith(('22.bin','174.bin','179.bin','187.bin'))]
    with P(12) as e:
        for r in sorted(e.map(job,fs),key=lambda r:-r[1])[:60]: print(*r)
