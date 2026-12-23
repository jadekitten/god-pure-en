import sys,pickle; sys.path.insert(0,'tools'); import god
k,R=pickle.load(open('dec_en/pics.pkl','rb')); ns=lambda n:(n+2047)//2048
bad=[(e,len(god.raw(e)),len(R[e])) for e in R if ns(len(R[e]))>ns(len(god.raw(e)))]
print('42:',len(R[42]),'grown sectors:',bad)
