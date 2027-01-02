#pragma once
#include "stream.hpp"
namespace alignlab {
struct Bin {
    int n=0,yes=0,route=0,both=0;
    void add(bool aligned,bool clean){
        ++n;yes+=aligned;route+=clean;both+=aligned&&clean;
    }
    void emit()const{cout<<','<<n<<','<<yes<<','<<route<<','<<both;}
};
constexpr const char* binNames[]={"all","z0","z1","z2","weak","strong","noK","h0","h1"};
void diagnose(const Task&t,Mix mix,Layout c,int gap,const World&env,const vector<VisitRecord>&log){
    Synapse real(Tag0),ideal(Tag0);
    Bin b[9];
    int count=0,pos=0,hit=0,hit2=0,kvalid=0,evidence=0,confirm=0,changes=0;
    auto&x=env.env.x;auto&u=env.tau;
    for(int k=0;k<H;k++){
        auto&d=log[k];int p=d.branch;
        bool strong=margin(d.j,d.u);
        int y=symbol(t,env.env.state[k],x[k]);
        // Match by all four observation positions, not just by path name.
        array<int,3> target{};
        ideal.scan(x[k],y,[&](Pair v){
            count++;
            if(!coincides(u,k,v))return;
            pos++;
            target[v.a]=v.L*10+v.M;
        });
        real.scan(p,y,[&](Pair v){
            int a=k-v.a,i=k-v.L,j=a-v.M;
            bool good=x[k]==x[i]&&x[a]==x[j]&&x[k]!=x[a];
            bool same=coincides(u,k,v);
            b[0].add(same,good);
            b[1+v.estimate.ways].add(same,good);
            b[4+strong].add(same,good);
            bool h=v.third>=0&&real.r[v.third].bit;
            b[v.third<0?6:(h?8:7)].add(same,good);
            if(v.third>=0){
                auto m=real.r[v.third];
                int end=k-m.age,start=end-m.span;
                bool allOk=good&&x[start]==x[end]&&x[end]!=x[k]&&x[end]!=x[a];
                kvalid+=allOk;evidence+=allOk&&h;
                if(allOk&&h){
                    assert(u[end]>u[start]&&min(u[k],u[a])>max(u[i],u[j]));
                    confirm+=same;
                }
                changes+=v.estimate.weight>0&&h;
            }
            if(same&&good&&target[v.a]==10*v.L+v.M){
                ++hit;hit2+=v.estimate.ways==2;
            }
        });
    }
    assert(hit<=pos);
    prefix(t,mix,c,gap);
    for(auto&v:b)v.emit();
    for(int n:{count,pos,hit,hit2,kvalid,evidence,confirm,changes})cout<<','<<n;
    cout<<'\n';
}
}
