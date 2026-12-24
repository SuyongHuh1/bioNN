# 회로를 돌려 receiver.csv(받는 회로), memory.csv(메모리 혼자, 세기)를 만든다: python3 measure.py ./run
import json,sys,subprocess,os
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));EXE=sys.argv[1] if len(sys.argv)>1 else './run'
def one(s):
    R=[];M={}
    for l in subprocess.run([EXE,str(s)]+f"{K['base']} {K['task']}".split(),capture_output=True,text=True,check=True).stdout.splitlines():
        x=l.split(',');v=list(map(float,x[2:]))if x[0]in'SAK'else[]
        if x[0]=='S':R.append(dict(seed=s,later=int(v[0]),signal=K['signals'][int(v[1])//4],rate=K['rates'][int(v[1])%4],examples=int(v[2]),learned=v[3],unseen=v[4],two_step=v[5],both=v[6],goal=v[7]))
        if x[0]=='A':M.setdefault(int(v[0]),dict(seed=s,later=int(v[0]))).update(alone1=v[1],alone2=v[2])
        if x[0]=='K':M.setdefault(int(v[0]),dict(seed=s,later=int(v[0]))).update(known=v[1],right=v[2],first_ok=v[3])
    return R,list(M.values())
if __name__=='__main__':
    with ThreadPoolExecutor(os.cpu_count()) as e:z=list(e.map(one,range(*K['seeds'])))
    pd.DataFrame([x for a,b in z for x in a]).to_csv('receiver.csv',index=False);pd.DataFrame([x for a,b in z for x in b]).to_csv('memory.csv',index=False)
