#pragma once
#include "schedule.hpp"
namespace coupling {
using namespace timing;
enum Kind{Base,PulseGate,Tag,Erase,Adjacent,Invert,Wide};
constexpr const char* versions[]={"adapt","pulse","tag","off","adj","invert","wide"};
// For each selected input, one private positive contact per output has
// feature +7/8. Indices 0..7 can also be driven by other inputs, 8 cannot.
// Read the write at that terminal on the currently stimulated output line.
// Only bookkeeping for the independent experimenter, never read by learn().
struct Log{
    int passes=0,tries=0,updates=0;
    double absWrite=0;
};
struct Mark{
    int age=7,span=7;
    bool bit=false;
};
struct Link:Local{
    Mark r[4];
    Kind kind;
    explicit Link(Kind k):Local(ADAPT),kind(k){}
    static float score(int L,int e,int M,int f){
        constexpr float t=1.f/16;
        if(L>=3&&M>=3)return 4*e*f-(1+t)*(e+f);
        if(L<3&&M<3)return 0;
        if(M<3)swap(e,f);
        return 2*e*(2*f-1-t);
    }
    void learn(int p,int y,float delta,Log& log){
        bool gate=delta>=7.f/1024;
        log.passes+=gate; log.absWrite+=abs(delta);
        if(kind==Base){Local::event(p,y);return;}
        for(auto& w0:w)w0*=2047.f/2048;
        for(auto& m:r)m.age=min(7,m.age+1);
        int L=r[p].age;
        bool changed=y!=last[p];
        if(kind!=Erase&&L<7)for(int q=0;q<4;q++)if(p!=q){
            auto m=r[q];
            if(m.span>=7||m.age>(kind==Adjacent?1:2))continue;
            if(kind!=Wide&&abs(L-m.age-m.span)>2)continue;
            if(L<3&&m.span<3)continue;
            log.tries++;
            if(kind!=Tag&&!gate)continue;
            float v=score(L,changed,m.span,m.bit^(kind==Invert));
            w[edge(p,q)]+=v;
            log.updates+=v!=0;
        }
        r[p]={0,L,changed};
        last[p]=y;
    }
};
void apply(Model&m,int g,Link&l,const Pulse&z,int y,Log& log,bool oracle){
    auto& h=m.h[g];
    int p=oracle?z.bankID:bits(z.j,mu(h));
    int d=12*p+8;
    float before=h.R[y][d];
    // OFF performs exactly the old G write, then updates the means.
    // BANK would call Local::event. In the diagnostic make the G write
    // explicitly, with p fixed by the evaluator and no learner side channel.
    if(!oracle)formed::write(m,g,l,OFF,z,y);
    else{
        auto u=unpack(h);
        auto f=mask(p,l);auto state=z.v.a.z;
        assert(!branchInput);branchInput=f.data();
        m.step(z.v.a.x,g,state,y);
        branchInput=nullptr;pack(h,u);
    }
    l.learn(p,y,h.R[y][d]-before,log);
}
}

