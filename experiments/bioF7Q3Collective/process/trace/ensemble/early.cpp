#include "paths.hpp"
using namespace assay;
void inspect(const Task&t,bool distinct){
    bool ctrl;auto r=start(t,distinct,ctrl);auto&m=r.m;
    auto base=m;Paths pre,e2;
    for(int i=0;i<3;i++){
        pre[i]=before(m,t,i);e2[i]=arrive(m,t,i);
        assert(pre[i].p==e2[i].p&&pre[i].a.x==e2[i].a.x);
    }
    Trace trace(m,t,pre);
    for(string name:{"early","late","erase","tied","bank","prior"}){
        if(distinct!=(name=="prior"))continue;
        Local l(ADAPT);
        bool raw=name=="early"||name=="late"||name=="erase";
        Paths v=(name=="early"||name=="erase")?pre:e2;
        if(raw)l.mode=PLAIN;
        if(name=="erase")for(auto& vi:v){
            vi.a.z={};vi.f=feature(m,vi.a.x,vi.a.z);
        }
        if(name=="bank")for(int i=0;i<3;i++){
            bool tie=false;v[i].p=bank(pre[i].f,tie);
        }
        double wd=delta(m,t.g[CHANGE],v,l,t.out[0]);
        for(bool chain:{false,true}){
            auto frames=timeline(t.seed,itinerary(t.seed,chain),3);
            Totals out[5]{};
            session(m,t,v,l,frames,chain,ctrl,out);
            for(int c=0;c<5;c++){
                cout<<t.seed<<','<<t.L<<','<<name<<','<<chain<<','<<steps[c];
                trace.emit();
                cout<<','<<nPulse(v)<<','<<nPatterns(v,l)<<','<<wd;
                out[c].emit();
            }
        }
        same(m,base,t.g[CHANGE]);
    }
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1})
        for(bool distinct:{false,true})inspect(Task(s,d),distinct);
}
