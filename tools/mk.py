"""mk.py [out.bin] [--ph]  : full build. --ph = use SNES candidates as placeholders for untranslated lines"""
import sys,os,json,glob,re
sys.path.insert(0,'tools')
import god,text,ins,build,fonts
W=json.load(open('work.json',encoding='utf8'))
def load_tr():
    T={}
    for f in sorted(glob.glob('tr/m*.txt')):
        for ln,l in enumerate(open(f,encoding='utf8')):
            l=l.rstrip('\n')
            if not l.strip() or l[0]=='#': continue
            k,_,t=l.partition('|')
            if not k.isdigit(): raise SystemExit(f'{f}:{ln+1}: {l[:60]}')
            k=int(k); t=t.strip()
            if t=='=': t=re.sub(r'\s*\n\s*',' ',W[k]['en'].strip())
            elif t=='=/': t=W[k]['en']
            if t=='-': continue
            T[k]=t.replace('\n','/').strip('/').strip() if t!='=/' else t
    return T
OVR={356:dict(px=192,rows=9)}   # messages shown in odd-sized windows
def maps(T,ph=False,rep=None):
    from evdis import menus
    M=menus(); MENU={u['id'] for u in W if any(tuple(a) in M for a in u['at']) and '/' in T.get(u['id'],'')}
    E={}; new={}
    for u in W:
        t=T.get(u['id'])
        if t is None and ph and u['en'] and (u['c'][1]>2 or u['c'][3]>20): t=re.sub(r'\s*\n\s*',' ',u['en'])
        if t is None: continue
        try: b=text.encode(text.fin(u['jp'],t),**(dict(px=999,page=False) if u['id'] in MENU else OVR.get(u['id'],{})))
        except Exception as e: print('ERR',u['id'],e); continue
        if u['id'] not in MENU and u['jp'][:1]=='\n' and u['jp'].strip('\n') and not re.match(r'\{f',t): b=b'\r'+b   # LEAD: message appended to the previous one
        for i,k in u['at']: new.setdefault(i,{})[k]=b
    for i in new:
        f=f'dec_en/{i:03d}.bin'; r,g=ins.rebuild(i,new[i],open(f,'rb').read() if os.path.exists(f) else None); E[i]=r
        if rep is not None: rep[i]=g
    return E
def picks():
    import pickle,zlib
    k=zlib.crc32(open('tools/pics.py','rb').read()+open('tools/signs.py','rb').read()+open('tools/lh5enc.py','rb').read()); f='dec_en/pics.pkl'
    if os.path.exists(f):
        o,R=pickle.load(open(f,'rb'))
        if o==k: return {e:b for e,b in R.items() if not os.environ.get('ONLY') or str(e) in os.environ['ONLY'].split(',')}
    import signs,pics; signs.run(); R=pics.build(); pickle.dump((k,R),open(f,'wb')); return R
if __name__=='__main__':
    ph='--ph' in sys.argv; out=next((a for a in sys.argv[1:] if a.endswith('.bin')),'out/test.bin')
    for i in range(96,189): assert god.raw(i)==open(f'dec/{i}.bin','rb').read()
    T=load_tr(); rep={}; E,w16,w12,w8=build.font_entries(); picks(); E.update(maps(T,ph,rep)); E.update(picks()); print('translated',len(T),'/',len(W),'max script growth',sorted(rep.items(),key=lambda x:-x[1])[:4])
    try: import exetext; pat=exetext.patch
    except ImportError: pat=None
    e,l=build.exe_build(w16,w12,w8,pat); build.make(out,E,e)
    # opening movie with English lettering (tools/opening.py + jPSXdec), same sectors
    import numpy as np
    img=np.memmap(out,'u1','r+').reshape(-1,2352); org=np.memmap('orig/god.bin','u1','r').reshape(-1,2352); m=np.fromfile('mov/en.str','u1').reshape(-1,2352); L0=142171
    assert (img[L0,24:56]==org[L0,24:56]).all() and (m[:,:24]==org[L0:L0+len(m),:24]).all()
    ch=np.nonzero((m!=org[L0:L0+len(m)]).any(1))[0]; img[L0+ch]=m[ch]; img.flush(); print('movie sectors',len(ch))
