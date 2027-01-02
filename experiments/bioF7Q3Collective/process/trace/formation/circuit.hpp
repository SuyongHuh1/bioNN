#pragma once
#include "mask.hpp"
namespace formed {
using namespace widths;
using J=array<float,2>;
enum Arm{LIVE,ZERO,BANK,EQUAL,SINGLE,COLD,FROZEN,OFF,LATE};
constexpr const char* names[]={"live","zero","bank","equal","single","cold","frozen","off","lag"};
constexpr Mask mask{12,8};

// The two accumulators below are the only new functional states.
// In packed form they occupy two exact duplicates in the G head.
J unpack(Head&h){
    J u{};
    for(int a:{0,1}){
        u[a]=h.R[a][11];
        h.R[a][11]=h.R[a][10];
    }
    return u;
}
void pack(Head&h,J u){
    for(int a:{0,1}){
        assert(h.R[a][10]==h.R[a][11]);
        h.R[a][11]=u[a];
    }
}
J mu(const Head&h){return {h.R[0][11],h.R[1][11]};}
J current(const State&f,bool uniform){
    J q{};
    for(int d=0;d<DIM;d++)q[d/4%2]+=f[d]*(uniform?1.f:1.f/(1<<(d%4)));
    for(auto&x:q)x/=32;
    return q;
}
void adapt(J&u,J j){
    for(int a:{0,1})u[a]+=(j[a]-u[a])/32;
}
int bits(J j,J u){return int(j[0]>u[0])+2*int(j[1]>u[1]);}
struct Pulse{Visit v;J j;int bankID;};
using Inputs=array<Pulse,3>;
// Instrument the original F stream without passing the target, visit index,
// permutation, or path label. The observer is disconnected before G starts.
struct Tap{
    int g;
    bool uniform;
    int calls=0;
    void sample(Model&m,int x,const State&z){
        auto&h=m.h[g];
        auto u=unpack(h);adapt(u,current(feature(m,x,z),uniform));pack(h,u);
        calls++;
    }
};
inline Tap* tap=nullptr;
Inputs capture(Model&m,const Task&t,Arm a){
    Inputs in{};
    for(int i=0;i<3;i++){
        auto f=before(m,t,i).f;
        bool tie=false;
        in[i]={arrive(m,t,i),current(f,a==EQUAL),bank(f,tie)};
        in[i].v.p=-1; // no F answer available to route G
    }
    return in;
}
int route(const Pulse&v,J u,Arm a){
    return a==BANK?v.bankID:bits(v.j,u);
}
Paths probe(const Inputs&in,J u,Arm a,const Local&l){
    Paths v{};
    for(int i=0;i<3;i++){
        v[i]=in[i].v;
        v[i].p=route(in[i],u,a);
        v[i].f=mask(v[i].p,l);
    }
    return v;
}
void write(Model&m,int g,Local&l,Arm a,const Pulse&v,int y){
    auto&h=m.h[g];
    auto u=unpack(h);
    int p=route(v,u,a);
    auto z=v.v.a.z;
    auto f=mask(p,l);
    assert(!branchInput);
    branchInput=f.data();
    m.step(v.v.a.x,g,z,y);
    branchInput=nullptr;
    if(a!=OFF)l.event(p,y);
    if(a!=ZERO&&a!=BANK&&a!=FROZEN)adapt(u,v.j);
    pack(h,u);
}
bool succeeds(Model&m,const Task&t,const Visit&v,int want){
    int g=t.g[CHANGE];
    auto u=unpack(m.h[g]);
    Local plain(ADAPT);plain.mode=PLAIN;
    bool ok=full(m,t,v,plain,want);
    pack(m.h[g],u);
    return ok;
}
}
void seenF(Model&m,int x,const State&z){
    if(formed::tap)formed::tap->sample(m,x,z);
}
