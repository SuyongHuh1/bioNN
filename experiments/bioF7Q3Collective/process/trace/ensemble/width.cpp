#include "paths.hpp"
using namespace assay;
namespace widths{
constexpr int counts[]={1,2,3,4,6,12,24};
struct Mask{
    int own,r;
    State operator()(int p,const Local&l)const{
        State f{};
        for(int j=0;j<4;j++)if(l.open(p,j))
            for(int d=0;d<(j==p?own:r);d++)f[12*j+d]=d%4<2?.875f:-.875f;
        return f;
    }
};
// The only learner change is the fixed fanout mask in front of the
// same G score, R and b update. A new observation enters ADAPT afterwards.
void writePulse(Model&m,int g,const Visit&v,Local&l,Mask mask,int y){
    State z=v.a.z;auto f=mask(v.p,l);
    assert(!branchInput);branchInput=f.data();
    m.step(v.a.x,g,z,y);branchInput=nullptr;
    l.event(v.p,y);
}
Scores read(Model&m,int g,const Visit&v,const State&f){
    auto&h=m.h[g];auto x=h.b;x[m.base.ask(v.a.x,g)]++;
    for(int k=0;k<4;k++)x[k]+=inner_product(f.begin(),f.end(),h.R[k].begin(),0.f);
    return x;
}
double gapToOthers(Scores x,int y){
    double v=x[y];x[y]=-INFINITY;
    return v-*max_element(x.begin(),x.end());
}
using WeightLog=array<array<float,6>,12>;
struct Row{
    int ready=0,recover=0,acquire=0,peer=0,spill=0,keep=0,center=0,ok=0;
    int n=0,ncent=0,ntest=0,stable=0;
    double weakest=1e9,err=0;
    void emit()const{
        for(int v:{ready,recover,acquire,peer,spill,keep,center,ok,n,ncent,ntest,stable})cout<<','<<v;
        cout<<','<<weakest<<','<<err<<'\n';
    }
};
void test(Model&m,const Task&t,const Paths&v,bool ctrl,const vector<Frame>&frames,bool chain,
          string kind,Mask mask,WeightLog&log,bool record=false){
    int g=t.g[CHANGE],old=t.out[0],fresh=t.out[3],idx=0;
    auto empty=m.h[g];
    Row row[7];
    Indices ix{0,1,2};
    Local plain(ADAPT);plain.mode=PLAIN;
    do{
        Indices role=invert(ix);
        Paths byRole{v[ix[0]],v[ix[1]],v[ix[2]]};
        for(int inv:{0,1}){
            m.h[g]=empty;Local l(kind=="lag"?DELAY:ADAPT);
            for(int k=0;k<int(frames.size());k++){
                int state=k<513?(frames[k].state^(inv?7:0)):7;
                for(int j:frames[k].order)writePulse(m,g,v[j],l,mask,symbol(t,state,role[j]));
            }
            if(record)log[idx]=l.w;
            else if(kind!="lag")assert(log[idx]==l.w);
            idx++;
            auto prior=m.h[g];
            bool graph=topology(byRole,l)==(chain?3:1);
            Paths snap=v;Triplet preGap{};
            bool ready=true;
            for(int i=0;i<3;i++){
                snap[i].f=mask(v[i].p,l);
                if(mask.r==12&&mask.own==12)assert(snap[i].f==l.input(v[i].p,v[i].f));
                ready&=full(m,t,snap[i],plain,old);
                preGap[i]=margin(m,g,snap[i],plain,fresh,old);
            }
            for(int src=0;src<3;src++){
                m.h[g]=prior;auto copy=l;int done=0;
                int a=role[src];
                bool focus=a!=(chain?1:2),fixed=true;
                int active=count_if(snap[src].f.begin(),snap[src].f.end(),[](float w){return w!=0;});
                for(int c=0;c<7;c++){
                    auto&logrow=row[c];int k=counts[c];
                    for(;done<k;done++){
                        writePulse(m,g,v[src],copy,mask,fresh);
                        // After the first, the preceding contact is always the same
                        // p. Still check every mask for numerical sign changes.
                        for(int i=0;i<3;i++)fixed&=mask(v[i].p,copy)==snap[i].f;
                    }
                    bool fit=chain&&kind=="prior"&&graph&&fixed;
                    logrow.ready+=ready;logrow.recover+=graph;
                    logrow.ntest+=fit;logrow.stable+=fixed;
                    if(focus)logrow.n+=active;else logrow.ncent+=active;
                    bool ok=ready&&ctrl;
                    for(int i=0;i<3;i++){
                        Visit u=v[i];u.f=mask(u.p,copy);
                        auto x=read(m,g,u,u.f);
                        int win=max_element(x.begin(),x.end())-x.begin();
                        bool correct=full(m,t,u,plain,win);
                        bool hit=correct&&win==fresh,kept=correct&&win==old;
                        bool move=(src==i)||related(chain,a,role[i]);
                        ok&=move?hit:kept;
                        logrow.weakest=min(logrow.weakest,gapToOthers(x,move?fresh:old));
                        if(src==i)logrow.acquire+=hit;
                        else if(focus){
                            if(move)logrow.peer+=hit;
                            else{logrow.spill+=hit;logrow.keep+=kept;}
                        }else if(chain)logrow.center+=hit;
                        if(fit){
                            double b=49./64,ka=1+b*(12+(a==1?2:1)*mask.r);
                            double kj=i==src?ka:1+b*(move?2:1)*mask.r;
                            assert(ka==1+dotp(snap[src].f,snap[src].f));
                            assert(kj==1+dotp(snap[src].f,snap[i].f));
                            double q=(1-pow(1-ka/32,k))*kj/ka;
                            double err=abs(double(x[fresh])-x[old]-preGap[i]-q*(1-preGap[src]));
                            logrow.err=max(logrow.err,err);
                        }
                    }
                    logrow.ok+=ok;
                }
            }
        }
    }while(next_permutation(ix.begin(),ix.end()));
    assert(idx==12);
    for(int j=0;j<7;j++){
        cout<<t.seed<<','<<t.L<<','<<kind<<','<<chain<<','<<mask.own<<','<<mask.r<<','<<counts[j]
            <<','<<ctrl<<','<<nPulse(v);
        row[j].emit();
    }
    m.h[g]=empty;
}
void run(const Task&t,bool prior){
    bool ctrl;Run r=start(t,prior,ctrl);Model&m=r.m;auto base=m;
    Paths v,bankV;
    for(int j=0;j<3;j++){
        bankV[j]=v[j]=arrive(m,t,j);
        bool tie=false;bankV[j].p=bank(before(m,t,j).f,tie);
    }
    for(bool chain:{false,true}){
        WeightLog log{};
        auto frames=timeline(t.seed,itinerary(t.seed,chain),3);
        if(prior){
            test(m,t,v,ctrl,frames,chain,"prior",{12,12},log,true);
            test(m,t,v,ctrl,frames,chain,"prior",{12,8},log);
            if(chain){
                for(int n=0;n<12;n++)if(n!=8)test(m,t,v,ctrl,frames,true,"prior",{12,n},log);
                test(m,t,v,ctrl,frames,true,"thin",{8,8},log);
                test(m,t,v,ctrl,frames,true,"lag",{12,8},log);
            }
        }else if(chain){
            test(m,t,bankV,ctrl,frames,true,"bank",{12,12},log,true);
            test(m,t,bankV,ctrl,frames,true,"bank",{12,8},log);
            test(m,t,v,ctrl,frames,true,"tied",{12,8},log,true);
        }
    }
    same(m,base,t.g[CHANGE]);
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1})for(bool prior:{true,false})
        widths::run(Task(s,d),prior);
}
