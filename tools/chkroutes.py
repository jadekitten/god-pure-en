"""chkroutes.py disc.bin : every text-table entry that is data (used as a route by ops 149/150, or not translated) must be byte-identical to the original"""
import sys,struct,numpy as np
sys.path.insert(0,'tools')
import scripts,god,json,mk
from evdis import items
def slices(p):
    s=p['s'];T=p['T'];n=struct.unpack_from('<I',s,T)[0]//4; of=struct.unpack_from('<%dI'%n,s,T); st=sorted(set(of))+[p['size']]
    nx={a:st[i+1] for i,a in enumerate(st[:-1])}
    return [s[T+a:T+nx[a]] for a in of],of
def disc(path):
    im=np.memmap(path,'u1','r').reshape(-1,2352)
    root=struct.unpack_from('<I',im[16,24:2072].tobytes(),158)[0]; d=im[root,24:2072].tobytes(); o=d.find(b'SLPS_009.44')-33
    l,z=struct.unpack_from('<I',d,o+2)[0],struct.unpack_from('<I',d,o+10)[0]
    rd=lambda l,z:im[l:l+(z+2047)//2048,24:2072].tobytes()[:z]
    return rd,rd(l,z)
def main(path):
    rd,exe=disc(path); T=mk.load_tr(); W=mk.W
    tr={(i,k) for u in W if u['id'] in T for i,k in u['at']}
    nr=br=nd=bd=0; maps=set(); mis=0
    for m in scripts.MAPS:
        a=scripts.ps(m)
        if not a: continue
        s,z=struct.unpack_from('<II',exe,0x86f64+8*m); b=scripts.ps(m,rd(447+s,z)); A,oa=slices(a);B,ob=slices(b)
        assert len(A)==len(B) and a['ops']==b['ops'],m
        used={}
        for e in range(a['n']):
            L=list(items(a['ops'][a['off'][e]:a['off'][e+1]]))
            for i,x in enumerate(L):
                if x[0] in('op149','op150') and i and L[i-1][0]=='arg' and L[i-1][1]<len(A): used.setdefault(L[i-1][1],[]).append(e)
        for k in range(len(A)):
            r=k in used
            if (m,k) in tr:
                if r: print('ROUTE TRANSLATED?!',m,k,A[k][:20].hex(' '))
                j=len(a['msgs'][k][0])
                if len(A[k])-j>2 and A[k][j:].strip(b'\0') and k<len(A)-1: mis+=1; print('data after text',m,k,A[k][:40])
                continue
            ok=B[k][:len(A[k])]==A[k] and ob[k]%2==0
            nd+=1; bd+=not ok
            if r: nr+=1; br+=not ok; 
            if not ok:
                maps.add(m)
                if '-v' in sys.argv: print('BAD',m,k,'route' if r else 'other','ev',used.get(k),A[k][:24].hex(' '),'|',B[k][:24].hex(' '))
    print(path,'routes',nr,'bad',br,'| all untranslated entries',nd,'bad',bd,'in',len(maps),'maps | text entries with extra data',mis)
    return bd
if __name__=='__main__': sys.exit(bool(main(sys.argv[1])))
