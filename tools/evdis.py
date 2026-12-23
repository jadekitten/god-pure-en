import sys; sys.path.insert(0,'tools')
from scripts import ps,MAPS
def items(s):
    i=0
    while i<len(s):
        if s[i]==0x16 and i+6<len(s) and s[i+2]==0x17 and s[i+4]==0x36: yield ('arg',s[i+1]); i+=7
        elif i+1<len(s) and s[i+1]==0x18 and s[i]>=0x40: yield ('op%d'%s[i],1); i+=2
        elif i+2<len(s) and s[i+1]==0x29 and s[i]>=0x2f: yield ('op%d'%s[i],s[i+2]); i+=3
        else: yield ('.%x'%s[i],None); i+=1
if __name__=='__main__':
    import json
    for m in MAPS:
        p=ps(m)
        if not p: continue
        o=p['ops']; off=p['off']
        for e in range(len(off)-1):
            L=list(items(o[off[e]:off[e+1]]))
            for i,x in enumerate(L):
                if x[0]=='op181':
                    a=[v for k,v in L[max(0,i-4):i] if k=='arg']
                    if a==[16,112,16,3]: continue
                    print(m,e,a,' '.join(k+('' if v is None else ':%s'%v) for k,v in L[i+1:i+26]))

def menus():
    """{(map,msg)} shown by op 74 (choice count,default,msg)"""
    r=set()
    for m in MAPS:
        p=ps(m)
        if not p: continue
        for e in range(len(p['off'])-1):
            L=list(items(p['ops'][p['off'][e]:p['off'][e+1]]))
            for i,x in enumerate(L):
                if x[0].startswith('op74') and i and L[i-1][0]=='arg': r.add((m,L[i-1][1]))
    return r
