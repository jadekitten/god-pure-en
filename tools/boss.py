"""battle event streams (table 0x800a7848 x56): parse to tokens / rebuild"""
import sys,struct
sys.path.insert(0,'tools')
from tables import d,B,cstr,dec
def parse(a):
    o=a-B; r=[]; pro=True
    def text():
        nonlocal o
        s=cstr(o+B); o+=len(s)+1; r.append(('T',s))
    while d[o]:
        c=d[o]
        if c in(1,2,0x14): r.append(('O',bytes([c]))); o+=1; text(); continue
        if c in(4,8,0xd,0x12): r.append(('O',bytes([c]))); o+=1; continue
        if pro and c==5: r.append(('O',d[o:o+2])); o+=2; continue
        pro=False
        if c in(3,0xc): r.append(('O',bytes([c]))); o+=1; text()
        elif c==6: r.append(('O',b'\6')); o+=1; text(); text()
        elif c==7: r.append(('O',d[o:o+2])); o+=2; text()
        elif c in(5,9,0xa,0xb,0x10,0x13): r.append(('O',d[o:o+2])); o+=2
        elif c==0x11: r.append(('O',d[o:o+3])); o+=3
        elif c in(0xe,0xf): r.append(('O',bytes([c]))); o+=1
        else: r.append(('?%x'%c,b'')); break
    return r,o+1+B
if __name__=='__main__':
    P=struct.unpack_from('<56I',d,0x800a7848-B); n=0; seen={}
    for i,p in enumerate(P):
        r,e=parse(p); print(f'## {i} {p:x}-{e:x} '+' '.join(k+x.hex() for k,x in r if k!='T'))
        for k,x in r:
            if k=='T':
                if x in seen: continue
                seen[x]=1; print(f'{i}|'+dec(x).replace('\n','/'))
