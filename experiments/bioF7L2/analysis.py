import json,sys,pathlib
import pandas as pd,numpy as np
D=sys.argv[1];A=list(json.load(open('arms.json'))['arms']);L=[];S=[];H=[]
for a in A:
    for p in sorted(pathlib.Path(D).glob(a+'__*.csv')):
        for l in open(p):
            q=l.split(',')
            if q[0]!='SKIP':({'L':L,'S':S,'H':H}[q[0]]).append([a]+list(map(float,q[1:])))
L=pd.DataFrame(L,columns='arm seed type rev lim A B W err cure gain loss empty dead rej nvalid'.split());L['J']=L.A/L.B*100;L['full']=(L.A==L.B)*100.
S=pd.DataFrame(S,columns='arm seed type rev lim dist pat rate'.split());E=L[L.lim==4096];F=lambda x:x.reindex(A)
g=F(E.groupby('arm')[['J','full','W','err','cure','gain','loss','empty']].mean()).round(1);g['full_n']=E.groupby('arm').full.agg(lambda x:int((x>0).sum()));g['n']=E.groupby('arm').size();print(g.to_string())
print(F(L.pivot_table(index='arm',columns='lim',values='J')).round(1).to_string())
def d(a,b,m='J',X=E):
    k=['seed','type','rev'];z=(X[X.arm==a].set_index(k)[m]-X[X.arm==b].set_index(k)[m]).dropna().groupby('seed').mean();s=z.std()/len(z)**.5
    return f'{m} {z.mean():+.2f} [{z.mean()-3.5*s:+.2f}, {z.mean()+3.5*s:+.2f}] 시드{len(z)}'
for a,b in [('d8_race','d8_thr'),('d8_race','d8_cap'),('d8_race','d8_floor'),('d8_race','d8_global'),('d12_race','d12_thr'),('d8_race','d8_last'),('d12_race','d12_last'),('K4_race_slow','K4_last_slow'),('d8_race','d8_nodir'),('K4_thr_slow','K4_thr_fast'),('K4_race_slow','K4_race_fast'),('K4_race_slow','K4_thr_slow')]:print(a,'-',b,d(a,b),'|',d(a,b,'full'))
E2=L[L.lim==1024];print('1024회 d8 race-last',d('d8_race','d8_last','J',E2),'| d12',d('d12_race','d12_last','J',E2))
for lim in (0,4096):
    s=S[S.lim==lim];print('발화열 종류 수, 출력까지 거리별, 상한',lim);print(F(s.pivot_table(index='arm',columns='dist',values='pat')).round(1).to_string());print('발화율 %');print(F(s.pivot_table(index='arm',columns='dist',values='rate')*100).round(1).to_string())
z=E.copy();z['state']=np.where(z.full>0,'만점',np.where(z.W<50,'조용함','헤맴'));print(z.groupby(['arm','state']).agg(n=('J','size'),J=('J','mean'),W=('W','mean')).round(1).to_string())
