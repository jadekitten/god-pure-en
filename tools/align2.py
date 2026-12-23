from align import *
from sklearn.feature_extraction.text import TfidfVectorizer
import scipy.sparse as sp
from numba import njit
def norm(t):
    t=re.sub(r'\{n(..)\}',r' zz\1 ',t); t=re.sub(r'\{[^}]*\}|<..>',' ',t); return t.replace('\n',' ').lower()
@njit
def swn(M,GA):
    n,m=M.shape; H=np.zeros((n+1,m+1)); T=np.zeros((n+1,m+1),np.int8); bi=bj=0; bs=0.
    for i in range(1,n+1):
        for j in range(1,m+1):
            d=H[i-1,j-1]+M[i-1,j-1]; u=H[i-1,j]+GA; l=H[i,j-1]+GA; v=0.;t=0
            if d>v: v=d;t=1
            if u>v: v=u;t=2
            if l>v: v=l;t=3
            H[i,j]=v;T[i,j]=t
            if v>bs: bs=v;bi=i;bj=j
    P=[]
    i,j=bi,bj
    while T[i,j]:
        if T[i,j]==1: P.append((i-1,j-1)); i-=1;j-=1
        elif T[i,j]==2: i-=1
        else: j-=1
    return bs,P
def corpus():
    EL=en_list(); mt=json.load(open('mtkey.json',encoding='utf8')); J={i:ps_msgs(i) for i in MAPS}
    return EL,mt,J
def run():
    EL,mt,J=corpus(); jl=[(i,k) for i in J for k in range(len(J[i]))]
    en_t=[norm(t) for *_,t in EL]
    jp_t=[' '.join(' zz%s '%x for x in re.findall(r'\{n(..)\}',J[i][k]))+' '+mt[J[i][k]].lower() for i,k in jl]
    X=[]
    for kw in(dict(analyzer='word',ngram_range=(1,2),token_pattern=r"[a-z0-9']+"),dict(analyzer='char_wb',ngram_range=(3,5))):
        v=TfidfVectorizer(sublinear_tf=True,min_df=1,**kw); v.fit(en_t+jp_t); X.append((v.transform(jp_t),v.transform(en_t)))
    S=(0.5*(X[0][0]@X[0][1].T)+0.5*(X[1][0]@X[1][1].T)).toarray().astype(np.float32)
    return EL,mt,J,jl,S
G={}
def init():
    EL,mt,J=corpus(); by=collections.defaultdict(list)
    for k,e in enumerate(EL): by[e[0]].append(k)
    jl=[(i,k) for i in J for k in range(len(J[i]))]
    G.update(S=np.load('S.npy',mmap_mode='r'),FE=[F(t) for *_,t in EL],by=by,J=J,pos={x:n for n,x in enumerate(jl)})
def one(i):
    J=G['J']; n=len(J[i]); cand=[]
    if not n: return cand
    a=G['pos'][(i,0)]; Si=np.array(G['S'][a:a+n]); FJ=[F(t) for t in J[i]]
    for b,ks in G['by'].items():
        s=Si[:,ks]; mx=s.max(1)
        if (mx>0.25).sum()<max(1,0): continue
        need=(s>0.05)
        C=np.full(s.shape,-1.0)
        for x,y in zip(*np.nonzero(need)): C[x,y]=sim(FJ[x],G['FE'][ks[y]])
        M=np.clip(C,-4,6)*0.35+(s-0.10)*14
        for _ in range(15):
            sc,P_=swn(M,-0.7)
            if sc<3 or not P_: break
            P_=P_[::-1]; cand.append((float(sc),i,[(int(x),int(ks[y]),float(M[x,y]),float(s[x,y])) for x,y in P_]))
            for x,y in P_: M[x,:]=-9; M[:,y]=-9
    return cand
if __name__=='__main__':
    if not os.path.exists('S.npy'): np.save('S.npy',run()[4])
    ms=sorted(MAPS,key=lambda i:-len(ps_msgs(i)))
    with P(20,initializer=init) as ex: cand=[c for r in ex.map(one,ms) for c in r]
    cand.sort(key=lambda t:-t[0]); json.dump(cand,open('align2.json','w')); m={}
    for sc,i,p in cand:
        for x,k,c,s in p:
            if (i,x) not in m and c>0: m[(i,x)]=(k,c,s,sc)
    print('matched',len(m),'EN used',len({v[0] for v in m.values()}))
    print(np.histogram([v[1] for v in m.values()],[0,1,2,3,4,6,20]))
    import random; random.seed(5); EL,mt,J=corpus()
    for lo,hi in((0,1),(1,2),(2,3),(3,4),(4,20)):
        q=[k for k,v in m.items() if lo<=v[1]<hi]; print('---',lo,hi,len(q))
        for k in random.sample(q,min(7,len(q))): print(k,round(m[k][3]),'|',mt[J[k[0]][k[1]]][:95],'|',EL[m[k][0]][3][:95].replace('\n','/'))
