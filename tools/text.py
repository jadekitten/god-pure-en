"""markup -> bytes, with pixel word-wrap.  markup: / newline, {p} page, {nXX} name, {wN} wait, {fN}"""
import re,sys,struct
sys.path.insert(0,'tools')
from table import G
import fonts,god
_,W16=fonts.put16(god.raw(0)); _,W12=fonts.put12(god.raw(2)); _,W8=fonts.put8(god.raw(3))
NW={0x19:30,0x16:34,0x12:80,0x00:34,0x01:34,0x02:34,0x03:34,0x04:34,0x05:34,0x06:40}
REV={}
_g=G.items() if isinstance(G,dict) else [(i+0x100,ch) for i,ch in enumerate(G)]
for k,v in _g:
    if v and v not in REV: REV[v]=k
FIX={'’':"'",'‘':"'",'“':'"','”':'"','—':'-','–':'-','…':'...','é':'e','É':'E','ñ':'n','ü':'u','ö':'o','ï':'i','â':'a','ä':'a','á':'a','ó':'o','ê':'e','è':'e','à':'a','ç':'c','ō':'o','ū':'u','·':'・','~':'~'}
TOK=re.compile(r'\{n[0-9a-f]{2}\}|\{w\d+\}|\{f\d\}|\{p\}|\\/|/|.',re.S)
def toks(s):
    s=''.join(FIX.get(c,c) for c in s); return TOK.findall(s)
def enc1(t):
    if t=='\\/': return b'/'
    if t=='/' or t=='\n': return b'\r'
    if t[0]=='{' and len(t)>1:
        if t[1]=='n': return bytes([12,int(t[2:4],16)])
        if t[1]=='w': return bytes([15,0,int(t[2:-1])])
        if t[1]=='f': return bytes([15,int(t[2:-1])])
        return b'\x0b'
    if 0x20<=ord(t)<0x7f: return t.encode()
    if t in REV: g=REV[t]; return bytes([g>>8,g&255])
    raise ValueError('no glyph for %r'%t)
def width(t,W=W16,cw=14):
    if t[0]=='{' and len(t)>1: return NW.get(int(t[2:4],16),34) if t[1]=='n' else 0
    if t=='\\/': t='/'
    if ord(t)<0x7f: return W[ord(t)]
    return cw
def twidth(s,W=W16,cw=14): return sum(width(t,W,cw) for t in toks(s) if t!='/')
def wrap(s,px=224,rows=4,W=W16,cw=14,page=True):
    """-> list of tokens incl '\\n','{p}'"""
    out=[]; line=0; x=0; word=[]; ww=0; sp=0; n=0
    def nl(kind):
        nonlocal x,line
        out.append(kind); x=0; line=1 if kind=='{p}' else line+1
    line=1
    def brk():
        if page and line>=rows: nl('{p}')
        else: nl('\n')
    def flush():
        nonlocal word,ww,x,sp
        if not word: return
        if x and x+sp+ww>px: brk(); sp=0
        elif x and sp: out.append(' '*(sp//W[32])); x+=sp
        elif sp and not x: out.append(' '*(sp//W[32])); x+=sp
        out.extend(word); x+=ww; word=[]; ww=0; sp=0
    for t in toks(s):
        if t==' ':
            flush(); sp+=W[32]
        elif t in('/','\n'): flush(); sp=0; brk()
        elif t=='{p}': flush(); sp=0; nl('{p}')
        else: word.append(t); ww+=width(t,W,cw)
    flush(); return out
def encode(s,**k):
    b=b''
    for t in wrap(s,**k):
        if t.strip(' ')=='' : b+=t.replace('\n','\r').encode()
        else: b+=enc1(t)
    return b
def raw(s): return b''.join(enc1(t) for t in toks(s))
TAIL=re.compile(r'((?:\{[fw]\d+\})+)[/\n^ ]*$')
def fin(jp,en):
    """carry over trailing control codes of the original"""
    a=TAIL.search(jp.rstrip('/\n^ ')) ; 
    if a and not re.search(r'\{[fw]\d+\}$',en): en+=a[1]
    return en
