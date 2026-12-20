# Exploratory statistics only
import glob,numpy as np
for k in [0,2,3,4,5]:
 a=[]
 for fn in glob.glob('confirm/*.steps'):
  for l in open(fn):
   s=l.split()
   if int(s[2])==k and s[5]=='1':a.append([int(s[6]),len(s)-8,float(s[7])])
 c,w,e=np.array(a).T
 print(k,len(w),'no candidates',sum(c==0),'zero',sum(w==0),'pooled zero%',round(100*np.mean(w==0),3),'mean when changed',round(w[w>0].mean(),3),'residual mean square',round(np.mean((w-e)**2),3))
