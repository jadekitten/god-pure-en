import json,sys,re
W=json.load(open('work.json',encoding='utf8')); a,b=int(sys.argv[1]),int(sys.argv[2]); last=None
for u in W[a:b]:
    j=u['jp'].replace('\n','/').replace('^','')
    if len(re.sub(r'\{\w+\}|<..>','',j))<3 and not re.search('[ぁ-んァ-ヶ!?…]',j): continue
    if u['at'][0][0]!=last: last=u['at'][0][0]; print('==',last)
    print(u['id'],j.strip('/'))
    if u['en'] and (u['c'][1]>7):
        t=u['en'].replace('\n','/'); n=max(60,len(re.sub(r'\{\w+\}','',j))*3); print(' ~'+t[:n])
