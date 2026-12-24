# 회로를 돌려 delay.csv(오래 뒤 기억), restore.csv(되돌려 보기), store.csv(64경험 담기)를 만든다: python3 measure.py ./run
import json,sys,subprocess,os
import numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));EXE=sys.argv[1] if len(sys.argv)>1 else './run'
PART=['none','inputs','cells','reading','ease','inputs+ease','cells+reading','inputs+ease+cells']
run=lambda s,k:subprocess.run([EXE,str(s)]+f"{K['base']} {k}".split(),capture_output=True,text=True,check=True).stdout.splitlines()
def delay(j):
    r,f,s=j;dg=r=='base';D=[];B=[]
    for l in run(s,f"{K['tasks']['part64']} {K['human']} {K['rules'][r]} {'FU 2' if f=='only' else ''} {'DG 1' if dg else ''}"):
        if not l.startswith('M,'):continue
        x=l.split(',');d=int(x[2]);v=dict(rule=r,fill=f,seed=s,two=float(x[3]),one=float(x[4]))
        B.append(dict(v,delay=d//10,restored=PART[d%10])) if d>1024 else D.append(dict(v,delay=d))
    return D,B
def store(j):
    t,r,p,s=j;D=K['dump'];o=run(s,f"{K['tasks'][t]} XF 1 {'MIX 1' if p=='mixed' else ''} {K['rules'][r]} DUMP {D}");d={l.split(',')[0]:l.split(',')[2:] for l in o if l and l[0] not in 'XBQ'}
    B=np.array([[int(a) for a in l.split(',')[2:6]] for l in o if l.startswith('X,')]);y,rp,gr,se=B.T;h=se==y;old=y//6<32
    return dict(task=t,rule=r,order=p,seed=s,ctx_stored=h.sum()/D,first_half=100*h[old].mean(),last_half=100*h[~old].mean(),few=100*h[rp<32].mean(),much=100*h[rp>=32].mean(),one_cue1=sum(float(x.split('/')[0]) for x in d['S1']),one_cue2=sum(float(x.split('/')[0]) for x in d['S2']),recognized=100*float(d['G1'][8]),recognized2=100*float(d['G2'][8]),novel=100*float(d['K'][0]),links=int(d['U'][0]))
if __name__=='__main__':
    H=[(r,f,s) for s in range(*K['seeds']) for r in K['delay_rules'] for f in('usual','only')];S=[(t,r,p,s) for s in range(*K['store_seeds']) for t in K['tasks'] for r in K['rules'] for p in('blocked','mixed')]
    with ThreadPoolExecutor(os.cpu_count()) as e:
        z=list(e.map(delay,H));pd.DataFrame([x for a,b in z for x in a]).to_csv('delay.csv',index=False);pd.DataFrame([x for a,b in z for x in b]).to_csv('restore.csv',index=False)
        pd.DataFrame(list(e.map(store,S))).round(3).to_csv('store.csv',index=False)
