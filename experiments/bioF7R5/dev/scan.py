import subprocess,sys,statistics as st
from concurrent.futures import ThreadPoolExecutor as T
from collections import defaultdict
S=range(1,1+int(sys.argv[1]));G=[l.strip() for l in sys.stdin if l.strip()];W=sys.argv[2].split(',')
def go(j):
    a,s,w=j;o=subprocess.run(['./run5',str(s),'WD']+(w+' '+a).split(),capture_output=True,text=True);return a,w,[l.split(',') for l in o.stdout.splitlines()],o.stderr.strip().split('\n')[-1].split(',')
D=defaultdict(lambda:defaultdict(list));H=defaultdict(list)
for a,w,r,e in T(2).map(go,[(a,s,w) for a in G for s in S for w in W]):
    if len(e)==6:H[a,w].append([float(x) for x in e])
    m=max(int(q[2]) for q in r)
    for q in r:
        if int(q[2])==m:D[a][w,q[1],q[3]].append(100*float(q[4]))
        if m==99999:D[a][w,'DEAD','x'].append(1)
f=lambda a,*k:'%.0f'%st.mean(D[a][k]) if D[a].get(k) else '-'
for a in G:
    o=[]
    for w in W:
        if w in('1','2'):o.append(w+':'+' '.join(f(a,w,'all',k) for k in(['order','gap'] if w=='1' else ['step1','step4','step5','step6'])))
        else:
            ks=['b1','b4'] if 'SEQ' in w else ['seen'] if w=='6' else ['seen','new']
            h=H[a,w];hs=' '.join('%.1f'%st.mean(x[i] for x in h) for i in(0,1,2,4,5)) if h else '-'
            o.append(f"{w}: "+'/'.join(f(a,w,'all',k) for k in ks)+' off '+'/'.join(f(a,w,'free_off',k) for k in ks)+f' [켜짐 조합 덮음 몇개 문턱 {hs}]')
        if D[a].get((w,'DEAD','x')):o[-1]+=' X'
    print(f'[{a}]',' | '.join(o),flush=True)
