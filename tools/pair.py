from extract import *
import re,collections
def ev_msgs(e):
    if len(e)<4: return []
    t=struct.unpack_from('<H',e)[0]+2
    if t+4>len(e): return []
    n=struct.unpack_from('<H',e,t)[0]
    if n==0 or n>400 or t+2+2*n+2>len(e): return []
    o=struct.unpack_from('<%dH'%(n+1),e,t+2)
    if o[0]!=2+2*(n+1): return None
    return [e[t+a:t+b] for a,b in zip(o,o[1:])]
def feats(b):
    """control-code signature + punctuation"""
    r=[];i=0
    while i<len(b):
        c=b[i]
        if c==0x0c and i+1<len(b): r.append(('n',b[i+1])); i+=2
        elif c==0x0f: z=i+1<len(b) and b[i+1]==0; r.append(('w',b[i+2] if z and i+2<len(b) else 0)); i+=3 if z else 2
        elif 1<=c<=8: i+=2
        else:
            if c in(0x0b,): r.append('p')
            if c==0x21: r.append('!')
            if c==0x3f: r.append('?')
            i+=1
    return r
def en_all():
    out=[]
    for p,n,e,o in blocks():
        if p<0x300000: continue
        ev=[ev_msgs(x) for x in snes_block(o)]
        out.append((p,ev))
    return out
if __name__=='__main__':
    E=en_all()
    print('unparsed events',sum(x is None for p,ev in E for x in ev))
    tot=sum(len(x or []) for p,ev in E for x in ev); print('EN msgs',tot)
    # signature: names used
    def nm(ms): return collections.Counter(f[1] if f[0]=='n' else f if isinstance(f,str) else ('w',f[1]) for m in ms for f in feats(m))
    ES=[nm([m for x in ev if x for m in x]) for p,ev in E]
    def cos(a,b):
        k=set(a)|set(b); s=sum(min(a[x],b[x]) for x in k); return s/max(1,sum(a.values()),sum(b.values()))
    used=collections.Counter()
    for i in MAPS:
        p=ps(i)
        if not p: continue
        a=nm([m[0] for m in p['msgs']])
        sc=sorted(((cos(a,ES[j]),j) for j in range(len(E))),reverse=True)[:3]
        j=sc[0][1]; used[j]+=1
        print(i,'ev',p['n'],'m',len(p['msgs']),'->',[(j,round(s,2),len(E[j][1]),sum(len(x or []) for x in E[j][1])) for s,j in sc])
    print('unused EN',[ (j,hex(E[j][0]),len(E[j][1]),sum(len(x or []) for x in E[j][1])) for j in range(len(E)) if j not in used])
