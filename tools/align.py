from pair import *
import numpy as np,json
from concurrent.futures import ProcessPoolExecutor as P
def single_events():
    r=[]
    for p,n,e,o in blocks():
        if p<0x300000 and p>=0x2c98d5 and p<0x2ca778:
            m=ev_msgs(o)
            if m: r.append((p,[m]))
    return r
def F(t):
    names=re.findall(r'\{n(..)\}',t); w=re.findall(r'\{w(\d+)\}',t)
    c=re.sub(r'\{[^}]*\}','',t)
    return dict(sp=(re.match(r'\s*\^?\{n(..)\}',t) or [None,None])[1],names=collections.Counter(names),w=w,p=t.count('{p}'),q=c.count('?'),x=c.count('!'),dots=c.count('…')+c.count('...'),num=tuple(re.findall(r'\d+',c)),L=len(re.sub(r'\s','',c)),nl=c.count('\n'),paren='(' in c or '《' in c)
def sim(a,b):
    s=0.
    # a JP, b EN
    if a['sp'] or b['sp']: s+= 2.5 if a['sp']==b['sp'] else -2.5
    n=sum((a['names']&b['names']).values()); u=sum((a['names']|b['names']).values()); s+= n*0.6-(u-n)*0.6
    if a['w'] or b['w']:
        k=sum((collections.Counter(a['w'])&collections.Counter(b['w'])).values()); m=max(len(a['w']),len(b['w'])); s+=3*k/m-1.5*(m-k)/m+min(k,4)*.3
    s+= 0.6*min(a['p'],b['p'])-0.8*abs(a['p']-b['p'])
    s+= 0.5*min(a['q'],b['q'],2)-0.5*min(3,abs(a['q']-b['q']))
    s+= 0.25*min(a['x'],b['x'],3)-0.2*min(4,abs(a['x']-b['x']))
    if a['num']: s+= 1.5 if set(a['num'])&set(b['num']) else -1
    r=np.log((b['L']+4)/(1.75*a['L']+6)); s+= 0.9-2.2*r*r-0.3*abs(r)
    return s
def ps_msgs(i):
    p=ps(i); return [dec(m[0]) for m in p['msgs']] if p else []
def en_list():
    r=[]
    for bi,(p,ev) in enumerate(en_all()+single_events()):
        for ei,e in enumerate(ev):
            for mi,m in enumerate(e or []): r.append((bi,ei,mi,en(m)))
    return r
def sw(args):
    """local alignment of one PS1 map vs one EN block; returns list of hit segments"""
    A,Bk=args; M=np.array([[sim(a,b) for b in Bk] for a in A]); n,m=M.shape; GA=-1.0
    segs=[]; mask=np.zeros((n,m),bool)
    for _ in range(12):
        H=np.zeros((n+1,m+1)); T=np.zeros((n+1,m+1),int)
        for i in range(1,n+1):
            for j in range(1,m+1):
                d=H[i-1,j-1]+(M[i-1,j-1] if not mask[i-1,j-1] else -9); u=H[i-1,j]+GA; l=H[i,j-1]+GA
                v=max(0,d,u,l); H[i,j]=v; T[i,j]=0 if v==0 else 1 if v==d else 2 if v==u else 3
        i,j=np.unravel_index(H.argmax(),H.shape); s=H[i,j]
        if s<6: break
        path=[]
        while T[i,j]:
            if T[i,j]==1: path.append((int(i-1),int(j-1),float(M[i-1,j-1]))); i-=1;j-=1
            elif T[i,j]==2: i-=1
            else: j-=1
        path=path[::-1]
        for a,b,_s in path: mask[a,:]=True; mask[:,b]=True
        segs.append((float(s),path))
    return segs
if __name__=='__main__':
    EL=en_list(); by=collections.defaultdict(list)
    for k,(b,e,m,t) in enumerate(EL): by[b].append(k)
    FE=[F(t) for *_,t in EL]; print('EN',len(EL),'blocks',len(by))
    jobs=[];keys=[]
    J={i:ps_msgs(i) for i in MAPS}; FJ={i:[F(t) for t in J[i]] for i in J}
    for i in MAPS:
        if not J[i]: continue
        for b in by: jobs.append((FJ[i],[FE[k] for k in by[b]])); keys.append((i,b))
    with P(22) as ex: R=list(ex.map(sw,jobs,chunksize=8))
    cand=[]
    for (i,b),segs in zip(keys,R):
        for s,path in segs: cand.append((s,i,b,[(a,by[b][c],x) for a,c,x in path]))
    cand.sort(key=lambda t:-t[0]); json.dump(dict(cand=cand,en=EL,jp={str(i):J[i] for i in J}),open('align_raw.json','w',encoding='utf8'),ensure_ascii=False)
    print(len(cand),[ (round(c[0],1),c[1],c[2],len(c[3])) for c in cand[:25]])
