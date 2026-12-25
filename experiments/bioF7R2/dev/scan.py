import subprocess,itertools,sys,statistics as st
from concurrent.futures import ThreadPoolExecutor as T
base=sys.argv[1]; grid=[l.strip() for l in sys.stdin if l.strip()]
def go(j):
    a,s,w=j;o=subprocess.run(['./run2s',str(s),'WD',w]+(base+' '+a).split(),capture_output=True,text=True).stdout;return a,w,[l.split(',') for l in o.splitlines()]
seeds=range(1,1+int(sys.argv[2]))
D={}
for a,w,r in T(2).map(go,[(a,s,w) for a in grid for s in seeds for w in '12']):
    m=max(int(q[2]) for q in r)
    for q in r:
        if int(q[2])==m: D.setdefault(a,{}).setdefault((q[1][0]+':' if q[1]=='slow' else '')+q[3],[]).append((float(q[4]),float(q[5]),float(q[7]),float(q[6])))
for a in grid:print(f'{a:34s}',' '.join(f"{k}={100*st.mean(x[0] for x in v):.0f}/{100*st.mean(x[1] for x in v):.0f}" for k,v in D[a].items()),'rate %.4f'%st.mean(x[2] for x in D[a]['order']),'t %.1f'%st.mean(x[3] for x in D[a]['order']))
