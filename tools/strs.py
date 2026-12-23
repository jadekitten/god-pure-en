import re,struct
from table import *
_k=set('あいうえおかがきぎくぐけげこごさざしじすずせぜそたただちっつてでとどなにぬねのはばひびふぶへべほぼまみむめもゃやゅゆょよらりるれろわをんー。、!?… ')
def score(s):
    if not s: return 0
    t=re.sub(r'<..>','',s); return sum(c in _k or 'ァ'<=c<='ヴ' for c in t)/max(1,len(t))
def find(d,a=0,b=None,mn=6):
    """NUL-terminated runs that look like dialogue; parse with 0c/0f args"""
    b=b or len(d); r=[]; i=a
    while i<b:
        j=i;ok=True;n=0
        while j<b and d[j]!=0:
            c=d[j]
            if c==0x0f and j+2<b: j+=3
            elif 1<=c<=8 or c==0x0c: j+=2; n+=1
            else: j+=1; n+=1
        if n>=mn:
            s=dec(d,i,j)
            bad=len(re.findall(r'<(?!0[a-f]|1[0-9a-f]|00)..>|\{',s))
            if bad==0 and score(s)>0.6 and len(s)>=mn: r.append((i,j,s))
        i=j+1
    return r
