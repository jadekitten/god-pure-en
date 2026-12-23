import sys,os
import numpy as np
"""usage: iso.py god.bin outdir  -> extract files (form1 2048 data; files w/ form2 sectors -> raw 2336) + filelist.txt"""
def u32(b,o): return int.from_bytes(b[o:o+4],'little')
def main(binp,out):
    img=np.memmap(binp,np.uint8,'r').reshape(-1,2352)
    sec=lambda l:img[l,24:2072].tobytes()
    pvd=sec(16); print(pvd[8:72]); root=pvd[156:190]
    os.makedirs(out,exist_ok=True); lst=[]
    def walk(lba,size,path):
        d=b''.join(sec(lba+i) for i in range((size+2047)//2048)); o=0
        while o<len(d):
            n=d[o]
            if n==0: o=(o//2048+1)*2048; continue
            r=d[o:o+n]; o+=n; nm=r[33:33+r[32]]
            if nm in(b'\0',b'\1'): continue
            l,s=u32(r,2),u32(r,10); nm=nm.decode('ascii','replace').split(';')[0]; p=path+nm
            if r[25]&2: os.makedirs(out+'/'+p,exist_ok=True); walk(l,s,p+'/'); continue
            ns=(s+2047)//2048; blk=img[l:l+ns]
            f2=bool(ns and (blk[:,18]&0x20).any())
            if f2: blk[:,16:].tofile(out+'/'+p)
            else: open(out+'/'+p,'wb').write(blk[:,24:2072].tobytes()[:s])
            lst.append((l,s,int(f2),p))
    walk(u32(root,2),u32(root,10),'')
    lst.sort(); open(out+'/_filelist.txt','w').write(''.join('%d %d %d %s\n'%t for t in lst))
    print(len(lst),'files; image sectors',len(img))
main(*sys.argv[1:])
