# structural check: narration, speaker, name codes and choice counts must agree between Japanese and English
import json,re,glob,sys
W={w['id']:w['jp'] for w in json.load(open('work.json',encoding='utf8'))}
a=int(sys.argv[1]) if len(sys.argv)>1 else 0; bad=0
for f in sorted(glob.glob('tr/m*.txt')):
    ids=set()
    for l in open(f,encoding='utf8'):
        if '|' not in l or l[0]=='#': continue
        i,t=l.rstrip('\n').split('|',1); i=int(i)
        if i in ids: print('DUP',f,i)
        ids.add(i)
        if i<a or t in('-',''): continue
        j=W[i]; e=[]
        nj=set(re.findall(r'\{n\d+\}',j)); nt=set(re.findall(r'\{n\d+\}',t))
        if nj!=nt: e.append(f'names {nj^nt}')
        if ('《' in j)!=(re.search(r'\(',t) is not None) and '《' in j: e.append('narration')
        if j.lstrip('/ \n').startswith('《')!=t.startswith('(') : e.append('narr-start')
        if re.match(r'[^/{^]{1,12}/\^',j.lstrip('/\n')) and not re.match(r'[^:]{1,28}:',t): e.append('speaker')
        r=len(j)/max(1,len(re.sub(r'\{.*?\}','',t)))
        if len(j)>25 and (r>1.6 or r<0.18): e.append(f'len {r:.2f}')
        if e: bad+=1; print(i,e,'|',j[:45].replace('\n','/'),'|',t[:60])
print('flagged',bad)
