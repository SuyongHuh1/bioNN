#include "link.hpp"
namespace coupling{
constexpr int endHist=513*3;
constexpr Config cases[]={{"grid",IDLE},{"iid",IID},{"shuffled",IDLE},{"burst",BURST},
                         {"skew",SKEW},{"mix",MIX},{"clock",IDLE}};
struct Copy{
    Snapshot ref;
    Link links;
};
void measure(const Task&t,Mix mix,const char*env,const Plan& e,Run&r,Inputs in,
             bool ctrl,Kind kind,bool provided,bool nullTest){
    Model&m=r.m;int g=t.g[CHANGE];
    Head clear=m.h[g];
    if(provided)for(int j=0;j<3;j++)in[j].bankID=j;
    auto view=[&](const Link&l){return probe(in,mu(m.h[g]),provided?BANK:EQUAL,l);};
    timing::Row out;Log hist,ignored;
    int near=0,far=0,any=0,links=0;
    for(int inv:{0,1}){
        map<Indices,Copy> memo;
        Indices ix{0,1,2};
        do{
            m.h[g]=clear;Link l(kind);
            auto role=invert(ix);
            for(int k=0;k<N;k++){
                int j=e.x[k],state=k<endHist?(e.state[k]^(inv?7:0)):7;
                apply(m,g,l,in[j],symbol(t,state,role[j]),k<endHist?hist:ignored,provided);
            }
            auto v=view(l);
            int n=0;
            for(int q=0;q<6;q++)n+=l.w[q]>0;
            links+=n;any+=n>0;
            if(nullTest)continue;
            bool ready=ctrl;
            for(auto& vi:v)ready&=succeeds(m,t,vi,t.out[0]);
            int a=ix[0],b=ix[1],c=ix[2];
            if(nPulse(v)==3){
                near+=l.open(v[a].p,v[b].p)+l.open(v[b].p,v[c].p);
                far+=l.open(v[a].p,v[c].p);
            }
            bool graph=topology({v[a],v[b],v[c]},l)==3;
            memo.emplace(ix,Copy{{m.h[g],l,v,ready,graph},l});
        }while(next_permutation(ix.begin(),ix.end()));
        for(auto&[ix,full]:memo){
            auto&x=full.ref;auto alt=ix;swap(alt[1],alt[2]);int b=ix[1];
            out.pre+=x.ready;out.sep+=nPulse(x.v)==3;out.graph+=x.graph;
            out.sw+=switched(x,memo.at(alt).ref,ix[0],b,ix[2]);
            for(int src=0;src<3;src++){
                m.h[g]=x.h;Link l=full.links;
                for(int k=1;k<=24;k++){
                    apply(m,g,l,in[src],t.out[3],ignored,provided);
                    if(k==1)first(m.h[g],x.v[src].f,t.out[3]);
                    if(k!=6&&k!=24)continue;
                    auto v=view(l);
                    bool ok=correct(m,t,v,src,b,x.ready);
                    if(k==24){out.final+=ok;continue;}
                    out.ok+=ok;out.after+=nPulse(v)==3;
                    out.own+=succeeds(m,t,v[src],t.out[3]);
                    if(src!=b){
                        out.peer+=succeeds(m,t,v[b],t.out[3]);
                        out.spill+=succeeds(m,t,v[3-src-b],t.out[3]);
                        out.keep+=succeeds(m,t,v[3-src-b],t.out[0]);
                    }
                }
            }
        }
    }
    m.h[g]=clear;
    cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<env<<','<<versions[kind]<<','<<provided<<','<<nullTest<<','<<ctrl;
    for(int val:{out.pre,out.sep,out.graph,out.sw,out.ok,out.after,out.final,out.own,out.peer,out.spill,out.keep,
                 near,far,any,links,hist.passes,hist.tries,hist.updates})cout<<','<<val;
    cout<<','<<hist.absWrite<<'\n';
}
void experiment(const Task&t,Mix mix,const Run&origin,Config c){
    Plan e(t,mix,c);
    if(string(c.name)=="shuffled"){
        mt19937 gen(t.seed+837214);
        shuffle(e.x.begin(),e.x.begin()+endHist,gen);
        shuffle(e.x.begin()+endHist,e.x.end(),gen);
    }
    auto r=origin;auto&m=r.m;int g=t.g[CHANGE];Tap observer{g,true};
    // Each path starts from zero charge (the inherited reset boundary).
    // Preserve the F schedule exactly. G writes cannot change the prefix.
    for(int j:e.f){
        auto a=path(m,t,kinds[mix][j],{},Lag{-1,0});
        observer.sample(m,a.x,a.z);r.teach(a.x,t.g[FORK],t.out[0],a.z);
    }
    bool ctrl=common(m,t);
    auto in=at(m,t,mix,{},Lag{-1,0},ctrl);
    bool focus=mix==noBB&&t.L==0;
    for(bool given:{false,true}){
        if(given&&!focus)continue;
        for(Kind k:{Base,PulseGate,Tag})measure(t,mix,c.name,e,r,in,ctrl,k,given,false);
    }
    if(focus&&(string(c.name)=="grid"||string(c.name)=="iid")){
        for(Kind k:{Erase,Adjacent,Invert,Wide})measure(t,mix,c.name,e,r,in,ctrl,k,false,false);
        int state=0;mt19937 fair(t.seed+757901);
        for(int i=0;i<513;i++){
            if(i)state^=fair()%8;
            for(int j=0;j<3;j++)e.state[3*i+j]=state;
        }
        for(Kind k:{Base,PulseGate,Tag})measure(t,mix,c.name,e,r,in,ctrl,k,false,true);
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);auto init=t;init.out[1]=t.out[0];
        auto origin=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})
            for(auto c:coupling::cases)coupling::experiment(t,mix,origin,c);
    }
}
