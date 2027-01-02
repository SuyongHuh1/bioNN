"""Build offline matched pulse interventions. No injected bits in pulse or tag."""
import sys
from pathlib import Path
b=Path(sys.argv[1]).resolve()
src=Path('link.hpp').read_text()+'\n'+Path('couple.cpp').read_text().split('\n',1)[1]
def change(a,c):
    global src
    assert src.count(a)==1,a
    src=src.replace(a,c)
change('#pragma once','')
change('Invert,Wide};','Invert,Wide,Shift,Strat,Exact,Single,Unaligned};')
change('"invert","wide"','"invert","wide","shuffle","strat","traceExact","tag1","tagWide"')
change('struct Log{','''struct Recorder{
    vector<int> code,det,inject;
    int i=0;
    void prepare(Kind k,int seed){
        i=0;
        if(k==PulseGate){code.clear();det.clear();return;}
        assert(det.size()==1539*12);
        inject=det;
        if(k!=Shift&&k!=Strat)return;
        mt19937 rng(seed+374958);
        for(int start=0;start<int(det.size());start+=1539){
            vector<int> groups[8];
            for(int j=start;j<start+1539;j++)
                groups[k==Strat?code[j]:code[j]/2].push_back(j);
            for(auto& index:groups){
                auto perm=index;
                shuffle(perm.begin(),perm.end(),rng);
                int count=0;
                for(int j=0;j<int(index.size());j++){
                    inject[index[j]]=det[perm[j]];
                    count+=inject[index[j]]-det[index[j]];
                }
                assert(count==0);
            }
        }
    }
    bool step(Kind k,int id,bool gate){
        if(k==PulseGate){code.push_back(id);det.push_back(gate);}
        else if(k==Exact||k==Shift||k==Strat){
            assert(i<int(code.size())&&id==code[i]);
            if(k==Exact)assert(gate==inject[i]);
            gate=inject[i];
        }
        i++;return gate;
    }
};
Recorder tape;
struct Log{
    bool diagnostic=false;''')
change('log.passes+=gate;', '''if(log.diagnostic)gate=tape.step(kind,p*2+(y!=last[p]),gate);
        log.passes+=gate;''')
change('kind==Adjacent?1:2','(kind==Adjacent||kind==Single)?1:2')
change('kind!=Wide&&abs','kind!=Wide&&kind!=Unaligned&&abs')
change('kind!=Tag&&!gate','kind!=Tag&&kind!=Single&&kind!=Unaligned&&!gate')
change('timing::Row out;Log hist,ignored;', 'timing::Row out;Log hist,ignored;hist.diagnostic=true;tape.prepare(kind,t.seed);')
change("cout<<t.seed", "assert(tape.i==1539*12);cout<<t.seed")
change('Plan e(t,mix,c);','''Plan e(t,mix,c);
    if(string(c.name)=="both")e.state=Plan(t,mix,Config{"clock",IDLE}).state;''')
a=src.index('    bool focus=')
z=src.index('\n}\n}',a)
src=src[:a]+'''    for(Kind k:{PulseGate,Exact,Shift,Strat,Tag,Single,Unaligned,Adjacent,Wide})
        measure(t,mix,c.name,e,r,in,ctrl,k,false,false);'''+src[z:]
change('for(int d:{0,1})','for(int d:{0})')
change('for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})','for(auto mix:{audit::noBB})')
change('for(auto c:coupling::cases)', 'for(auto c:{coupling::cases[0],coupling::cases[1],coupling::cases[6],timing::Config{"both",flow::IID}})')
(b/'timing.cpp').write_text(src)
