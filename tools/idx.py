import struct,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exe=open(R+'/files/SLPS_009.44','rb').read()
def index():
    o=0x86f64; out=[]
    while True:
        s,z=struct.unpack_from('<II',exe,o)
        if s>72403 or z>0x4000000 or (s*2048+z>148281344+2048): break
        out.append((o,s,z)); o+=8
    return out,o
