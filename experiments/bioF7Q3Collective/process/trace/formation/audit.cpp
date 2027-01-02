#include "testtools.hpp"
namespace audit{
using namespace test;
enum Mix{noBB,noAA,noBA,noAB,iid};
constexpr const char* label[]={"noBB","noAA","noBA","noAB","iid"};
constexpr Indices kinds[]={{0,1,2},{0,1,3},{0,2,3},{1,2,3},{0,1,2}};
Arrived prefix3(Model&m,const Task&t,int path){
    if(path<2)return pass(m,t,path,false);
    Arrived a{t.sym[0],{},true};
    for(int k=0;k<int(t.moves[0].size());k++){
        int op=k<2?(path==2?int(SET_A):int(SET_B)):t.moves[0][k];
        int y=m.step(a.x,t.g[op],a.z);
        a.ok&=y==t.rule[op][a.x];a.x=y;
    }
    return a;
}
// Same additional F training as control3, with the environment generating
// the stated prefixes. No path or omitted symbol enters the local rule.
Inputs study3(Run&r,const Task&t,Mix mix,bool&ctrl){
    auto&m=r.m;int g=t.g[FORK];
    Arrived arrivals[3];
    for(int j=0;j<3;j++)arrivals[j]=prefix3(m,t,kinds[mix][j]);
    Tap monitor{t.g[CHANGE],true};
    mt19937 gen(t.seed+909001);
    Indices order{0,1,2};
    for(int j=0;j<640;j++){
        if(mix==iid)for(int&k:order)k=uniform_int_distribution<int>(0,2)(gen);
        else shuffle(order.begin(),order.end(),gen);
        for(int i:order){
            auto a=arrivals[i];
            monitor.sample(m,a.x,a.z);
            r.teach(a.x,g,t.out[0],a.z);
        }
    }
    assert(monitor.calls==1920);
    ctrl=common(m,t);
    Inputs in{};
    for(int i=0;i<3;i++){
        auto a=arrivals[i];
        auto j=current(feature(m,a.x,a.z),true);
        int p=m.step(a.x,g,a.z);
        ctrl&=a.ok&&continuation(m,t,p,a.z,t.out[0]);
        for(int k=0;k<2;k++)m.step(p,t.g[MERGE],a.z);
        in[i]={{a,-1,feature(m,a.x,a.z)},j,-1};
    }
    return in;
}
struct Row{
    int pre=0,sep=0,graph=0,sw=0,hyp=0,ok=0,collision=0,k24=0,reset=0,balanced=0,repeat=0;
    int stable=0,before=0,donor=0,perfect=0,fitted=0;
    double err=0;
};
using All=array<Scores,3>;
All scoresAll(Model&m,int g,const Paths&v){
    auto u=unpack(m.h[g]);All z{};
    for(int j=0;j<3;j++)z[j]=read(m,g,v[j],v[j].f);
    pack(m.h[g],u);return z;
}
int best(const Scores&v){return max_element(v.begin(),v.end())-v.begin();}
void transfer(Model&m,const Task&t,const Inputs&in,const Snapshot&x,const Snapshot&y,
        int src,int neighbor,Row&r){
    int g=t.g[CHANGE],fresh=t.out[3],old=t.out[0];
    m.h[g]=x.h;
    auto l=x.l;l.w=y.l.w;
    auto v=probe(in,mu(x.h),EQUAL,l);
    auto z=scoresAll(m,g,v);
    bool stable=true;
    for(int k=1;k<=6;k++){
        write(m,g,l,EQUAL,in[src],fresh);
        auto after=probe(in,mu(m.h[g]),EQUAL,l);
        for(int j=0;j<3;j++)stable&=v[j].f==after[j].f;
    }
    auto w=probe(in,mu(m.h[g]),EQUAL,l);
    auto post=scoresAll(m,g,w);
    r.donor+=correct(m,t,w,src,neighbor,x.ready);
    r.before+=all_of(z.begin(),z.end(),[&](auto s){return best(s)==old;});
    if(!stable)return;
    r.stable++;
    bool ideal=true,match=true;
    double self=1+dotp(v[src].f,v[src].f);
    for(int j=0;j<3;j++){
        double pair=1+dotp(v[src].f,v[j].f),gain=(1-pow(1-self/32,6))*pair/self;
        Scores pred{},control{};
        for(int c=0;c<4;c++){
            double p=z[j][c]+gain*(double(c==fresh)-z[src][c]);
            r.err=max(r.err,abs(p-post[j][c]));pred[c]=p;
            control[c]=float(c==old)+gain*(double(c==fresh)-double(c==old));
        }
        match&=best(pred)==best(post[j]);
        ideal&=best(control)==((j==src||j==neighbor)?fresh:old);
    }
    r.fitted+=match;r.perfect+=ideal;
}
bool pairOnly(const Paths&v,int i,int j){return v[i].p==v[j].p&&nPulse(v)==2;}
bool evaluate(Model&m,const Task&t,const Inputs&in,Local&l,int src,int center,bool ready){
    return correct(m,t,probe(in,mu(m.h[t.g[CHANGE]]),EQUAL,l),src,center,ready);
}
void rescue(Model&m,const Task&t,const Inputs&in,const Snapshot&x,Local&l,int src,int center,
           bool ready,Row&r){
    int g=t.g[CHANGE];
    for(int j=6;j<24;j++)write(m,g,l,EQUAL,in[src],t.out[3]);
    auto&h=m.h[g];auto v=probe(in,mu(h),EQUAL,l);
    r.k24+=correct(m,t,v,src,center,ready);
    r.collision+=src==0?pairOnly(v,1,2):src==2?pairOnly(v,0,1):nPulse(v)==3;
    const Head kept=h;
    for(int mode=0;mode<3;mode++){
        h=kept;
        auto u=unpack(h);
        if(mode==0)u=mu(x.h);
        else{
            mt19937 gen(t.seed+96137);
            Indices order{0,1,2};
            for(int s=0;s<32;s++){
                shuffle(order.begin(),order.end(),gen);
                for(int i:order)adapt(u,in[mode==1?i:src].j);
            }
        }
        pack(h,u);
        int pass=evaluate(m,t,in,l,src,center,ready);
        if(mode==0)r.reset+=pass;
        if(mode==1)r.balanced+=pass;
        if(mode==2)r.repeat+=pass;
        auto copy=kept;unpack(copy);unpack(h);
        assert(h.R==copy.R&&h.b==copy.b);
    }
    h=kept;
}
void run(const Task&t,Mix mix){
    int g=t.g[CHANGE],fresh=t.out[3],old=t.out[0];
    Task init=t;init.out[1]=old;
    auto run=initial(init);
    auto&m=run.m;bool ctrl;
    auto in=study3(run,t,mix,ctrl);
    auto empty=m.h[g];auto saved=m;
    assert(m.base.ask(t.target,g)==t.out[2]);
    auto frames=timeline(t.seed,itinerary(t.seed,true),3);
    Row r;
    for(int inv:{0,1}){
        map<Indices,Snapshot> states;
        Indices ix{0,1,2};
        do{
            m.h[g]=empty;Local l(ADAPT);
            auto role=invert(ix);
            for(int k=0;k<int(frames.size());k++){
                int state=k<513?(frames[k].state^(inv?7:0)):7;
                for(int j:frames[k].order)
                    write(m,g,l,EQUAL,in[j],symbol(t,state,role[j]));
            }
            auto v=probe(in,mu(m.h[g]),EQUAL,l);
            bool pre=true;
            for(auto vi:v)pre&=succeeds(m,t,vi,old);
            bool graph=topology({v[ix[0]],v[ix[1]],v[ix[2]]},l)==3;
            states.emplace(ix,Snapshot{m.h[g],l,v,pre,graph});
        }while(next_permutation(ix.begin(),ix.end()));
        for(auto&[ids,x]:states){
            auto alt=ids;swap(alt[1],alt[2]);
            const auto&y=states.at(alt);
            int s=ids[0],b=ids[1],c=ids[2];
            r.pre+=x.ready;r.graph+=x.graph;r.sep+=nPulse(x.v)==3;
            r.hyp+=mix==noBA?pairOnly(x.v,0,2):mix==noAB?pairOnly(x.v,0,1):nPulse(x.v)==3;
            r.sw+=switched(x,y,s,b,c);
            if(mix==noBB)transfer(m,t,in,x,y,s,c,r);
            for(int src=0;src<3;src++){
                m.h[g]=x.h;auto l=x.l;
                for(int k=0;k<6;k++){
                    write(m,g,l,EQUAL,in[src],fresh);
                    if(!k)first(m.h[g],x.v[src].f,fresh);
                }
                r.ok+=evaluate(m,t,in,l,src,b,ctrl&&x.ready);
                if(mix==noBB)rescue(m,t,in,x,l,src,b,ctrl&&x.ready,r);
            }
        }
    }
    same(m,saved,g);
    cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<ctrl;
    for(int q:{r.pre,r.sep,r.graph,r.sw,r.hyp,r.ok,r.collision,r.k24,r.reset,r.balanced,r.repeat,
               r.stable,r.before,r.donor,r.perfect,r.fitted})cout<<','<<q;
    cout<<','<<r.err<<'\n';
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1})
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB,audit::iid})audit::run(Task(s,d),mix);
}
