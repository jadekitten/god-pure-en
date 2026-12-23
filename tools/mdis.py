import sys,struct
from capstone import *
exe=open(__file__.replace('\\','/').rsplit('/tools',1)[0]+'/files/SLPS_009.44','rb').read(); B=0x80010000-0x800
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32|CS_MODE_LITTLE_ENDIAN)
def dis(a,n):
    for k in range(n):
        o=a+4*k-B; w=exe[o:o+4]; i=next(md.disasm(w,a+4*k),None)
        yield a+4*k,(i.mnemonic+' '+i.op_str) if i else '.word '+w[::-1].hex()
if __name__=='__main__':
    a=int(sys.argv[1],16); n=int(sys.argv[2],0)
    for x,t in dis(a,n): print('%08x %s'%(x,t))
