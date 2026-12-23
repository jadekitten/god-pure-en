import sys; sys.path.insert(0,'tools')
from exetext import words,key,TAB
qs=sys.argv[1:]
for f,(t,n) in TAB.items():
    if f=='idesc': continue
    for l in open(f'trx/{f}.txt',encoding='utf8'):
        if '|' in l and l[0] not in '#=':
            k,en=l.rstrip('\n').split('|',1); j=key(words(t+4*int(k),1)[0])
            if any(x in j or x.lower() in en.lower() for x in qs): print(f,k,j,'=',en)
