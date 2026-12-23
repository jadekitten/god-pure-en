import json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z=json.load(open(R+'/align_raw.json',encoding='utf8')); EN=Z['en']; JP={int(k):v for k,v in Z['jp'].items()}
def choose(th=6):
    m={}
    for s,i,b,path in Z['cand']:
        fr=[p for p in path if (i,p[0]) not in m]
        if len(fr)<0.6*len(path) : continue
        if s<th: continue
        for a,k,x in fr: m[(i,a)]=(k,x,s)
    return m
if __name__=='__main__':
    m=choose(); tot=sum(len(v) for v in JP.values()); print(len(m),'/',tot, 'EN used',len({v[0] for v in m.values()}),'of',len(EN))
    import random; random.seed(3)
    ks=sorted(m); 
    for t0 in random.sample(range(len(ks)-6),6):
        for k in ks[t0:t0+4]:
            e,x,s=m[k]; print(k,round(x,1),round(s),'|',JP[k[0]][k[1]][:75].replace('\n','/'),'|',EN[e][3][:85].replace('\n','/'))
        print()
