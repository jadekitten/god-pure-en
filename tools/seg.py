import sys;sys.path.insert(0,'tools')
from tables import *
def seg(a,b):
    o=a-B; r=[]
    while o<b-B:
        if d[o]==0: o+=1; continue
        s=cstr(o+B); r.append((o+B,dec(s).replace('\n','/'))); o+=len(s)+1
    return r
if __name__=='__main__':
    seen=set(); out=[]
    for a,k in seg(int(sys.argv[1],16),int(sys.argv[2],16)):
        if k in seen: continue
        seen.add(k); out.append(f'{a&0xfffff:x}:{k}')
    print(' ¦ '.join(out))
