from god import *; import tim
from concurrent.futures import ProcessPoolExecutor as P
os.makedirs(R+'/dec',exist_ok=True); os.makedirs(R+'/img',exist_ok=True)
SK={0,1,2}
def job(i):
    b=raw(i)
    how='raw'
    if b[:4]==b'UWLZ' : o=unpack(b)[0]; how='uwlz'
    else:
        o=b; u=struct.unpack_from('<III',b)
        for p,n in((8,u[1]),(4,u[0])):
            if len(b)//2<n<len(b)*40 and n<1<<21 and n!=0x10 and i not in(20,21,22,24,15) and i<96:
                try: 
                    x,e=decode(b,n,p)
                    if e>len(b)*0.4 and e<=len(b): o=x; how='lh5@%d end%d'%(p,e); break
                except Exception: pass
    open(f'{R}/dec/{i}.bin','wb').write(o)
    ts=tim.scan(o) if i<96 else []
    for k,(of,t) in enumerate(ts): tim.render(t).save(f'{R}/img/{i:03d}_{k:03d}.png')
    return i,how,len(b),len(o),[(hex(of),t['bpp'],t['img'].shape[::-1],t['v'],None if t['clut'] is None else t['clut'].shape) for of,t in ts]
if __name__=='__main__':
    seen=set(); L=[]
    for i,(o,s,z) in enumerate(IX):
        if s in seen or z==0: continue
        seen.add(s); L.append(i)
    with P(16) as ex:
        for r in ex.map(job,L): 
            if r[0]<96 or r[0]>173: print(*r[:4],len(r[4]),r[4][:6])
