#include "design.hpp"
using namespace study;
namespace minimal{
enum Use{SAME,SELF,ZERO,PRIOR,OFF};
const char* name[]={"same","self","zero","prior","off"};
Visit routed(Model&m,int g,Visit v,Use how){
    if(how==SELF||how==ZERO){
        if(how==ZERO)v.a.z={};
        // Plain pre-observation G call. No teacher and no Branch event.
        assert(branchInput==nullptr);
        v.p=m.step(v.a.x,g,v.a.z);
        v.f=feature(m,v.a.x,v.a.z);
    }
    return v;
}
Paths routed(Model&m,int g,Paths v,Use how){
    for(auto& a:v)a=routed(m,g,a,how);
    return v;
}
int writeOne(Model&m,int g,const Visit&v,Local&l,int obs,Use how){
    auto a=routed(m,g,v,how);update(m,g,a,l,obs);
    if(how==OFF)m.h[g].b.fill(0);
    return a.p;
}
double advantage(Model&m,int g,const Visit&v,const Local&l,int y){
    double a=1.e9;
    for(int j=0;j<4;j++)if(j!=y)a=min(a,margin(m,g,v,l,y,j));
    return a;
}
void probeAll(Model&m,const Task&t,const Paths&v,Local l,Use how,bool ctrl,
              Indices ix,int reps,int separateSteps,int seen,int writes){
    int g=t.g[CHANGE],old=t.out[0],fresh=t.out[3];
    auto initialRoute=routed(m,g,v,how);int top=topology(initialRoute,l);
    Head studied=m.h[g];Triplet preMargin{};
    bool pre=true;
    for(int i=0;i<3;i++){
        pre&=full(m,t,initialRoute[i],l,old);
        preMargin[i]=margin(m,g,initialRoute[i],l,fresh,old);
    }
    for(int a=0;a<3;a++){
        m.h[g]=studied;
        auto learn=l;
        int c=2-a;
        auto h=l.input(initialRoute[a].p,initialRoute[a].f);
        auto u=l.input(initialRoute[c].p,initialRoute[c].f);
        double ka=(how==OFF?0:1)+dotp(h,h),kc=(how==OFF?0:1)+dotp(h,u);
        bool stable=true;
        for(int k=0;k<=24;k++){
            if(k)writeOne(m,g,v[a],learn,fresh,how);
            auto current=routed(m,g,v,how);
            for(int j=0;j<3;j++)
                stable&=l.input(initialRoute[j].p,initialRoute[j].f)==learn.input(current[j].p,current[j].f);
            if(k>4&&k!=6&&k!=12&&k!=24)continue;
            int hit=0,keep=0,goal=1<<a;
            double worst=1e8,freshWorst=1e8;
            for(int i=0;i<3;i++){
                bool move=i==a||related(true,a,i);
                if(move)goal|=1<<i;
                if(full(m,t,current[i],learn,fresh))hit|=1<<i;
                if(full(m,t,current[i],learn,old))keep|=1<<i;
                freshWorst=min(freshWorst,advantage(m,g,current[i],learn,fresh));
                worst=min(worst,advantage(m,g,current[i],learn,move?fresh:old));
            }
            bool ok=ctrl&&pre&&hit==goal&&keep==(7^goal);
            int afterGraph=topology(current,learn);
            bool eligible=how>=PRIOR&&a!=1&&stable&&top==3&&afterGraph==3;
            double q=(1-pow(1-ka/32,k))*kc/ka;
            double after=margin(m,g,current[c],learn,fresh,old);
            double err=abs(after-preMargin[c]-q*(1-preMargin[a]));
            if(eligible)assert(err<1e-5);
            cout<<t.seed<<','<<t.L<<','<<name[how]<<','<<reps<<','<<ix[0]<<','<<ix[1]<<','<<a
                <<','<<k<<','<<ctrl<<','<<separateSteps<<','<<seen<<','<<nPulse(initialRoute)
                <<','<<top<<','<<afterGraph<<','<<stable<<','<<pre<<','<<hit<<','<<keep<<','<<ok
                <<','<<worst<<','<<eligible<<','<<q<<','<<preMargin[a]<<','<<preMargin[c]
                <<','<<after<<','<<err<<','<<freshWorst<<','<<writes<<'\n';
        }
    }
    m.h[g]=studied;
}
void run(const Task&t,Run r,bool ctrl,bool distinct){
    int g=t.g[CHANGE];auto&m=r.m;auto base=m;
    assert(m.h[g].b==Scores{});
    Paths p{};for(int j=0;j<3;j++)p[j]=arrive(m,t,j);
    auto frames=timeline(t.seed,itinerary(t.seed,true),3);
    mt19937 gen(t.seed+37293);Indices order{0,1,2};
    for(int k=0;k<545+96;k++){
        order={0,1,2};shuffle(order.begin(),order.end(),gen);
        if(k<545)assert(order==frames[k].order);
        else frames.push_back({order,0});
    }
    Indices ix{0,1,2};
    do{
        Paths v{p[ix[0]],p[ix[1]],p[ix[2]]};
        array<array<float,6>,2> ref{};
        for(Use how:{SAME,SELF,ZERO,PRIOR,OFF}){
            if(distinct!=(how>=PRIOR))continue;
            Local l(ADAPT);m.h[g]=base.h[g];int splits=0,seen=0,writes=0;
            for(int k=0;k<int(frames.size());k++){
                auto&fr=frames[k];
                for(int j:fr.order)writes|=1<<writeOne(m,g,v[j],l,symbol(t,fr.state^7,j),how);
                if(k<513){
                    auto rp=routed(m,g,v,how);
                    splits+=(nPulse(rp)==3);
                    for(auto&item:rp)seen|=1<<item.p;
                }
                if(k==544||k==640){
                    int idx=k==640;
                    if(how==PRIOR)ref[idx]=l.w;
                    if(how==OFF)assert(ref[idx]==l.w);
                    probeAll(m,t,v,l,how,ctrl,ix,k-512,splits,__builtin_popcount(seen),__builtin_popcount(writes));
                    if(!distinct)break;
                }
            }
            same(m,base,g);
        }
    }while(next_permutation(ix.begin(),ix.end()));
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();mixedLeak=true;arm='L';
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);
        for(bool distinct:{false,true}){
            bool ctrl;Run r=start(t,distinct,ctrl);
            minimal::run(t,r,ctrl,distinct);
        }
    }
}
