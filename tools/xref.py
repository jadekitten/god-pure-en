import sys,struct,numpy as np
from mdis import exe,B
"""xref.py addr.. : lui/addiu|lw.. pairs & jal & gp refs & data ptrs"""
W=np.frombuffer(exe[0x800:len(exe)//4*4],'<u4'); 
def xref(t,win=12):
    r=[]
    j=(0x0c000000|(t>>2&0x3ffffff)); r+= [('jal',0x80010000+4*int(i)) for i in np.flatnonzero(W==j)]
    r+=[('ptr',0x80010000+4*int(i)) for i in np.flatnonzero(W==t)]
    lo=t&0xffff; hi=((t+0x8000)>>16)&0xffff
    for i in np.flatnonzero((W>>26==0xf)&(W&0xffff==hi)):
        rt=int(W[i])>>16&31
        for k in range(1,win):
            w=int(W[i+k]) if i+k<len(W) else 0
            if (w>>26) in(9,8,0xd,0x23,0x21,0x25,0x20,0x24,0x2b,0x29,0x28) and (w>>21&31)==rt and w&0xffff==lo: r.append(('lo%x'%(w>>26),0x80010000+4*int(i+k)))
    return r
if __name__=='__main__':
    for a in sys.argv[1:]: print(a,[(k,hex(x)) for k,x in xref(int(a,16))])
