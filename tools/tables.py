"""find string-pointer tables in the EXE data"""
import struct,sys
sys.path.insert(0,'tools')
from table import dec
d=open('files/SLPS_009.44','rb').read(); B=0x80010000-0x800
LO,HI=0x8008b000,0x800e2b40
def cstr(a):
    o=a-B; j=o
    while d[j]:
        c=d[j]; j+=(3 if d[j+1]==0 else 2) if c==15 else 2 if (c<=8 or c==12) else 1
    return d[o:j]
W=struct.unpack_from('<%dI'%((HI-LO)//4),d,LO-B)
def tabs():
    r=[];i=0
    while i<len(W):
        j=i
        while j<len(W) and (0x80010000<=W[j]<HI): j+=1
        if j-i>=4: r.append((LO+4*i,W[i:j]))
        i=max(j,i+1)
    return r
if __name__=='__main__':
    for a,p in tabs():
        try: s=[dec(cstr(x)).replace('\n','/') for x in p]
        except Exception: continue
        if sum(any('\u3040'<=c<='\u9fff' for c in t) for t in s)>=len(s)*0.4: print(hex(a),len(p),' | '.join(s[:5])[:150])
