"""Independent observers on stdout and stderr. No pooled rows are sent to the learner."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import subprocess,sys
b,first,n,tag=sys.argv[1:]
first,n=int(first),int(n)
b=Path(b).resolve()
out=b/'redirect'
def block(s):
    with open('../forget/cuts.txt','rb') as f:
        p=subprocess.run([b/'q3redirect',str(s),str(s+4)],stdin=f,capture_output=True)
    if p.returncode:raise RuntimeError(p.stderr[-600:].decode())
    assert p.stdout.count(b'\n')==p.stderr.count(b'\n')==576*4
    return p.stdout,p.stderr
cols='seed,d,mix,env,arm,k,'
paths=[out/(tag+x+'.csv') for x in ['','-check']]
with ThreadPoolExecutor(max_workers=8) as tp,paths[0].open('wb') as f,paths[1].open('wb') as g:
    f.write((cols+'pre,sep0,graph,sep,ok,pair,seen,a,b,c,d0,acc,sa,sb,sc,sd,ea,eb,ec,ed,ms,me,j,margin,reach,distinct,stable,up,down,sharedC,sharedX,privateMax,localErr,oldP,peak,pastRate\n').encode())
    g.write((cols+'valid,good,held,cleanM,cleanI,cleanC,cleanX,noAlias,eligible,safe,flipP,kept,dropB,dropD\n').encode())
    for x,y in tp.map(block,range(first,first+n,4)):f.write(x);g.write(y)
for p in paths:print(sha256(p.read_bytes()).hexdigest(),p.name)
