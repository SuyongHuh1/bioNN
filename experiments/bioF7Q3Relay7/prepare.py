from pathlib import Path
exec(Path('../bioF7Q3Relay6/prepare.py').read_text())
p=Path('build/model.hpp')
s=p.read_text().replace('bool ep=false;', 'bool ep=false;char side=0;')
old='else s.w[j]+=.09667f*er*'
assert s.count(old)==1
s=s.replace(old,'''else if(side){
                float plus=x*(1-s.w[j]),minus=.5f*(1-x)*s.w[j];
                s.w[j]+=.09667f*(side=='L'?er*plus-minus:plus-er*minus);
            }else s.w[j]+=.09667f*er*''')
p.write_text(s)
s=Path('../bioF7Q3Relay6/run.cpp').read_text().replace('c.ep=arm=="QP";','c.ep=arm!="Q";if(arm=="QL"||arm=="QD")c.side=arm[1];')
s=s.replace('#include "../bioF7S1/model.hpp"','#include "build/r.hpp"')
s=s.replace('    for(int gap:{100,60,250}){','''#ifdef RBRANCH
    finish(c,s);
#endif
    for(int gap:{100,60,250}){
        if(arm[0]=='R'&&gap!=100)continue;''')
s=s.replace('Net c(seed','setup(arm,seed);Net c(seed')
Path('main.cpp').write_text(s)
r=Path('../bioF7S1/model.hpp').read_text()
a=r.index('if(learn)for(int i:f){const float er=')
b=r.index('for(int p=0;p<N;p++)',a)
part=r[a:b].replace('const float er=','val[i]=')
r=r[:a]+'if(learn&&!f.empty()){'+part+'} modify(f);}\n  if(learn)for(int i:f){const float er=val[i];'+r[b:]
r=r.replace('if(i==p||','if(!allow(p,i)||i==p||').replace('w[q]*=1-PAY;', 'if(retainPay||allow(i,q))w[q]*=1-PAY;')
Path('build/r.hpp').write_text('#include "../controls.hpp"\n'+r)
