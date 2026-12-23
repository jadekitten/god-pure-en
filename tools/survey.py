import re
exe=open('SLPS_009.44','rb').read()
def sj(b,mn=4):
    return re.finditer(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){%d,}'%mn,b)
def show(d,mn,k,ratio):
    n=0
    for m in sj(d,mn):
        try:s=m.group().decode('cp932')
        except: continue
        if sum('\u3040'<=c<='\u30ff' for c in s)*ratio>len(s):
            n+=1
            if n<k: print(hex(m.start()),s[:60])
    print('sjis',n)
show(exe,4,40,3)
for m in re.finditer(rb'[\x20-\x7e]{8,}',exe):
    t=m.group()
    if re.search(rb'DAT|STR|MOVIE|cdrom|TIM|\\|%',t): print(hex(m.start()),t[:80])
for f in('GOD.DAT','DATA/OUT3MIN.DAT'):
    d=open(f,'rb').read(1<<24); print(f,len(d))
    for o in range(0,0x100,32): print(d[o:o+32].hex(' '))
    show(d,6,15,2)
    print('TIM',len(re.findall(rb'\x10\0\0\0[\x08\x09\x02]\0\0\0',d)),'VAB',d.count(b'pBAV'),'SEQ',d.count(b'pQES'))
