# 회로를 돌리고 재서 cases.csv를 만든다: python3 measure.py ./run
import json,sys,subprocess,os
import numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
K=json.load(open('arms.json'));D=K['dump'];EXE=sys.argv[1] if len(sys.argv)>1 else './run'
def ridge(M,y,tr):
    cl=np.unique(y);A=M[tr];w=A.T@np.linalg.solve(A@A.T+3*np.eye(len(A)),(y[tr][:,None]==cl)*1.-((y[tr][:,None]==cl)*1.).mean(0));return cl[(M@w).argmax(1)]
def onehot(I):
    M=np.zeros((len(I),512));M[np.arange(len(I))[:,None],I]=1;return M
def one(j):
    t,r,s=j;o=subprocess.run([EXE,str(s)]+f"{K['base']} {K['tasks'][t]} {K['rules'][r]} DUMP {D}".split(),capture_output=True,text=True,check=True).stdout.splitlines()
    d={l.split(',')[0]:l.split(',')[2:] for l in o if l[0] not in 'XBQ'};f=lambda c,q=0:sum(float(x.split('/')[q]) for x in d[c])
    R=dict(task=t,rule=r,seed=s,stored0=f('S0'),stored1=f('S1'),stored2=f('S2'),two_step1=f('S1',1),group1=f('C1'),recognized=100*float(d['G1'][8]),novel=100*float(d['K'][0]),just_after=100*np.mean([float(x) for x in d['I']]),links=int(d['U'][0]),links_all=int(d['U'][0])+int(d['U'][1])+int(d['U'][3]))
    g=lambda c:np.array([[int(v) for v in l.split(',')[2:]] for l in o if l[0]==c])
    R.update(found=100*float(d['T'][0]),false=100*float(d['T'][1]))
    # X: 앞 자극과 가운데를 준 뒤. 32번 이상 겪은 일만
    B=g('X');y,rp,gr,se=B[:,:4].T;n=np.arange(len(B))%D;tr=n<D*2//3;h=rp>=32;lin=ridge(onehot(B[:,4:]),y,tr)
    R.update(ctx_stored=(se==y).sum()/D,ctx_linear=100*(lin==y)[h&~tr].mean(),ctx_group=100*(gr==y)[h].mean(),ctx_sense=100*(se==y)[h].mean(),ctx_other=100*(se==np.where(y%6==2,y+3,y-3))[h].mean())
    # 표시한 경험(번호가 4의 배수)과 나머지를 나누어: 담긴 맥락의 비율(X 전부), 자극 하나로 담긴 비율. 반복이 맞은 비율
    w=(y//6)%4==0;v=np.array([float(x.split('/')[0]) for x in d['S1']]);e=np.arange(len(v))%4==0;jj=[float(x) for x in d['J']]
    R.update(ctx_marked=100*(se==y)[w].mean(),ctx_rest=100*(se==y)[~w].mean(),cue_marked=100*v[e].mean(),cue_rest=100*v[~e].mean(),replays=int(jj[0]),replay_ok1=100*jj[1],replay_ok2=100*jj[2],passed=int(jj[3]+jj[4]),passed_ok=100*jj[3]/max(1,jj[3]+jj[4]))
    # 되뇐 횟수와, 표시한 경험을 겪은 횟수로 나눈 것(32번 미만과 이상)
    hh=[float(x) for x in d['H']];R.update(turns=int(hh[0]),apart=hh[1],marked_few=100*(se==y)[w&(rp<32)].mean() if (w&(rp<32)).any() else np.nan,marked_much=100*(se==y)[w&(rp>=32)].mean() if (w&(rp>=32)).any() else np.nan)
    # B: 자극 하나만 준 뒤. 읽기의 한계와 틀린 떠올림의 갈래
    Q=g('Q')[:,1:];O=Q@Q.T;B=g('B');a,rp,on,gr,se=B[:,:5].T;n=np.arange(len(B))%D;tr=n<D*2//3;h=rp>=32;lin=ridge(onehot(B[:,5:]),a+1,tr)
    R.update(cue_linear=100*(lin==a+1)[h&~tr].mean(),cue_onestep=100*(on==a+1)[h].mean(),cue_group=100*(gr==a+1)[h].mean(),cue_sense=100*(se==a+1)[h].mean())
    for nm,p in (('onestep',on),('group',gr)):
        w=h&(p!=a+1);oa=np.where(p>=0,O[p,a],0);ob=np.where(p>=0,O[p,a+1],0);R[f'err_{nm}_like_now']=100*((oa>=4)&(oa>ob))[w].mean() if w.any() else np.nan;R[f'err_{nm}_like_next']=100*((ob>=4)&(ob>oa))[w].mean() if w.any() else np.nan
    return R
if __name__=='__main__':
    J=[(t,r,s) for s in range(*K['seeds']) for t in K['tasks'] for r in K['use'][t]];os.environ['OPENBLAS_NUM_THREADS']='1'
    with ProcessPoolExecutor(os.cpu_count()) as e:pd.DataFrame(list(e.map(one,J,chunksize=4))).round(3).to_csv('cases.csv',index=False)
