import struct,sys
sys.path.insert(0,'tools')
from scripts import *
def rebuild(i,new,src=None):
    """new: {msgindex: bytes}. -> new map file"""
    d=load(i) if src is None else src; p=ps(i,d); s=p['s']; T=p['T']
    blob=b''; offs=[]; seen={}; m=len(p['msgs']); 
    for k,(b,pad) in enumerate(p['msgs']):
        # untranslated entries are copied whole: many are not text but walking routes (u16 lists full of zero bytes, used by ops 149/150)
        assert k not in new or k==m-1 or len(pad)<=2 or not pad.strip(b'\0'),('data entry, not text',i,k)
        b=new[k]+b'\0' if k in new else b+pad
        b+=bytes(len(b)&1)
        if b in seen: offs.append(seen[b]); continue
        o=m*4+len(blob); seen[b]=o; offs.append(o); blob+=b
    blob+=bytes(-len(blob)%4); size=m*4+len(blob)
    ns=s[:p['t']]+struct.pack('<I',size)+struct.pack('<%dI'%m,*offs)+blob
    tail=s[T+p['size']:]
    if tail.strip(b'\0'): print('map',i,'script tail',len(tail))
    D=p['D']; h=bytearray(d[:0x800]); tot,_=struct.unpack_from('<II',h); gfx=struct.unpack_from('<I',h,0x24)[0]
    body=d[0x800+D:0x800+tot]; nt=len(ns)+len(body); ng=(0x800+nt+0x7ff)&~0x7ff
    assert gfx==(0x800+tot+0x7ff)&~0x7ff,(i,hex(gfx),hex(tot))
    struct.pack_into('<II',h,0,nt,len(ns)); struct.pack_into('<I',h,0x24,ng)
    for o in range(0x2b0,0x800,8):
        v=struct.unpack_from('<I',h,o)[0]
        if v: assert v>=gfx and v<=len(d),(i,hex(o),hex(v)); struct.pack_into('<I',h,o,v+ng-gfx)
    return (bytes(h)+ns+body).ljust(ng,b'\0')+d[gfx:],len(ns)-D
if __name__=='__main__':
    for i in MAPS:
        if ps(i) is None: continue
        r,g=rebuild(i,{}); 
        if g>0 or abs(g)>4000: print(i,'delta',g)
    print('ok')
