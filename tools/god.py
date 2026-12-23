import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from idx import *; from lh5 import decode
D=open(R+'/files/GOD.DAT','rb'); IX=index()[0]
def raw(i): _,s,z=IX[i]; D.seek(s*2048); return D.read(z)
def unpack(b):
    if b[:4]==b'UWLZ': n=struct.unpack_from('<I',b,4)[0]; return decode(b,n,8)
    c,n=struct.unpack_from('<II',b); return decode(b,n,8)
