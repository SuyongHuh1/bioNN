#pragma once
#include "device.hpp"
namespace alignlab {
constexpr int H=513*3;
struct Layout { const char* name; Law law; bool jumps; };
constexpr Layout tests[]={
    {"grid",IDLE,false},{"iid",IID,false},{"clock",IDLE,true},{"both",IID,true},
    {"shuffled",IDLE,false},{"skew",SKEW,false},{"burst",BURST,false},{"mix",MIX,false}
};
using Times=array<int,N+24>;
struct World{
    Plan env;
    Times tau{};
    vector<int> nulls;
    World(const Task&t,Mix mix,Layout c,int gap):
        env(t,mix,Config{c.name,c.law,gap}),nulls(N,7){
        auto frames=timeline(t.seed,itinerary(t.seed,true),3);
        mt19937 tm(t.seed+372133),fair(t.seed+757901);
        int alt[513]{};
        for(int i=1;i<=512;i++)alt[i]=alt[i-1]^(fair()%8);
        for(int i=0;i<(N+24)/3;i++){
            int h=i;
            if(c.jumps&&i<513&&i%2)h=i-1+2*int(tm()%2);
            for(int j=0;j<3;j++){
                int k=i*3+j;tau[k]=h;
                if(k<H){
                    if(string(c.name)!="both")assert(env.state[k]==frames[h].state);
                    env.state[k]=frames[h].state;nulls[k]=alt[h];
                }
            }
        }
        if(string(c.name)=="shuffled"){
            mt19937 gen(t.seed+837214);
            shuffle(env.x.begin(),env.x.begin()+H,gen);
            shuffle(env.x.begin()+H,env.x.end(),gen);
        }
    }
};
bool coincides(const Times& h,int k,Pair v){
    return h[k]==h[k-v.a]&&h[k-v.L]==h[k-v.a-v.M]&&h[k]>h[k-v.L];
}
struct Physical{
    bool ctrl;
    Head clear;
    vector<Pulse> past;
    Inputs in;
    Pulse edit[3][24];
    Inputs checks[3][2];
    bool valid[3][2]{};
    Physical(Run&r,const Task&t,Mix mix,const Plan& env){
        auto&m=r.m;int g=t.g[CHANGE];Tap tap0{g,true};
        State carry{};
        for(int i=0;i<FN;i++){
            auto a=path(m,t,kinds[mix][env.f[i]],carry,env.gaps[i]);
            tap0.sample(m,a.x,a.z);
            r.teach(a.x,t.g[FORK],t.out[0],a.z);carry=a.z;
        }
        clear=m.h[g];ctrl=common(m,t);
        past.reserve(N);
        for(int k=0;k<N;k++){
            auto v=arrive3(m,t,kinds[mix][env.x[k]],carry,env.gaps[FN+k],ctrl);
            carry=afterG(m,v);
            if(k%101==0){
                auto z=v.v.a.z;auto u=unpack(m.h[g]);
                m.step(v.v.a.x,g,z);pack(m.h[g],u);assert(carry==z);
            }
            past.push_back(v);
        }
        in=at(m,t,mix,carry,env.gaps[FN+N],ctrl);
        for(int j=0;j<3;j++){
            auto z=carry;bool ok=ctrl;
            for(int i=0;i<24;i++){
                auto v=arrive3(m,t,kinds[mix][j],z,env.gaps[FN+N+i],ok);
                if(i==0)assert(v.j==in[j].j);
                edit[j][i]=v;z=afterG(m,v);
                if(i==5||i==23){
                    int b=i==23;valid[j][b]=ok;
                    checks[j][b]=at(m,t,mix,z,env.gaps[FN+N+i+1],valid[j][b]);
                }
            }
        }
    }
};
// Paired grid/clock and iid/both actually replay both physical streams.
struct VisitRecord{
    State z; J j,u;
    int branch;
};
vector<VisitRecord> readOnly(const Physical& a){
    vector<VisitRecord> log;log.reserve(N);
    auto u=mu(a.clear);
    for(auto&v:a.past){
        log.push_back({v.v.a.z,v.j,u,bits(v.j,u)});
        adapt(u,v.j);
    }
    return log;
}
void sameInputs(const vector<VisitRecord>&a,const vector<VisitRecord>&b){
    for(int k=0;k<N;k++)
        assert(a[k].z==b[k].z&&a[k].j==b[k].j&&a[k].u==b[k].u&&a[k].branch==b[k].branch);
}
void prefix(const Task&t,Mix mix,Layout c,int gap){
    cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<c.name<<','<<gap;
}
}
