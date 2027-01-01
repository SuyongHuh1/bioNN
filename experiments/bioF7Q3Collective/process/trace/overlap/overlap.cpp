#include "design.hpp"
using namespace study;
void assay(const Task&t,Run r,bool ctrl,string mode){
    int g=t.g[CHANGE],old=t.out[0],fresh=t.out[3];
    auto&m=r.m;auto base=m;
    Paths visits{};
    set<State> z;
    bool distinct=mode=="prior"||mode=="lag";
    for(int j=0;j<3;j++){
        visits[j]=arrive(m,t,j);
        z.insert(visits[j].a.z);
        if(ctrl)assert(visits[j].p==t.out[distinct?j:0]);
    }
    for(bool chain:{false,true}){
        int target=chain?3:1;
        auto frames=timeline(t.seed,itinerary(t.seed,chain),3);
        Indices ix{0,1,2};
        do{
            Paths v{visits[ix[0]],visits[ix[1]],visits[ix[2]]};
            Local l(mode=="lag"?DELAY:ADAPT);
            if(mode=="plain")l.mode=PLAIN;
            m.h[g]=base.h[g];
            learnFrames(m,t,l,v,frames);
            Head studied=m.h[g];bool pre=true;
            int graph=topology(v,l),patterns=nPatterns(v,l);
            Triplet initialMargin{};
            for(int i=0;i<3;i++){
                pre&=full(m,t,v[i],l,old);
                initialMargin[i]=margin(m,g,v[i],l,fresh,old);
            }
            if(mode=="same"&&ctrl){
                assert(patterns==1&&nPulse(v)==1);
                for(float w:l.w)assert(w==0);
            }
            for(int a=0;a<3;a++){
                auto copy=l;m.h[g]=studied;bool stable=true;
                int far=2-a;
                auto h=l.input(v[a].p,v[a].f),u=l.input(v[far].p,v[far].f);
                double ka=1+dotp(h,h),kc=1+dotp(h,u);
                for(int k=0;k<=6;k++){
                    if(k)update(m,g,v[a],copy,fresh);
                    for(int j=0;j<3;j++)stable&=l.input(v[j].p,v[j].f)==copy.input(v[j].p,v[j].f);
                    int hit=0,keep=0,goal=1<<a;
                    for(int j=0;j<3;j++){
                        if(full(m,t,v[j],copy,fresh))hit+=1<<j;
                        if(full(m,t,v[j],copy,old))keep+=1<<j;
                        if(related(chain,a,j))goal|=1<<j;
                    }
                    bool ok=ctrl&&pre&&hit==goal&&keep==(7^goal);
                    int post=topology(v,copy);
                    bool diag=chain&&a!=1&&mode=="prior"&&graph==target&&post==target&&stable;
                    double q=(1-pow(1-ka/32,k))*kc/ka;
                    double m2=margin(m,g,v[far],copy,fresh,old);
                    double err=abs(m2-initialMargin[far]-q*(1-initialMargin[a]));
                    if(diag)assert(err<1e-5);
                    cout<<t.seed<<','<<t.L<<','<<mode<<','<<chain<<','<<ix[0]<<','<<ix[1]<<','<<a<<','<<k
                        <<','<<ctrl<<','<<z.size()<<','<<nPulse(v)<<','<<patterns<<','<<pre<<','<<graph<<','<<post
                        <<','<<stable<<','<<hit<<','<<keep<<','<<goal<<','<<ok<<','<<diag<<','<<q
                        <<','<<initialMargin[a]<<','<<initialMargin[far]<<','<<m2<<','<<err<<'\n';
                }
            }
            same(m,base,g);
        }while(next_permutation(ix.begin(),ix.end()));
    }
    for(int i=0;i<3;i++){
        auto v=arrive(m,t,i);
        assert(v.p==visits[i].p&&v.a.x==visits[i].a.x&&v.a.z==visits[i].a.z);
    }
}
int main(int argc,char**argv){
    assert(argc==3);setup();mixedLeak=true;arm='L';
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);bool ctrl;
        auto commonF=start(t,false,ctrl);
        assay(t,commonF,ctrl,"same");assay(t,commonF,ctrl,"plain");
        auto prior=start(t,true,ctrl);
        assay(t,prior,ctrl,"prior");assay(t,prior,ctrl,"lag");
    }
}
