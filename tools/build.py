import sys,os,struct,shutil,json,numpy as np
sys.path.insert(0,'tools')
import god,fonts,engine,disc
EXT=0x8011d9c0; BSS=0x8011d9b8; O=lambda a:a-0x80010000+0x800
GLBA=447; EXELBA=191765; DUMMYEND=191765+16384
def exe_build(w16,w12,w8,patches=None,ext_extra=b''):
    e=bytearray(open('files/SLPS_009.44','rb').read())
    code,P,lab=engine.make(EXT,w16,w12,w8)
    ext=bytearray(code); ext+=bytes(-len(ext)%16); base=EXT+len(ext); 
    if callable(patches): ext+=patches(e,base,P)
    # byte->glyph: ASCII straight to 0x100+c
    for c in range(0x20,0x7f): struct.pack_into('<H',e,O(0x80091328+2*c),0x100+c)
    for a,b in P.items(): e[O(a):O(a)+len(b)]=b
    heap=(EXT+len(ext)+63)&~63
    hi,lo=((heap+0x8000)>>16)&0xffff,heap&0xffff
    for a in(0x8002b038,0x800832d8):
        w,=struct.unpack_from('<I',e,O(a)); w2,=struct.unpack_from('<I',e,O(a+4)); assert w>>26==15 and w2>>26==9 and w2&0xffff==0xd9b8,hex(a)
        struct.pack_into('<II',e,O(a),w&0xffff0000|hi,w2&0xffff0000|lo)
    end=(heap+2047)//2048*2048
    e+=bytes(O(end)-len(e)); e[O(EXT):O(EXT)+len(ext)]=ext
    e+=bytes(-len(e)%2048); struct.pack_into('<I',e,0x1c,len(e)-0x800)
    print('exe',len(e),'heap at',hex(heap),'ext',len(ext)); return e,lab
def make(out,entries,exe):
    """entries: {index: raw bytes}; writes out .bin/.cue"""
    if not os.path.exists(out): shutil.copyfile('orig/god.bin',out)
    img=np.memmap(out,'u1','r+').reshape(-1,2352); src=np.memmap('orig/god.bin','u1','r').reshape(-1,2352)
    IX=god.IX; nxt=EXELBA+(len(exe)+2047)//2048+8
    st=out+'.state'; old=set(json.load(open(st))) if os.path.exists(st) else set(range(len(IX)))
    if not os.path.exists(st): old=set()
    ns=lambda z:(z+2047)//2048
    grown=[i for i in sorted(entries) if ns(len(entries[i]))>ns(IX[i][2])]
    for i in old-set(entries):
        s,z=IX[i][1:]; n=ns(z); img[GLBA+s:GLBA+s+n]=src[GLBA+s:GLBA+s+n]
    free=[[GLBA+IX[i][1],GLBA+IX[i][1]+ns(IX[i][2])] for i in grown]+[[nxt,DUMMYEND]]; free.sort(); m=[]
    for a,b in free:
        if m and m[-1][1]==a: m[-1][1]=b
        else: m.append([a,b])
    free=m; hs=st+'.h'; H=json.load(open(hs)) if os.path.exists(hs) else {}; NH={}
    import zlib
    for i in sorted(entries,key=lambda i:-len(entries[i]) if i in grown else 0):
        b=entries[i]; n=ns(len(b))
        if i not in grown: l=GLBA+IX[i][1]
        else:
            f=next((f for f in free if f[1]-f[0]>=n),None)
            if f is None: raise SystemExit('disc full')
            l=f[0]; f[0]+=n
        k=[l,len(b),zlib.crc32(b)]; NH[str(i)]=k
        if H.get(str(i))!=k: disc.write1(img,l,b,False)
        struct.pack_into('<II',exe,0x86f64+8*i,l-GLBA,len(b))
    json.dump(NH,open(hs,'w')); print('free sectors left',sum(b-a for a,b in free))
    disc.write1(img,EXELBA,bytes(exe))
    # directory records
    d=bytearray(img[22,24:2072].tobytes()); root=struct.unpack_from('<I',img[16,24:2072].tobytes(),158)[0]
    d=bytearray(img[root,24:2072].tobytes()); o=d.find(b'SLPS_009.44')-33
    struct.pack_into('<I',d,o+2,EXELBA); struct.pack_into('>I',d,o+6,EXELBA); struct.pack_into('<I',d,o+10,len(exe)); struct.pack_into('>I',d,o+14,len(exe))
    disc.write1(img,root,bytes(d)); img.flush(); json.dump(sorted(entries),open(st,'w'))
    open(out[:-4]+'.cue','w').write(f'FILE "{os.path.basename(out)}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')
def font_entries():
    a,w16=fonts.put16(god.raw(0)); b,w12=fonts.put12(god.raw(2)); c,w8=fonts.put8(god.raw(3)); return {0:a,2:b,3:c},w16,w12,w8
if __name__=='__main__':
    E,w16,w12,w8=font_entries()
    def pat(e,base,P):
        import re
        # quick test strings in place
        def z(a,t): n=e.index(0,O(a))-O(a); b=t.encode(); print(n,len(b)); e[O(a):O(a)+len(b)+1]=b+b'\0'
        z(0x800bab80,'New Game\rContinue'); return b''
    e,l=exe_build(w16,w12,w8,pat); make('out/test.bin',E,e)
