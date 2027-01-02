#pragma once
#include "../coupled/link.hpp"
namespace alignlab{
using namespace timing;
using coupling::Mark;
enum Variant {Tag0,Phase,Charge,Third,Known,Disabled};
constexpr const char* modes[]={"tag","phase","charge","third","oracle","off"};
struct Match {
    int ways=0,weight=0;
    Match(int L,int a,int M){
        for(int r=1;r<=2;r++)if(r>=a&&L>r){
            int n=(L-r+2)/3;
            if(n==(a+M-r+2)/3){
                ++ways;
                weight+=n==1?2:1;
            }
        }
    }
};
bool margin(J j,J u){
    float x=abs(j[0]-u[0]),y=abs(j[1]-u[1]);
    return 8*min(x,y)>max(x,y);
}
struct Pair {
    int q,L,a,M;
    bool e,f;
    int third=-1;
    Match estimate;
    Pair(int p,int other,bool change,const Mark* r):
        q(other),L(r[p].age),a(r[q].age),M(r[q].span),e(change),f(r[q].bit),estimate(L,a,M){
        int oldest=min(L,a+M);
        for(int k=0;k<4;k++)if(k!=p&&k!=q){
            if(r[k].age>=a&&r[k].age+r[k].span<=oldest&&
               (third<0||r[k].age<r[third].age))third=k;
        }
    }
};
struct Synapse:Local{
    Mark r[4];
    Variant modeID;
    explicit Synapse(Variant k):Local(ADAPT),modeID(k){}
    template<class Visitor>void scan(int p,int y,Visitor visit){
        for(auto& x:r)x.age=min(7,x.age+1);
        int L=r[p].age;bool e=y!=last[p];
        if(L<7)for(int q=0;q<4;q++)if(q!=p){
            auto z=r[q];
            if(z.age>2||z.span>6||max(L,z.span)<3||abs(L-z.age-z.span)>2)continue;
            visit(Pair(p,q,e,r));
        }
        r[p]={0,L,e};last[p]=y;
    }
    // No index, trajectory, true state, output score, role or clock.
    // Only the diagnostic Known variant can be passed an oracle bit mask.
    int learn(int p,int y,bool confident,int oracleMask=0){
        assert(modeID==Known||oracleMask==0);
        for(float& x:w)x*=2047.f/2048;
        int adds=0;
        scan(p,y,[&](Pair v){
            if(modeID==Disabled)return;
            float s=coupling::Link::score(v.L,v.e,v.M,v.f);
            if(modeID==Known){
                if(!(oracleMask&(1<<v.q)))return;
            }else if(modeID!=Tag0){
                if(modeID==Third&&v.third>=0)
                    s=2*r[v.third].bit*((v.e==v.f?1.f:-1.f)-1.f/16);
                s*=v.estimate.weight*.25f;
                if(modeID==Charge&&!confident)s*=.5f;
            }
            w[edge(p,v.q)]+=s;
            adds+=s!=0;
        });
        return adds;
    }
};
}
