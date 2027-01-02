#include "schedule.hpp"
using namespace timing;
namespace bound{
struct Line{
    double A=0,B=0;
    double at(double t)const{return A-t*B;}
};
struct Range{
    double lo=-INFINITY,hi=INFINITY;
    bool feasible=true;
    // x - t*y > 0 (direct) or >= 0 (negative of closed)
    void add(double x,double y,bool strict=true){
        if(y>0)hi=min(hi,x/y);
        else if(y<0)lo=max(lo,x/y);
        else feasible&=strict?x>0:x>=0;
    }
    bool ok()const{return feasible&&lo<hi;}
};
void test(const Task&t,int mode){
    const char* labels[]={"grid","clock","iid","burst","skew","mix","shuffled"};
    Law laws[]={IDLE,IDLE,IID,BURST,SKEW,MIX,IDLE};
    Plan e(t,noBB,Config{labels[mode],laws[mode]});
    if(mode==6){
        mt19937 gen(t.seed+837214);
        shuffle(e.x.begin(),e.x.begin()+1539,gen);
        shuffle(e.x.begin()+1539,e.x.end(),gen);
    }
    vector<Line>D,I;double err=0;int diff=0;
    Indices ix{0,1,2};
    do{
        auto role=invert(ix);
        for(int inv:{0,1}){
            Local l(ADAPT); Line w[3]{};
            for(int k=0;k<N;k++){
                int p=e.x[k];
                int y=symbol(t,k<1539?(e.state[k]^(inv?7:0)):7,role[p]);
                for(auto&v:w){v.A*=2047./2048;v.B*=2047./2048;}
                auto prev=l.trace[0];
                if(l.last[p]>=0&&prev.p>=0&&prev.p!=p){
                    int j=prev.p;
                    double a=l.last[p]!=y,b=prev.flip;
                    auto&v=w[l.edge(j,p)];
                    v.A+=a*(b-l.rate[j])+b*(a-l.rate[p]);
                    v.B+=a+b;
                }
                l.event(p,y);
            }
            for(int i=0;i<3;i++)for(int j=0;j<i;j++){
                int k=l.edge(i,j);
                err=max(err,abs(w[k].at(.125)-l.w[k]));
                diff+=(w[k].at(.125)>0)!=l.open(i,j);
                (role[i]==1||role[j]==1?D:I).push_back(w[k]);
            }
        }
    }while(next_permutation(ix.begin(),ix.end()));
    Range penalty,joint;
    double weak=INFINITY,worst=-INFINITY;
    for(auto d:D){
        weak=min(weak,d.at(.125));penalty.add(d.A,d.B);
        for(auto i:I)joint.add(d.A-i.A,d.B-i.B);
    }
    for(auto i:I){worst=max(worst,i.at(.125));penalty.add(-i.A,-i.B,false);}
    // At b=0 all finite lower bounds are closed, all finite upper bounds strict.
    bool base=weak>0&&worst<=0;
    assert(!base||(weak>worst&&penalty.ok()));
    assert((!penalty.ok()&&weak<=worst)||joint.ok());
    cout<<t.seed<<','<<labels[mode]<<','<<base<<','<<penalty.ok()<<','<<(weak>worst)
        <<','<<joint.ok()<<','<<err<<','<<diff<<','<<weak-worst<<'\n';
}
template<class V>double distance4(const array<V,4>&a){
    double r=INFINITY;
    for(int i=0;i<4;i++)for(int j=0;j<i;j++){
        double q=0;
        for(int k=0;k<int(a[i].size());k++)q=max(q,abs(double(a[i][k])-a[j][k]));
        r=min(r,q);
    }
    return r;
}
void margins(const Task&t){
    Task init=t;init.out[1]=init.out[0];
    auto run=initial(init);auto&m=run.m;
    for(int h=0;h<=2;h++){
        array<State,4> state{};array<J,4> f{};bool ok=true;
        for(int j=0;j<4;j++){
            auto v=path(m,t,j,{},Lag{-1,h});
            ok&=v.ok;
            state[j]=v.z;f[j]=current(feature(m,v.x,v.z),true);
        }
        cout<<t.seed<<','<<t.L<<','<<h<<','<<ok<<','<<distance4(state)<<','<<distance4(f);
        for(int b:{6,8,10,12}){
            auto q=f;
            for(auto&v:q)for(auto&x:v)x=round(x*(1<<b))/(1<<b);
            cout<<','<<(distance4(q)>0);
        }
        for(int mix=0;mix<4;mix++){
            array<double,2> mean{};double worst=1e9;set<int> codes;
            for(int j:kinds[mix])for(int d:{0,1})mean[d]+=double(f[j][d])/3;
            for(int j:kinds[mix]){
                int p=0;
                for(int d:{0,1}){
                    worst=min(worst,abs(f[j][d]-mean[d]));
                    if(f[j][d]>mean[d])p|=1<<d;
                }
                codes.insert(p);
            }
            cout<<','<<codes.size()<<','<<worst;
        }
        cout<<'\n';
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++){
        if(getenv("Q3_BOUND_MARGIN")){for(int d:{0,1})bound::margins(Task(s,d));}
        else for(int j=0;j<7;j++)bound::test(Task(s,0),j);
    }
}
