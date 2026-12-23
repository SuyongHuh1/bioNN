
import subprocess,pathlib,time
import pandas as pd,numpy as np
def load(out,arms):
    L=[];H=[]
    for nm in arms:
        for p in sorted(pathlib.Path(out).glob(nm+'__*.csv')):
            for l in open(p):
                q=l.strip().split(',')
                if q[0]=='L':L.append([nm]+list(map(float,q[1:])))
                elif q[0]=='H':H.append([nm]+list(map(float,q[1:])))
    L=pd.DataFrame(L,columns='arm seed type rev lim A B W err cure gain loss empty dead rej nvalid'.split());L['J']=L.A/L.B*100;L['full']=(L.A==L.B)*100.
    return L,H
import json,sys
D=sys.argv[1];A=json.load(open('arms.json'));L,_=load(D,A['main']);K,H=load(D,A['deep']);E=L[L.lim==4096]
H=pd.DataFrame(H,columns='arm seed type rev lim row dist mass n tow away none fix'.split())
print('방식별 4096회',E.groupby('arm').size().to_dict());g=E.groupby('arm')[['J','full','W','err','cure','gain','loss','empty']].mean().reindex(A['main']).round(1);g['full_n']=E.groupby('arm').full.agg(lambda x:int((x>0).sum()));print(g.to_string())
print(L.pivot_table(index='arm',columns='lim',values='J').reindex(A['main']).round(1).to_string())
def d(X,a,b,m):
    k=['seed','type','rev'];p=X[X.arm==a].set_index(k)[m];q=X[X.arm==b].set_index(k)[m];z=(p-q).dropna().groupby('seed').mean();s=z.std()/len(z)**.5;return f'{a}-{b} {m} {z.mean():+.2f} [{z.mean()-3.5*s:+.2f}, {z.mean()+3.5*s:+.2f}] 시드{len(z)}'
for b in ['O','D','C-dir','C-place','C-strength','C-keep','C+cancel','lastonly','notime']:print(d(E,'C',b,'J'),'|',d(E,'C',b,'full'))
print(d(E,'jit2','C','J'),'|',d(E,'D','O','J'))
F=K[K.lim==4096];g=F.groupby('arm')[['J','full','W','err','cure','gain','loss','empty','rej','nvalid']].mean().reindex(A['deep']).round(1);g['n']=F.groupby('arm').size();print(g.to_string())
print(d(F,'C_d2','C_d6','J'));print(d(F,'C_d4','C_K4','J'));print(d(F,'C_d2','C_d8','J'))
S=[]
for nm in A['deep']:
    for p in sorted(pathlib.Path(D).glob(nm+'__*.csv')):
        S+=[[nm]+list(map(float,l.split(',')[1:])) for l in open(p) if l[0]=='S']
S=pd.DataFrame(S,columns='arm seed type rev lim dist pat rate'.split())
for lim in (0,4096):
    print('발화열 종류 수(최대 문항 수), 거리별 lim',lim);print(S[S.lim==lim].pivot_table(index='arm',columns='dist',values='pat').round(1).to_string());print('발화율 %');print((S[S.lim==lim].pivot_table(index='arm',columns='dist',values='rate')*100).round(1).to_string())
for m in ('tow','away','fix','mass'):
    print(m,'(한 연결, 거리별, 모든 시점)');print((H.pivot_table(index='arm',columns='dist',values=m)*(5 if m!='mass' else 1)).round(1).to_string())
print('시점별 요청의 정확도');print((H[H.lim.isin([0,128,1024,4096])].pivot_table(index='arm',columns='lim',values=['tow','away'])*5).round(1).to_string())
q=F[F.arm.isin(['C_d6','C_d8'])];print(q[['arm','seed','type','rev','A','W','empty','dead']].to_string())
