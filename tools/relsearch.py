import numpy as np,glob,sys
from concurrent.futures import ProcessPoolExecutor as P
K='ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろわをん'
W=['ありがとう','ください','どうした','なかった','わからない','ちょっと','そうです','ました','でしょう','ところ','このまま','らしい']
def job(f):
    d=np.fromfile(f,'u1'); r=[]
    for w in W:
        rel=[K.index(c)-K.index(w[0]) for c in w]
        for st,dt in((1,'u1'),(2,'<u2'),(2,'>u2')):
            for ph in range(st):
                a=np.frombuffer(d[ph:ph+(len(d)-ph)//st*st].tobytes(),dt).astype(int)
                if len(a)<9: continue
                ok=np.ones(len(a)-len(w),bool)
                for i,x in enumerate(rel): ok&=a[i:i+len(ok)]-a[:len(ok)]==x
                h=np.flatnonzero(ok)
                if len(h):
                    b=a[h]-K.index(w[0]); v,c=np.unique(b,return_counts=True); k=c.argmax()
                    if len(w)>=4 and c[k]>=2 or c[k]>=40: r.append((w,dt,ph,len(h),'base',int(v[k]),int(c[k]),hex(int(h[b==v[k]][0])*st+ph)))
    return f,r
if __name__=='__main__':
    fs=glob.glob('dec/*.bin')+['files/SLPS_009.44']+glob.glob('orig/jp/*.sfc')
    with P(16) as e:
        for f,r in e.map(job,fs):
            if r: print(f); [print('   ',*x) for x in r[:8]]
