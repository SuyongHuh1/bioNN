"""Generate from the L18E separated-stream learner; retain the MD5 path only."""
from pathlib import Path
s=Path('../bioF7L18/noteacher/run.cpp').read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
exec(Path('../bioF7L18E/budget.py').read_text())
# Only diagnostics use history across scene boundaries.
edit('struct Z{','bool stream=false; struct Z{')
edit('memset(yb,0,sizeof(yb[0])*END);','''memset(yb,0,sizeof(yb[0])*END);
 if(stream)for(int t=-3;t<0;t++)for(int i=0;i<N;i++)if(s.x[END+3+t][i])
   for(auto &u:ol[i])if(t+u[1]>=0)yb[t+u[1]][u[0]]+=s.w[u[0]][u[2]];''')
s=s.replace('}nxt=-1;int r=aim(b);','}int r=aim(b);')
start=s.index('mt19937 inputs(seed+13000000)')
body=s[s.index('double gate[16]',start):s.index('if(W==4&&step==hit)for',start)]
body=body.replace('W<4','W<limit').replace('W>=4','W>=limit')
body=body.replace('if(W==4){hit=step;at=pc(mask());}', 'if(W==limit)hit=step;')
body=body.replace('if(seen<=1)', 'if(qu.empty())')
body=body.replace('if(bad&&W<limit)', 'if(bad&&W<limit)')
s=s[:start]+Path('driver.inc').read_text().replace('/*LEARN*/',body)
print(s)
