from pathlib import Path
import sys
s=Path('../bioF7L18/noteacher/run.cpp').read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
p=Path('diagnose.inc').read_text()
if sys.argv[1]=='probe':
    k='if(fr){z.sig(1,1,z.up,z.dn);'
    edit(k,k+'if(seen>=1024){int step=0;\n#define FIXED\n'+p+'}')
else:
    exec(Path('../bioF7L18E/budget.py').read_text())
    edit('int step=0,hit=', 'int origin[16]={};int step=0,hit=')
    edit('put(0,-1);if(any)', 'if(got)'+p+'put(0,-1);if(any)')
    key='z.bump(p.q,p.o);W++;if(W==4)'
    edit(key,r'''printf("keep,%d,%.3f,%d,%d,%d,%d\n",seed,PG,PRT,origin[&p-pv.data()],p.q,step);'''+key)
print(s)
