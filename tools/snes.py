import os,struct,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN=open(R+'/orig/god_en.sfc','rb').read(); JP=open(glob.glob(R+'/orig/jp/*.sfc')[0],'rb').read()
DTE=[EN[0x17c8d+1+i:0x17c8d+3+i].decode() for i in range(0,176,2)]
def lz(d,p,n=1<<16):
    o=bytearray()
    while len(o)<n:
        f=d[p]; p+=1
        for b in range(8):
            if f&(0x80>>b): o.append(d[p]); p+=1
            else:
                t=d[p]|d[p+1]<<8; p+=2; dist=t>>6; l=(t&63)+3
                if dist==0 or dist>len(o): return bytes(o),p,'bad%d'%dist
                for _ in range(l): o.append(o[-dist])
            if len(o)>=n: break
    return bytes(o[:n]),p,'ok'
_e=EN.find(b'\0\0',0xdec00+0x100)
def _dict():
    i=EN.find(b'\xffancient\xff')
    a=i
    while all(32<=c<127 or c==255 for c in EN[a-1:a]): a-=1
    b=i
    while 32<=EN[b]<127 or EN[b]==255: b+=1
    return a,[w.decode() for w in EN[a:b].split(b'\xff')]
DA,DW=_dict()
BASE=0x400
def en(b,i=0,end=None):
    s='';end=len(b) if end is None else end
    while i<end:
        c=b[i]; i+=1
        if c==0x0c and i<end: s+='{n%02x}'%b[i]; i+=1
        elif c==0x0f and i<end:
            if b[i]==0 and i+1<end: s+='{w%d}'%b[i+1]; i+=2
            else: s+='{f%d}'%b[i]; i+=1
        elif c==0x0d: s+='\n'
        elif c==0x0b: s+='{p}'
        elif c==0x0e: s+='^'
        elif 4<=c<=7 and i<end:
            k=((c<<8)|b[i])-BASE; i+=1; s+=DW[k] if 0<=k<len(DW) else '{w%x}'%k
        elif 32<=c<127: s+=chr(c)
        elif 0x80<=c<0xd0: s+=DTE[c-0x80]
        else: s+='<%02x>'%c
    return s
def blocks():
    p=0x2c1000; r=[]
    while True:
        p=EN.find(b'LZ',p)
        if p<0 or p>0x360000: break
        n=struct.unpack_from('<H',EN,p+2)[0]
        try: o,e,s=lz(EN,p+4,n)
        except IndexError: p+=1; continue
        if len(o)==n and s=='ok' and n>16:
            r.append((p,n,e,o)); p=e
        else: p+=1
    return r
