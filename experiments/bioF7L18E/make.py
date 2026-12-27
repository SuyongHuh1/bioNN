from pathlib import Path
import sys
s=Path('../bioF7L18/noteacher/run.cpp').read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
if sys.argv[1]=='probe':
    edit('struct Z{','const int (*reference)[N]=nullptr; bool *protectedTick=nullptr; struct Z{')
    edit('for(int i=0;i<N;i++)if(X[i])for(auto&u:ol[i])','''if(reference&&!protectedTick[t])copy(reference[t+3],reference[t+3]+N,X);
    for(int i=0;i<N;i++)if(X[i])for(auto&u:ol[i])''')
    p=Path('../bioF7L18D/probe.inc').read_text()
    p=p.replace('if(count>16)v.resize(16);','if(count>96)v.resize(96);')
    p=p.replace(' auto eval=',Path('clamp.inc').read_text()+'\n auto eval=')
    p=p.replace('printf("pair,%d,%d,%d,%d,%d\\n",seed,e.first,h.first,dot,C2);','''auto [other,errors,flips]=eval({h,e});
   assert(other==a && errors==E && flips==f);
   auto blocks=[&](Edge first,Edge next){
     auto copy=snapshot;copy.bump(first.first,first.second);
     copy.feel(aim(b));return copy.stir(next.first,next.second);
   };
   printf("pair,%d,%d,%d,%d,%d,%d,%d\\n",seed,e.first,h.first,dot,C2,blocks(e,h),blocks(h,e));''')
    k='if(fr){z.sig(1,1,z.up,z.dn);'
    edit(k,k+p)
else:
    exec(Path('budget.py').read_text())
print(s)
