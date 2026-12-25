import subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1];S=eval(sys.argv[2]);A=sys.argv[3:]
def go(j):return subprocess.run([B,str(j[2])]+j[0].split()+['BIG',str(j[1])],capture_output=True,text=True).stdout
J=[(a,w,s) for a in A for w in(1,2,3) for s in S]
with ThreadPoolExecutor(2) as e:Z=dict(zip(J,e.map(go,J)))
for a in A:
    print('>>',a[-90:])
    for w,nm in((1,'xor'),(2,'외우기'),(3,'차례로')):
        C=collections.defaultdict(list);bad=0
        for s in S:
            for l in Z[a,w,s].splitlines():
                v=l.split(',');bad+=v[2]=='99999'
                if v[2]!='99999':C[v[1],v[3]].append([float(x) for x in v[4:7]])
        print('  ',nm,'폭주',bad,' '.join(f"{k[0]}/{k[1]} {100*sum(x[0] for x in v)/len(v):.0f}(침묵 {100*sum(x[1] for x in v)/len(v):.0f})" for k,v in C.items() if w<3 or k[1]=='b1' or k[0]=='all'),'갈림 %.0f%%'%(100*sum(x[2] for v in C.values() for x in v)/max(1,sum(len(v) for v in C.values()))))
