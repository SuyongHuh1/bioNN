import json,subprocess,sys,csv,numpy as np
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));exe=sys.argv[1];S=range(int(sys.argv[2]),int(sys.argv[3])+1) if len(sys.argv)>3 else range(K['seeds'][0],K['seeds'][1]+1);pre=sys.argv[4] if len(sys.argv)>4 else ''
bits=lambda s:np.frombuffer(s.encode(),np.uint8)-48.
def mix(V):
    """무리(따로 0~319, 만남 320~511)마다: 조합 고유의 몫(%), 한 자극만 따르는 세포, 켜짐이 달라지는 세포"""
    T=np.array([bits(v[8])/8 for v in V]).reshape(8,4,-1);m=T.mean((0,1));a=4*((T.mean(1)-m)**2).sum(0);b=8*((T.mean(0)-m)**2).sum(0);t=((T-m)**2).sum((0,1));r=[]
    for s in(slice(0,320),slice(320,512)):on=t[s]>.3;r+=[100*(t-a-b)[s].sum()/max(t[s].sum(),1e-9),int((np.maximum(a,b)[s][on]>.95*t[s][on]).sum()),int(on.sum())]
    return r
def go(j):
    s,w,a=j;o=subprocess.run(f"ulimit -s 65536; {exe} {s} {K['base']} {K['arms'][w][a]}",shell=True,executable='/bin/bash',capture_output=True,text=True,check=True).stdout
    Q=[l.split(',') for l in o.splitlines()];V={}
    for q in Q:
        if q[0]=='V' and q[4] in('0','4096'):V.setdefault(tuple(q[1:5]),[]).append(q)
    M=[]
    for k,v in V.items():
        h=np.array([q[6]=='1' for q in v]);Y=np.array([bits(q[9]) for q in v]);z=Y[~h].mean(0) # 기준: 줄마다 평균만 말하기
        p=z+1e-9*np.arange(8);p=p>=np.sort(p)[4];M.append([w,a,*k,*(f'{x:.2f}' for x in mix(v)),f'{(p==Y[h]).mean():.4f}'])
    return [[w,a,*q[1:12]] for q in Q if q[0]=='U'],M
with ThreadPoolExecutor(2) as e:Z=list(e.map(go,[(s,w,a) for s in S for w in K['arms'] for a in K['arms'][w]]))
for i,(f,h) in enumerate((('cases.csv','world arm seed wiring task limit seen_whole seen_scene seen_lines new_whole new_scene new_lines edits'),('mix.csv','world arm seed wiring task limit apart_combo apart_pure apart_active meet_combo meet_pure meet_active mean_lines'))):
    with open(pre+f,'w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow(h.split());c.writerows(r for z in Z for r in z[i])
