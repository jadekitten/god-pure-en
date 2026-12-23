from scripts import *; from snes import *
import json
def snes_block(o):
    """EN event block: u16 n; u32 ptr[n]; events. returns list of event bytes"""
    n=struct.unpack_from('<H',o)[0]; p=struct.unpack_from('<%dI'%(n+1),o,2)
    if p[0]!=2+4*(n+1): return None
    p=[x for x in p]; return [o[a:b] for a,b in zip(p,p[1:])]
if __name__=='__main__':
    tot=0;bad=[]
    for i in MAPS:
        p=ps(i)
        if p is None: bad.append(i); continue
        if abs(p['T']+p['size']-p['D'])>3: bad.append((i,p['T']+p['size'],p['D']))
        tot+=sum(len(m[0]) for m in p['msgs'])
    print('PS1 bad',bad,'JP bytes',tot,'msgs',sum(len(ps(i)['msgs']) for i in MAPS if ps(i)))
    B=[(p,snes_block(o)) for p,n,e,o in blocks() if p>=0x300000]
    print(len(B),[hex(p) for p,b in B if b is None])
    for p,b in B[:3]: print(hex(p),len(b),[len(x) for x in b][:20])
    e=B[0][1][3]; print(e.hex(' ')[:900]); e=B[0][1][0]; print(e.hex(' '))
