import subprocess,sys,os,io
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
B=os.environ['BUILD']
C='../forget/cuts.txt'
def go(a,n,mode,env={}):
    f=lambda s:subprocess.run([B+'/q3scene',str(s),str(min(s+4,a+n)),mode],stdin=open(C),capture_output=True,text=True,env={**os.environ,**env},check=True).stdout
    h=subprocess.run([B+'/q3scene','0','0','head'],stdin=open(C),capture_output=True,text=True).stdout
    with ThreadPoolExecutor(2) as t:return pd.read_csv(io.StringIO(h+''.join(t.map(f,range(a,a+n,4)))))
ok=['E1_ok','E6_ok','E24_ok','mix6_ok','mix12_ok','mix24_ok','free24_ok','free64_ok','Sonly6_ok']
if __name__=='__main__':
    a,n,mode,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
    d=go(a,n,mode,dict(x.split('=') for x in sys.argv[5:]));d.to_csv(out,index=False)
    print((d.groupby(['mix','d','env','arm'],sort=False)[['pre','sep','graph','links']+ok].mean()*100).round(1).query("arm in ['old','scene','given']").to_string())
