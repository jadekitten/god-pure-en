import numpy as np,subprocess,os
from concurrent.futures import ThreadPoolExecutor
img=np.memmap('orig/god.bin','u1','r').reshape(-1,2352)
def f(l):
    a,s,_,p=l.split(); a=int(a); n=(int(s)+2047)//2048; nm=p[6:-4]; r=f'mov/raw/{nm}.str'
    if not os.path.exists(r): img[a:a+n].tofile(r)
    subprocess.run(['ffmpeg','-v','error','-y','-i',r,'-vf',"fps=1,scale=240:-1,drawtext=text='%{pts\\:hms}':fontsize=16:fontcolor=yellow:box=1:boxcolor=black,tile=8x20",'-frames:v','1',f'mov/sheet/{nm}.png'],capture_output=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',r,'-vn','-ac','1','-ar','16000',f'mov/jp/{nm}.wav'],capture_output=True)
    i=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames,sample_rate,channels,duration','-of','csv=p=0',r],capture_output=True,text=True); return nm,n,i.stdout.split()
L=[l for l in open('files/_filelist.txt') if 'MOVIE/' in l]
with ThreadPoolExecutor(6) as X:
    for r in X.map(f,L): print(*r)
