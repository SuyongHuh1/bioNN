import subprocess,sys,math
from concurrent.futures import ThreadPoolExecutor as TP
from collections import defaultdict
S=range(420000,420000+int(sys.argv[1]));M='fatigue,slow,noise,leak,sparse,direct'
# 흔들림, 방해 자극 수, 간격, 비움
A=[(0,0,7,0),(1,0,7,0),(2,0,7,0),(4,0,7,0),(0,0,10,0),(0,0,14,0),(0,0,18,0),(0,1,4,1),(0,1,4,0),(0,2,4,1),(0,2,4,0)]
J=[(s,o,a) for a in A for o in('',M) for s in S];go=lambda j:subprocess.run(['./run',str(j[0]),j[1]]+[str(x) for x in j[2]],capture_output=True,text=True).stdout
with TP(2) as e:R=list(e.map(go,J))
open('cases.csv','w').write('seed,circuit,jitter,distractors,gap,blank,correct,silent,burst\n'+''.join(R))
