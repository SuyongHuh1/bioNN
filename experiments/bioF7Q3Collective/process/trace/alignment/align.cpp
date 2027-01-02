#include "diagnose.hpp"
namespace alignlab {
struct Copy {
    Snapshot ref;
    Synapse link;
};
int step(Model&m,int g,Synapse&l,const Pulse&v,int y,int k,const Times&u){
    auto old=mu(m.h[g]);int p=bits(v.j,old);
    bool confident=margin(v.j,old);
    formed::write(m,g,l,OFF,v,y);
    int allowed=0;
    if(l.modeID==Known){
        auto shadow=l;
        shadow.scan(p,y,[&](Pair x){if(coincides(u,k,x))allowed|=1<<x.q;});
    }
    return l.learn(p,y,confident,allowed);
}
void trial(const Task&t,Mix mix,Layout cfg,int gap,const World&env,const Physical&d,
           const vector<VisitRecord>&log,Model&m,Variant code,bool noise){
    int g=t.g[CHANGE];
    auto&seq=noise?env.nulls:env.env.state;
    timing::Row out;
    int near=0,far=0,any=0,links=0,writes=0;
    for(int inv:{0,1}){
        map<Indices,Copy> states;
        Indices ix{0,1,2};
        do{
            m.h[g]=d.clear;Synapse l(code);auto role=invert(ix);
            for(int k=0;k<N;k++){
                int j=env.env.x[k],state=k<H?(seq[k]^(inv?7:0)):7;
                assert(mu(m.h[g])==log[k].u);
                int y=symbol(t,state,role[j]);
                int added=step(m,g,l,d.past[k],y,k,env.tau);
                if(k<H)writes+=added;
            }
            int n=0;for(auto x:l.w)n+=x>0;
            any+=n>0;links+=n;
            if(noise)continue;
            auto v=probe(d.in,mu(m.h[g]),EQUAL,l);
            bool ready=d.ctrl;
            for(auto&vi:v)ready&=succeeds(m,t,vi,t.out[0]);
            int a=ix[0],b=ix[1],c=ix[2];
            if(nPulse(v)==3){
                near+=l.open(v[a].p,v[b].p)+l.open(v[b].p,v[c].p);
                far+=l.open(v[a].p,v[c].p);
            }
            bool graph=topology({v[a],v[b],v[c]},l)==3;
            states.emplace(ix,Copy{{m.h[g],l,v,ready,graph},l});
        }while(next_permutation(ix.begin(),ix.end()));
        for(auto& [ids,z]:states){
            auto&x=z.ref;int b=ids[1];
            auto alt=ids;swap(alt[1],alt[2]);
            out.pre+=x.ready;out.sep+=nPulse(x.v)==3;out.graph+=x.graph;
            out.sw+=switched(x,states.at(alt).ref,ids[0],b,ids[2]);
            for(int src=0;src<3;src++){
                m.h[g]=x.h;auto l=z.link;
                for(int i=0;i<24;i++){
                    step(m,g,l,d.edit[src][i],t.out[3],N+i,env.tau);
                    if(!i)first(m.h[g],x.v[src].f,t.out[3]);
                    if(i!=5&&i!=23)continue;
                    int n=i==23;
                    auto v=probe(d.checks[src][n],mu(m.h[g]),EQUAL,l);
                    bool ok=correct(m,t,v,src,b,x.ready&&d.valid[src][n]);
                    if(n){out.final+=ok;continue;}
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
    prefix(t,mix,cfg,gap);cout<<','<<modes[code]<<','<<noise<<','<<d.ctrl;
    for(int q:{out.pre,out.sep,out.graph,out.sw,out.ok,out.after,out.final,out.own,out.peer,
               out.spill,out.keep,near,far,any,links,writes})cout<<','<<q;
    cout<<'\n';
}
void study(const Task&t,Mix mix,const Run&base,bool diagnostics){
    bool focus=mix==noBB&&t.L==0;
    for(int gap:{-1,4,-2}){
        if(!focus&&gap!=-1)continue;
        vector<VisitRecord> hold[2];
        for(int i=0;i<((focus&&gap==-1)?8:4);i++){
            auto c=tests[i];World e(t,mix,c,gap);
            auto r=base;Physical d(r,t,mix,e.env);
            auto log=readOnly(d);
            if(i<2)hold[i]=log;else if(i<4)sameInputs(hold[i-2],log);
            if(diagnostics){diagnose(t,mix,c,gap,e,log);continue;}
            for(Variant k:{Tag0,Phase,Charge,Third,Known,Disabled}){
                if(!focus&&k>Charge)continue;
                trial(t,mix,c,gap,e,d,log,r.m,k,false);
                if(focus&&i<4&&gap==-1&&k!=Disabled)
                    trial(t,mix,c,gap,e,d,log,r.m,k,true);
            }
        }
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    bool diagnostics=getenv("Q3_DIAG")!=nullptr;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);auto init=t;init.out[1]=t.out[0];auto origin=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})
            alignlab::study(t,mix,origin,diagnostics);
    }
}
