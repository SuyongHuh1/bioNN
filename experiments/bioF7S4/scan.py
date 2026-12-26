import subprocess,sys,os
B=os.environ.get('B','./run')
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
# python3 scan.py 시드수 첫시드 "10 14 20" "이름=값 값" ...   맞힌 %(침묵 %)
S=range(int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[1]));T=sys.argv[3].split();A=[a.split('=',1) for a in sys.argv[4:]];R=open('r10.txt').read().split()+['DLY','0']
e=ThreadPoolExecutor(os.cpu_count());F={(n,t,s):e.submit(lambda x=x,t=t,s=s:subprocess.run([B,str(s),t]+R+x.split(),capture_output=True,text=True).stdout) for n,x in A for t in T for s in S}
for n,x in A:
    for t in T:
        D=defaultdict(list)
        for s in S:
            for l in F[n,t,s].result().splitlines():
                v=l.split(',');v=v if B=='./run' else v[:1]+v[2:];D[v[1]].append((100*float(v[2]),100*float(v[3])))
        print(f'{n:9s} {t:7s}',' '.join(f'{k} {sum(a for a,_ in v)/len(S):.0f}'+(f'({sum(b for _,b in v)/len(S):.0f})' if sum(b for _,b in v)>50 else '') for k,v in D.items()),flush=True)
