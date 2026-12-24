# 회로를 돌려 human.csv(간격과 지연)와 store.csv(64경험 담기)를 만든다: python3 measure.py ./run
import json,sys,subprocess,os
import numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));EXE=sys.argv[1] if len(sys.argv)>1 else './run'
run=lambda s,k:subprocess.run([EXE,str(s)]+f"{K['base']} {k}".split(),capture_output=True,text=True,check=True).stdout.splitlines()
def human(j):
    r,v,g,s=j;o=run(s,f"{K['tasks']['part64']} {K['human']} {K['rules'][r]} "+('RK 0 GAP 0' if v=='none' else f"{K['review'][v]} GAP {g}"));J=[l.split(',') for l in o if l.startswith('J,')][0]
    return [dict(rule=r,review=v,gap=g,seed=s,delay=int(x[2]),two=float(x[3]),one=float(x[4]),links=int(x[5]),ok1=100*float(J[3]),ok2=100*float(J[4])) for x in (l.split(',') for l in o if l.startswith('M,'))]
def store(j):
    t,r,p,s=j;D=K['dump'];o=run(s,f"{K['tasks'][t]} XF 1 {'MIX 1' if p=='mixed' else ''} {K['rules'][r]} DUMP {D}");d={l.split(',')[0]:l.split(',')[2:] for l in o if l and l[0] not in 'XBQ'}
    B=np.array([[int(a) for a in l.split(',')[2:6]] for l in o if l.startswith('X,')]);y,rp,gr,se=B.T;h=se==y
    return dict(task=t,rule=r,order=p,seed=s,ctx_stored=h.sum()/D,few=100*h[rp<32].mean(),much=100*h[rp>=32].mean(),recognized=100*float(d['G1'][8]),links=int(d['U'][0]))
if __name__=='__main__':
    H=[]
    for s in range(*K['seeds']):
        for r in K['rules']:
            H.append((r,'none',0,s))
            for v in K['review']:
                if r=='gap' and v=='self':continue
                H+=[(r,v,g,s) for g in K['gaps'] if r!='gap' or g in(0,32)]
    S=[(t,r,p,s) for s in range(*K['store_seeds']) for t in K['tasks'] for r in K['store_rules'] for p in('blocked','mixed')]
    with ThreadPoolExecutor(os.cpu_count()) as e:
        pd.DataFrame([x for y in e.map(human,H) for x in y]).to_csv('human.csv',index=False);pd.DataFrame(list(e.map(store,S))).round(3).to_csv('store.csv',index=False)
