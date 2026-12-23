import subprocess,glob,os,sys
from PIL import Image,ImageDraw
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1]; out=sys.argv[2]
def f(r):
    nm=os.path.basename(r)[:-4]
    b=subprocess.run(['ffmpeg','-v','quiet','-i',r,'-vf','fps=0.5,scale=160:120','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; n=160*120*3
    F=[Image.frombytes('RGB',(160,120),b[i:i+n]) for i in range(0,len(b)-n+1,n)]; return nm,F
with ThreadPoolExecutor(6) as X: A=list(X.map(f,sorted(glob.glob(D+'/*.str'))))
rows=[]
for nm,F in A:
    print(nm,len(F)*2,'s')
    for k in range(0,len(F),11): rows.append((nm,k,F[k:k+11]))
per=13
for p in range(0,len(rows),per):
    C=Image.new('RGB',(11*162,per*134)); d=ImageDraw.Draw(C)
    for y,(nm,k,F) in enumerate(rows[p:p+per]):
        for x,im in enumerate(F): C.paste(im,(x*162,y*134+12)); d.text((x*162,y*134),f'{nm} {(k+x)*2}s',fill=(255,255,0))
    C.save(f'{out}{p//per}.png'); print(f'{out}{p//per}.png')
