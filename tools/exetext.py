"""English for the EXE strings.  patch(e,base,P): edits EXE bytes, adds word patches to P, returns extra bytes placed at base"""
import sys,struct,json,re
sys.path.insert(0,'tools')
import numpy as np
from tables import d,B,cstr,dec
import text,boss
from seg import seg
from text import raw,encode,W12,W8,W16,twidth
LO,HI=0x8008b000,0x800e2b40
def rd(f):
    r=[]
    for l in open('trx/'+f+'.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l and l[0]!='#': r.append(l.split('|',1))
    return r
def words(a,n): return struct.unpack_from('<%dI'%n,d,a-B)
def key(a): return dec(cstr(a)).replace('\n','/')
TAB=dict(items=(0x800bcf8c-4,350),skills=(0x800bfef0,271),enemies=(0x800c1150,256),places=(0x800c2120-4,100),idesc=(0x800bdfb0-4,350))
def P12(s,page=False,px=216): return encode(s,W=W12,cw=12,px=px,rows=4,page=page)
def collect():
    """-> {addr of JP string: english bytes}"""
    out={}; info={}
    def put(a,b,en): out[a]=b; info[a]=en
    jp={}
    for f,(t,n) in TAB.items():
        for k,en in rd(f):
            if k[0]=='=': jp[k[1:]]=raw(en); continue
            a=words(t+4*int(k),1)[0]; b=raw(en); put(a,b,en)
            jp.setdefault(key(a),b)
    for f in('chap1','chap2'):
        for k,en in rd(f):
            i=int(k); a=words(0x800c25a4+4*i,1)[0]
            put(a,DI(en) if i>100 else raw(en),en)
    for k,en in rd('misc'): jp[k]=raw(en)
    for k,en in rd('misc2'): jp[k]=raw(en.replace(' ','_') if re.search('[゛゜]|^@|^(サイコ|チャクラ|ステータス)$',k) else en)
    for i,en in enumerate('Total Attack,Total Defense,Psycho Attack,Psycho Defense,Total Speed'.split(',')): out[[0x800bacc8,0x800bacd3,0x800bacde,0x800baced,0x800bacfc][i]]=raw(en)
    for k,en in rd('shops'): jp[k]=raw(en)
    for k,en in rd('book'):
        i=int(k[1:]); a=words({'E':0x800b86c0,'N':0x800b885c,'C':0x800b86a8}[k[0]]+4*i,1)[0]; put(a,BK(en,188 if k[0]=='N' else BPX),en)
    return out,jp
def DI(s): return b'\r'.join(P12(p,px=DPX) if p else b'' for p in s.split('/')) 
def BK(s,px):
    s=s.replace('\\/','\uE000')
    s=s.replace('<80>','“').replace('<81>','”')
    return b'\r'.join(P12(p.replace('\uE000','\\/'),px=px) if p else b'' for p in s.split('/'))
DPX=190; BPX=204
def scan():
    """all word pointers to plausible strings"""
    r={}
    W=words(LO,(HI-LO)//4)
    for i,w in enumerate(W):
        if LO-0x5000<=w<HI: r.setdefault(w,[]).append(LO+4*i)
    for i,w in enumerate(words(0x80010000,(0x80012990-0x80010000)//4)):   # pointer tables in the block below the code
        if LO<=w<HI: r.setdefault(w,[]).append(0x80010000+4*i)
    return r
def coderefs():
    W=np.frombuffer(d[0x800:len(d)//4*4],'<u4'); r={}
    for i in np.flatnonzero(W>>26==0xf):
        rt=int(W[i])>>16&31; hi=(int(W[i])&0xffff)<<16
        for k in range(1,10):
            if i+k>=len(W): break
            w=int(W[i+k]); op=w>>26
            if op==9 and (w>>21&31)==rt:
                lo=w&0xffff; t=(hi+lo-(0x10000 if lo&0x8000 else 0))&0xffffffff
                if 0x8008b000-0x5000<=t<HI: r.setdefault(t,[]).append((0x80010000+4*int(i),0x80010000+4*int(i+k)))
            if op==0xf and (w>>16&31)==rt: break
    return r
def names(e):
    """name-entry screen: letters instead of kana"""
    G1=["ABCDE","FGHIJ","KLMNO","PQRST","UVWXY","Z"]; G2=[x.lower() for x in G1]; G3=["01234","56789","-.'&!","?+*/ "]
    S=0x800e27f4; T=0x800b7d44; C=0x800b8064
    for i in range(200): struct.pack_into('<I',e,T+4*i-B,0); e[C+i-B]=0
    k=0
    for g,rows in ((0,G1),(1,G2),(2,G3)):
        for r,t in enumerate(rows):
            for c,ch in enumerate(t):
                i=r*20+g*5+c; e[C+i-B]=ord(ch)
                a=S+2*k; k+=1; e[a-B:a-B+2]=ch.encode()+b'\0'; struct.pack_into('<I',e,T+4*i-B,a)
    assert S+2*k<=0x800e2a74
    for c,v in tuple((i,0xff) for i in range(15))+((15,0xfe),(16,0xfe),(17,0xfe),(18,0xff),(19,0xff)): e[C+180+c-B]=v
    for a in (0x80069810,0x800697c0): e[a-B]=0x20    # code of the space character
def low(e):
    """short strings in the data block below the code"""
    for a,n,t in ((0x80010dc8,4,b'Buy'),(0x80010dcc,4,b'Sell'),(0x80010dd0,8,b'Leave'),(0x80010dd8,12,b'You_own'),(0x80010df4,8,b'Yes No'),(0x80010ed0,8,b'Beaten'),(0x80010500,12,b'%d_turns'),(0x800e2688,8,b'%8d'),
        (0x80011a34,24,'GOD SAVE 1'),(0x80011a60,24,'GOD SAVE 2'),(0x80011a8c,24,'GOD SAVE 3')):
        if isinstance(t,str): t=''.join(chr(ord(c)+0xfee0) if c!=' ' else '\u3000' for c in t).encode('cp932')
        assert len(t)<=n; e[a-B:a-B+n]=t.ljust(n,b'\0')
def patch(e,base,PP,report=False):
    P={}
    low(e)
    names(e)
    out,jp=collect(); ptr=scan(); code=coderefs()
    for a in list(ptr)+list(code):
        if a in out or a<0x8008b000: continue
        try: k=key(a)
        except Exception: continue
        if k in jp: out[a]=jp[k]
    # fixed-size arrays: edit in place
    FX=[(0x800b7500,0x800b75ac),(0x800b75c4,0x800b760c),(0x800b776c,0x800b77ac),(0x800b7998,0x800b79bc),(0x800b7a44,0x800b7b8c),(0x800b8830,0x800b8850)]
    for lo,hi in FX:
        for a in range(lo,hi):
            if a in out: del out[a]
        for a,k in seg(lo,hi):
            if k not in jp or len(k)<2: continue
            n=a-B
            while d[n]: n+=1
            while d[n]==0: n+=1
            cap=min(n+B,hi)-a
            if lo==0x800b7998 or a>=0x800b8830: cap=min(cap,8)
            b=jp[k]+b'\0'
            if len(b)>cap: print('TOO LONG',hex(a),k,b,cap); continue
            e[a-B:a-B+cap]=b+bytes(cap-len(b))
    for a in (0x800b799c,0x800b8834): assert e[a-B:a-B+4]==b'@\xc0\xd2\xd9'; e[a-B:a-B+8]=b'Charge\0\0'   # chakra menu (junk before it hid it from seg)
    # chakra lesson: wider menu box, level box moved left
    for a,o,n in ((0x8006d114,0xa8,0x98),(0x8006d11c,7,9),(0x8006d1c8,0xb4,0xa4),(0x8006d1f0,0xa2,0x92),(0x8006d2c8,0x36,0x26),(0x8006d304,0x42,0x32),(0x8006d34c,0x42,0x32)):
        w=struct.unpack_from('<I',e,a-B)[0]; assert w>>26==9 and w&0xffff==o,hex(a); struct.pack_into('<H',e,a-B,n)
    for a in (0x800b77ac,0x800b79f0,0x800e27c0): assert e[a-B]==0x2e; e[a-B]=0   # dot leaders ran into the longer English labels
    # boss streams
    PB=words(0x800a7848,56); en=[l[1] for l in rd('boss')]; order={}; streams=[]
    for p in PB:
        r,x=boss.parse(p); b=b''
        for k,v in r:
            if k=='T':
                if v not in order: order[v]=len(order)
                t=en[order[v]]
                b+=(v if t=='-' else P12(t,page=True))+b'\0'
            elif k=='O': b+=v
        streams.append(b+b'\0')
    assert len(order)==len(en),(len(order),len(en))
    # free space: spans of all replaced strings + boss area
    free=[[a,a+len(cstr(a))+1] for a in out]+[[0x800a7928,0x800aa424]]
    free.sort(); m=[]
    for s,t in free:
        if m and s<=m[-1][1]+3: m[-1][1]=max(m[-1][1],t)   # bridge padding
        else: m.append([s,t])
    free=m; ext=bytearray(); pool={}
    for s,t in free: e[s-B:t-B]=bytes(t-s)
    def alloc(b):
        b=bytes(b)
        if b in pool: return pool[b]
        best=None
        for f in free:
            if f[1]-f[0]>=len(b) and (best is None or f[1]-f[0]<best[1]-best[0]): best=f
        if best: a=best[0]; e[a-B:a-B+len(b)]=b; best[0]+=len(b)
        else: a=base+len(ext); ext.extend(b)
        pool[b]=a; return a
    # code-referenced strings first: keep address if it fits
    miss=[]
    for a in sorted(out):
        b=out[a]+b'\0'
        if a in code:
            f=next((f for f in free if f[0]<=a<f[1]),None); n=len(cstr(a))+1
            if f and a+n<=f[1] and len(b)<=n:
                e[a-B:a-B+len(b)]=b
                free.remove(f)
                if a>f[0]: free.append([f[0],a])
                if a+n<f[1]: free.append([a+n,f[1]])
                continue
            na=alloc(b)
            for h,l in code[a]:
                w=struct.unpack_from('<I',d,h-B)[0]; P[h]=(w&0xffff0000)|((na+0x8000)>>16&0xffff)
                w=struct.unpack_from('<I',d,l-B)[0]; P[l]=(w&0xffff0000)|(na&0xffff)
            miss.append((hex(a),key(a),code[a]))
            for w in ptr.get(a,[]): struct.pack_into('<I',e,w-B,na)
    done={x[0] for x in miss}
    for a in sorted((a for a in out if hex(a) not in done and not(a in code and e[a-B:a-B+len(out[a])]==out[a])),key=lambda a:-len(out[a])):
        na=alloc(out[a]+b'\0')
        for w in ptr.get(a,[]): struct.pack_into('<I',e,w-B,na)
    for i,b in enumerate(streams): struct.pack_into('<I',e,0x800a7848+4*i-B,alloc(b))
    while len(ext)&3: ext.append(0)
    if report:
        print('strings',len(out),'ext',len(ext),'free left',sum(f[1]-f[0] for f in free)); print('moved code refs',miss)
        used=set(out); left=[]
        for a in sorted(set(ptr)|set(code)):
            if a in used or a<0x8008b000 or 0x800a7928<=a<0x800aa424: continue
            try: k=key(a)
            except Exception: continue
            j=sum('\u3040'<=c<='\u30ff' or '\u4e00'<=c<='\u9fff' for c in k)
            if j>=2 and j>len(k)*.5 and '<' not in k and '\n' not in k: left.append((a,k))
        open('exe_left.txt','w',encoding='utf8').write('\n'.join(f'{a:x}|{k}' for a,k in left)); print('left',len(left))
    for a,w in P.items(): PP[a]=struct.pack("<I",w)
    return bytes(ext)
if __name__=='__main__':
    e=bytearray(d); P={}; patch(e,0x8011d9c0,P,True)
