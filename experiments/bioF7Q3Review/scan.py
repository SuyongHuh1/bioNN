import subprocess,random,sys
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
S=range(int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[1]));q=random.Random(5)
def split():
    while 1:
        a=[0,0,1,1];b=[0,0,1,1];q.shuffle(a);q.shuffle(b);return ''.join(str(x^y) for x in a for y in b)
def rnd():
    x=[0]*8+[1]*8;q.shuffle(x);return ''.join(map(str,x))
X={s:split() for s in S};Z={s:rnd() for s in S}
def go(j):
    t,o,s=j;return subprocess.run(['./run',str(s),'xor' if t=='random' else t,Z[s] if t=='random' else X[s],o],capture_output=True,text=True).stdout
J=[tuple(a.split(':')) for a in sys.argv[3:]];e=ThreadPoolExecutor(2);F={(t,o,s):e.submit(go,(t,o,s)) for t,o in J for s in S}
for t,o in J:
    D=defaultdict(list);b=0
    for s in S:
        for l in F[t,o,s].result().splitlines():
            v=l.split(',');d=l.rsplit(',',4);b+=d[4]=='1' if len(d)>4 else 0;D[d[1]].append((100*float(d[2]),100*float(d[3])))
    print(f'{t:7s} {o:34s}',' '.join(f'{k} {sum(x[0] for x in v)/len(S):.0f}(침묵 {sum(x[1] for x in v)/len(S):.0f}, 최저 {min(x[0] for x in v):.0f})' for k,v in D.items()),'폭주',b,flush=True)
