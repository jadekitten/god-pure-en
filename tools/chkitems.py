# compare item/skill/enemy/place names quoted in the Japanese with the names used in the translation
import json,re,glob,sys
sys.path.insert(0,'tools')
from exetext import words,key,TAB
N={}
for f,(t,n) in TAB.items():
    if f=='idesc': continue
    for l in open(f'trx/{f}.txt',encoding='utf8'):
        if '|' not in l or l[0] in '#=': continue
        k,en=l.rstrip('\n').split('|',1)
        j=key(words(t+4*int(k),1)[0]).replace('゛','')
        if len(j)>=3: N.setdefault(j,set()).add((en,f))
W={w['id']:w['jp'] for w in json.load(open('work.json',encoding='utf8'))}
T={}
for f in sorted(glob.glob('tr/m*.txt')):
    for l in open(f,encoding='utf8'):
        if '|' in l and l[0]!='#':
            i,t=l.rstrip('\n').split('|',1); T[int(i)]=t
norm=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
seen=set(); names=sorted(N,key=len,reverse=True)
for i,t in sorted(T.items()):
    if i<int(sys.argv[1]) : continue
    j=re.sub('[\n/]','',W[i]); u=norm(re.sub(r'\{.*?\}','',t))
    for n in names:
        if n in j:
            j=j.replace(n,'#')
            if not any(norm(e).rstrip('s') in u for e,_ in N[n]):
                if (n,) in seen: continue
                print(i,n,[e for e,_ in N[n]],'<<',re.sub(r'\{w\d+\}','',t)[:90])
print(len(T),'lines;', 'dups/missing check:', [i for i in range(0,max(T)) if i not in T].__len__())
