import glob,os
from faster_whisper import WhisperModel
m=WhisperModel('large-v3',device='cuda',compute_type='float16')
for f in sorted(glob.glob('mov/jp/*.wav')):
    s,i=m.transcribe(f,language='ja',vad_filter=True,beam_size=5)
    L=[(x.start,x.end,x.text,x.no_speech_prob) for x in s]; print('##',os.path.basename(f),round(i.duration,1),flush=True)
    for a,b,t,n in L: print('%.1f-%.1f %.2f %s'%(a,b,n,t),flush=True)
