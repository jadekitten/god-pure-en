import sys,json,re,collections
sys.path.insert(0,'tools')
from align import *
EL=en_list(); J={i:ps_msgs(i) for i in MAPS}
C=json.load(open('align2.json')); C.sort(key=lambda c:-c[0])
best={}; usedseg=collections.Counter()
for sc,i,P in C:
    for k,y,c,s in P:
        q=(sc,c); 
        if (i,k) not in best: best[(i,k)]=(y,c,s,sc)
uniq={}; order=[]
for i in MAPS:
    for k,t in enumerate(J[i]):
        b=best.get((i,k))
        if t not in uniq: uniq[t]=dict(id=len(order),jp=t,at=[(i,k)],c=b); order.append(t)
        else:
            u=uniq[t]; u['at'].append((i,k))
            if b and (u['c'] is None or b[1]>u['c'][1]): u['c']=b
out=[]
for t in order:
    u=uniq[t]; c=u['c']; u['en']=EL[c[0]][-1] if c else None; out.append(u)
json.dump(out,open('work.json','w',encoding='utf8'),ensure_ascii=False)
if __name__=='__main__':
    print(len(out),sum(len(u['jp']) for u in out),sum(1 for u in out if u['en']),sum(len(u['jp']) for u in out if not u['jp'].strip()))
    odd=[u for u in out if re.search(r'<ff>|<fe>',u['jp'])]; print('odd',len(odd),[u['jp'][:40] for u in odd[:5]])
