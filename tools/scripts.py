"""PS1 map script + SNES EN event-block parsers"""
import struct,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from table import dec
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPS=range(96,189)
def load(i): return open(f'{R}/dec/{i}.bin','rb').read()
def ps(i,d=None):
    d=d or load(i); D=struct.unpack_from('<I',d,4)[0]; s=d[0x800:0x800+D]
    n=struct.unpack_from('<I',s)[0]
    off=struct.unpack_from('<%dH'%n,s,4); e=(4+n*2+3)&~3; end=struct.unpack_from('<I',s,e)[0]; base=e+4
    if end==0 or end*2>len(s): return None
    ops=struct.unpack_from('<%dH'%end,s,base); off=off+(end,)
    t=(base+off[-1]*2+3)&~3
    if t+8>len(s): return None
    size=struct.unpack_from('<I',s,t)[0]; T=t+4
    o0=struct.unpack_from('<I',s,T)[0]; m=o0//4
    offs=struct.unpack_from('<%dI'%m,s,T)
    msgs=[]
    for k,a in enumerate(offs):
        e=offs[k+1] if k+1<m else size
        b=s[T+a:T+e]
        # cut at terminator honoring args
        j=0
        while j<len(b) and b[j]!=0:
            c=b[j]; j+=(3 if j+1<len(b) and b[j+1]==0 else 2) if c==0x0f else 2 if (1<=c<=8 or c==0x0c) else 1
        msgs.append((b[:j],b[j:]))
    return dict(n=n,off=off,base=base,ops=ops,t=t,size=size,T=T,msgs=msgs,D=D,s=s)
