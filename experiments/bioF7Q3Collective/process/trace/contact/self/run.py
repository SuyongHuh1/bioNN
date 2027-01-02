"""BUILD=dir python3 run.py first n mix layer maxmult out.csv [SIGMA=.2 LASTONLY=1]"""
import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
B=os.environ['BUILD'];C=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../forget/cuts.txt')
a,n,mix,layer,mx,out=sys.argv[1:7];a=int(a);n=int(n);env={**os.environ,**dict(x.split('=') for x in sys.argv[7:])}
f=lambda s:subprocess.run([B+'/q3contact',str(s),str(min(s+2,a+n)),mix,layer,mx],stdin=open(C),capture_output=True,text=True,env=env,check=True).stdout
h=subprocess.run([B+'/q3contact','0','0','head','0','0'],stdin=open(C),capture_output=True,text=True).stdout
with ThreadPoolExecutor(2) as t,open(out,'w') as o:
    o.write(h)
    for r in t.map(f,range(a,a+n,2)):o.write(r);o.flush()
