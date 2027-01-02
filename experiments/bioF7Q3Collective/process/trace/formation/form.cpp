#include "circuit.hpp"
using namespace formed;
namespace test {
struct Snapshot{
    Head h;
    Local l;
    Paths v;
    bool ready,graph;
};
struct Counter{
    int sep=0,pre=0,top=0,ok=0,own=0,peer=0,spill=0,keep=0,stay=0;
};
constexpr int checkpoints[]={1,6,24};
struct Time{
    int cases=0,hits=0,ab[26]{},ba[26]{},aa[26]{};
    void add(int src,int obs,int pred){
        cases++;hits+=obs==pred;(src==0?ab:src==1?ba:aa)[obs]++;
    }
};
// Offline prediction, never passed to write().
int predicted(const Inputs&in,J u,int src){
    for(int k=1;k<=24;k++){
        int used=0;
        double decay=pow(31./32,k);
        for(auto&x:in){
            int id=0;
            for(int a:{0,1}){
                double r=in[src].j[a];
                if(x.j[a]>r+(double(u[a])-r)*decay)id|=1<<a;
            }
            if(used&(1<<id))return k;
            used|=1<<id;
        }
    }
    return 25;
}
bool correct(Model&m,const Task&t,const Paths&v,int src,int center,bool ctrl){
    bool ok=ctrl;
    for(int i=0;i<3;i++){
        bool move=i==src||src==center||i==center;
        ok&=succeeds(m,t,v[i],t.out[move?3:0]);
    }
    return ok;
}
void first(Head h,const State&f,int fresh){
    unpack(h);
    assert(h.b[fresh]==1.f/32);
    for(int d=0;d<DIM;d++)assert(h.R[fresh][d]==f[d]/32);
}
struct Witness{
    int redirected=0,verified=0,donor=0,recipient=0;
};
bool matched(const Paths&v,int i,int j){
    if(nPulse(v)!=3)return false;
    for(int d=0;d<48;d++){
        bool want=d/12==v[i].p||(d/12==v[j].p&&d%12<8);
        if((v[i].f[d]!=0)!=want)return false;
    }
    return true;
}
bool switched(const Snapshot&x,const Snapshot&y,int src,int dest,int alt){
    assert(mu(x.h)==mu(y.h));
    for(int i=0;i<3;i++)assert(x.v[i].p==y.v[i].p);
    int dif=0;
    for(int d=0;d<48;d++)dif+=x.v[src].f[d]!=y.v[src].f[d];
    return matched(x.v,src,dest)&&matched(y.v,src,alt)&&dif==16;
}
void run(const Task&t,Arm a){
    int g=t.g[CHANGE],fresh=t.out[3],old=t.out[0];
    bool ctrl;
    mixedLeak=a!=SINGLE;
    Tap observer{g,a==EQUAL};
    if(a!=COLD&&a!=BANK&&a!=ZERO)tap=&observer;
    Run r=start(t,false,ctrl);
    if(tap)assert(observer.calls==1920);
    tap=nullptr;
    auto&m=r.m;
    auto base=m;
    auto in=capture(m,t,a);
    auto empty=m.h[g];
    auto frames=timeline(t.seed,itinerary(t.seed,true),3);
    Counter row[3]{};
    Time clock{};
    Witness witness{};
    double identity=0;
    for(int b:{0,1}){
        double l=mixedLeak?(b?.75:.25):.5;
        identity=max(identity,abs(double(in[1].j[b])-in[2].j[b]-l*(double(in[0].j[b])-in[2].j[b])));
    }
    for(int inv:{0,1}){
        map<Indices,Snapshot> states;
        Indices ix{0,1,2};
        do{
            m.h[g]=empty;
            Local l(a==LATE?DELAY:ADAPT);
            auto role=invert(ix);
            for(int k=0;k<int(frames.size());k++){
                int state=k<513?(frames[k].state^(inv?7:0)):7;
                for(int j:frames[k].order)
                    write(m,g,l,a,in[j],symbol(t,state,role[j]));
            }
            auto v=probe(in,mu(m.h[g]),a,l);
            auto h=m.h[g];unpack(h);
            assert(h.R[fresh]==State{}&&h.b[fresh]==0);
            bool pre=true;
            for(auto vi:v)pre&=succeeds(m,t,vi,old);
            bool graph=topology({v[ix[0]],v[ix[1]],v[ix[2]]},l)==3;
            states.emplace(ix,Snapshot{m.h[g],l,v,pre,graph});
        }while(next_permutation(ix.begin(),ix.end()));
        for(auto&[ids,x]:states){
            auto alt=ids;swap(alt[1],alt[2]);
            const auto&y=states.at(alt);
            int s=ids[0],b=ids[1],c=ids[2];
            // Both worlds train source s with exactly the same symbols.
            assert(invert(ids)[s]==0&&invert(alt)[s]==0);
            bool sw=switched(x,y,s,b,c);
            witness.redirected+=sw;
            // Counterfactual transplant: keep G, last, rate, trace and means.
            auto trans=x.l;trans.w=y.l.w;
            m.h[g]=x.h;
            for(int k=1;k<=6;k++)write(m,g,trans,a,in[s],fresh);
            auto tv=probe(in,mu(m.h[g]),a,trans);
            witness.donor+=correct(m,t,tv,s,c,ctrl&&x.ready);
            witness.recipient+=correct(m,t,tv,s,b,ctrl&&x.ready);
            for(int src=0;src<3;src++){
                m.h[g]=x.h;
                auto l=x.l;
                bool sep=nPulse(x.v)==3;
                int cross=25;
                for(int k=1,idx=0;k<=24;k++){
                    write(m,g,l,a,in[src],fresh);
                    if(k==1){
                        first(m.h[g],x.v[src].f,fresh);
                        if(src==s)witness.verified++;
                    }
                    auto now=probe(in,mu(m.h[g]),a,l);
                    if(cross==25&&nPulse(now)<3)cross=k;
                    if(k!=checkpoints[idx])continue;
                    auto&u=row[idx++];
                    u.pre+=x.ready;u.top+=x.graph;u.sep+=sep;
                    u.stay+=nPulse(now)==3;
                    bool ok=ctrl&&x.ready;
                    for(int j=0;j<3;j++){
                        bool hit=succeeds(m,t,now[j],fresh),keep=succeeds(m,t,now[j],old);
                        bool move=src==j||src==b||j==b;
                        ok&=move?hit:keep;
                        if(src==j)u.own+=hit;
                        else if(src!=b){
                            if(j==b)u.peer+=hit;
                            else{u.spill+=hit;u.keep+=keep;}
                        }
                    }
                    u.ok+=ok;
                }
                if(a==LIVE&&sep)clock.add(src,cross,predicted(in,mu(x.h),src));
            }
        }
    }
    same(m,base,g);
    auto bin=[&](int* v,int x,int y){return accumulate(v+x,v+y+1,0);};
    for(int i=0;i<3;i++){
        auto&u=row[i];
        cout<<t.seed<<','<<t.L<<','<<formed::names[a]<<','<<checkpoints[i]<<','<<ctrl;
        for(int n:{u.pre,u.sep,u.top,witness.redirected,witness.verified,u.own,u.peer,u.spill,u.keep,u.ok,u.stay,witness.donor,witness.recipient,
                clock.cases,clock.hits,bin(clock.ab,1,24),bin(clock.ba,1,24),bin(clock.aa,1,24)})cout<<','<<n;
        for(int k=14;k<=19;k++)cout<<','<<clock.aa[k]+clock.ab[k];
        cout<<','<<identity<<','<<abs(in[0].j[0]-in[2].j[0])<<','<<abs(in[0].j[1]-in[2].j[1])<<'\n';
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1})
        for(auto a:{LIVE,ZERO,BANK,EQUAL,SINGLE,COLD,FROZEN,OFF,LATE})test::run(Task(s,d),a);
}
