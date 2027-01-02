#pragma once
#include "../overlap/design.hpp"
namespace assay {
using namespace study;
using Triple=array<State,3>;
Visit before(Model&m,const Task&t,int i){
    Arrived a{t.sym[0],{},true};
    if(i<2)a=pass(m,t,i,false);
    else for(int j=0;j<int(t.moves[0].size());j++){
        int op=j<2?int(SET_A):t.moves[0][j];
        int y=m.step(a.x,t.g[op],a.z);
        a.ok&=y==t.rule[op][a.x];a.x=y;
    }
    auto z=a.z;
    int p=m.step(a.x,t.g[FORK],z); // F probe on a copy, no state returned
    return {a,p,feature(m,a.x,a.z)};
}
double shortest(const Triple&v){
    double a=1e9;
    for(int i=0;i<3;i++)a=min(a,distanceZ(v[i],v[(i+1)%3]));
    return a;
}
double small(const Triple&v){
    double a=0,b=0,c=0;
    for(int k=0;k<DIM;k++){
        double x=double(v[0][k])-v[2][k],y=double(v[1][k])-v[2][k];
        a+=x*x;b+=x*y;c+=y*y;
    }
    return sqrt(max(0.,.5*(a+c-hypot(a-c,2*b))));
}
int bank(const State&f,bool&tie){
    Scores x{};
    for(int i=0;i<DIM;i++)x[i/12]+=f[i];
    auto y=max_element(x.begin(),x.end());
    tie|=count(x.begin(),x.end(),*y)>1;
    return y-x.begin();
}
struct Trace {
    double dz,df,sigma,maxRF=0,maxBF=0,maxCurrent=0,span=0;
    int nF=0,ntie=0;
    Trace(Model&m,const Task&t,const Paths&v){
        int g=t.g[FORK]; auto&h=m.h[g];
        Triple z{},f{};
        set<Scores> vals;
        for(int j=0;j<3;j++){
            z[j]=v[j].a.z;f[j]=v[j].f;
            bool tie=false;bank(f[j],tie);ntie+=tie;
            vals.insert(scores(m,v[j].a.x,g,z[j]));
            for(int k=0;k<4;k++){
                maxBF=max(maxBF,abs(double(h.b[k])));
                for(int d=0;d<DIM;d++){
                    double r=h.R[k][d];
                    maxRF=max(maxRF,abs(r));
                    maxCurrent=max(maxCurrent,abs(r*f[j][d]));
                    span=max(span,abs(r*(f[j][d]-v[(j+1)%3].f[d])));
                }
            }
        }
        dz=shortest(z);df=shortest(f);sigma=small(f);nF=vals.size();
    }
    void emit()const{
        for(double x:{dz,df,sigma,maxRF,maxBF,maxCurrent,span})cout<<','<<x;
        cout<<','<<nF<<','<<ntie;
    }
};
// Witness: separate clones each see a single identical non-default pulse.
// R and b are initially zero. They are restored before the history starts.
double delta(Model&m,int g,const Paths&v,const Local&l,int y){
    auto original=m.h[g];
    assert(original.b==Head{}.b&&original.R==Head{}.R);
    Triple d{};
    for(int i=0;i<3;i++){
        auto z=v[i].a.z;
        stepG(m,g,v[i],l,z,y);
        d[i]=m.h[g].R[y];
        assert(m.h[g].b[y]==1.f/32);
        m.h[g]=original;
    }
    return shortest(d);
}
Indices invert(Indices ix){
    Indices back{};
    for(int k=0;k<3;k++)back[ix[k]]=k;
    return back;
}
void historyRun(Model&m,const Task&t,const Paths&v,Local&l,const vector<Frame>&frames,Indices ix,int inv){
    auto role=invert(ix);
    for(int r=0;r<int(frames.size());r++){
        auto& frame=frames[r];
        // Same order of physical paths in every role assignment. Only the
        // environment sees role, complement and where the suffix starts.
        int state=r<513?(frame.state^(inv?7:0)):7;
        for(int i:frame.order)update(m,t.g[CHANGE],v[i],l,symbol(t,state,role[i]));
    }
}
struct Totals {
    int pre=0,ctrl=0,top=0,learn=0,peer=0,spill=0,keep=0,ok=0,stable=0;
    double diff=0;
    // Paired margins of physical source, physical read target, polarity.
    double avg[3][3]{},lo[3][3]{},hi[3][3]{};
    void collect(Model&m,const Task&t,const Paths&v,const Local&l,Indices ix,
                 int inv,int src,bool chain,bool control,bool ready,bool rec,bool fixed){
        auto role=invert(ix);int g=t.g[CHANGE],a=role[src];
        bool passAll=control&&ready;
        ctrl+=control;pre+=ready;top+=rec;stable+=fixed;
        for(int i=0;i<3;i++){
            bool desired=src==i||related(chain,a,role[i]);
            bool hit=full(m,t,v[i],l,t.out[3]);
            bool retained=full(m,t,v[i],l,t.out[0]);
            passAll&=desired?hit:retained;
            if(src==i)learn+=hit;
            else if(a!=(chain?1:2)){
                if(desired)peer+=hit;
                else{spill+=hit;keep+=retained;}
            }
            double mg=margin(m,g,v[i],l,t.out[3],t.out[0]);
            if(!inv)avg[src][i]=mg/2;
            else{
                double a2=avg[src][i]+mg/2;
                if(ix==Indices{0,1,2})lo[src][i]=hi[src][i]=a2;
                else{
                    lo[src][i]=min(lo[src][i],a2);
                    hi[src][i]=max(hi[src][i],a2);
                }
                diff=max(diff,hi[src][i]-lo[src][i]);
            }
        }
        ok+=passAll;
    }
    void emit()const{
        for(int x:{ctrl,pre,top,learn,peer,spill,keep,ok,stable})cout<<','<<x;
        cout<<','<<diff<<'\n';
    }
};
constexpr int steps[]={1,2,3,4,6};
void session(Model&m,const Task&t,const Paths&v,const Local&init,
             const vector<Frame>&frames,bool chain,bool ctrl,Totals (&o)[5]){
    int g=t.g[CHANGE];Head empty=m.h[g];
    Indices ix{0,1,2};
    do{
        Paths byRole{v[ix[0]],v[ix[1]],v[ix[2]]};
        for(int inv:{0,1}){
            m.h[g]=empty;auto l=init;
            historyRun(m,t,v,l,frames,ix,inv);
            bool ready=true;
            for(auto& vi:v)ready&=full(m,t,vi,l,t.out[0]);
            int graph=topology(byRole,l);
            auto prior=m.h[g];
            for(int src=0;src<3;src++){
                m.h[g]=prior;auto copy=l;int prev=0;bool fixed=true;
                for(int c=0;c<5;c++){
                    for(;prev<steps[c];prev++){
                        update(m,g,v[src],copy,t.out[3]);
                        for(auto&vi:v)fixed&=l.input(vi.p,vi.f)==copy.input(vi.p,vi.f);
                    }
                    o[c].collect(m,t,v,copy,ix,inv,src,chain,ctrl,ready,graph==(chain?3:1),fixed);
                }
            }
        }
    }while(next_permutation(ix.begin(),ix.end()));
    m.h[g]=empty;
}
}
