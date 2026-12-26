import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
# python3 scan.py 시드수 첫시드 "과제,과제" "이름=값 값" ...
S=range(int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[1]));T=sys.argv[3].split(',');A=[a.split('=',1) for a in sys.argv[4:]]
e=ThreadPoolExecutor(2);F={(n,t,s):e.submit(lambda x=x,t=t,s=s:subprocess.run(['./run',str(s),t]+x.split(),capture_output=True,text=True).stdout) for n,x in A for t in T for s in S}
for t in T:
    for n,x in A:
        D=defaultdict(list);b=0
        for s in S:
            for l in F[n,t,s].result().splitlines():
                v=l.split(',')
                if v[2]=='burst':b+=1
                else:D[v[2]].append((100*float(v[3]),100*float(v[4])))
        print(f'{t:8s} {n:14s}',' '.join(f'{k} {sum(x[0] for x in v)/len(S):.0f}({sum(x[1] for x in v)/len(S):.0f})' for k,v in D.items()),f'폭주 {b}' if b else '',flush=True)
