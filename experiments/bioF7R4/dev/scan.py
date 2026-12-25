import subprocess,sys,statistics as st
from concurrent.futures import ThreadPoolExecutor as T
from collections import defaultdict
S=range(1,1+int(sys.argv[1]));G=[l.strip() for l in sys.stdin if l.strip()]
W=(sys.argv[2] if len(sys.argv)>2 else '1,2,3,4,5,6,6 SEQ 1').split(',')
def go(j):
    a,s,w=j;o=subprocess.run(['./run4',str(s),'WD']+(w+' '+a).split(),capture_output=True,text=True);import re;m=re.search(r'켜지는 세포 (\d+), 조합 ([\d.]+)',o.stderr);H[a,w].append((float(m[1]),float(m[2])) if m else (0,0));return a,w,[l.split(',') for l in o.stdout.splitlines()]
N={'1':'','2':'','3':'xor ','4':'both ','5':'half ','6':'mem ','6 SEQ 1':'seq '};H=defaultdict(list);D=defaultdict(lambda:defaultdict(list))
for a,w,r in T(2).map(go,[(a,s,w) for a in G for s in S for w in W]):
    m=max(int(q[2]) for q in r)
    for q in r:
        if int(q[2])==m and q[1]=='all':D[a][N[w]+q[3]].append((float(q[4]),float(q[5]),m==99999))
for a in G:print(f'[{a}]',' '.join(f"{k}={100*st.mean(x[0] for x in v):.0f}/{100*st.mean(x[1] for x in v):.0f}"+('X%d'%sum(x[2] for x in v) if any(x[2] for x in v) else '') for k,v in D[a].items() if not(k.startswith('seq') and k[4:] in('seen','new')) and k not in('mem new',) and not(k.startswith(('xor','both','half','mem ')) and k.split()[1][0]=='b')),'| 남는 세포',*(f"{N[w].strip()}:{st.mean(x[0] for x in H[a,w]):.0f}개x{st.mean(x[1] for x in H[a,w]):.1f}" for w in W if N[w]),flush=True)
