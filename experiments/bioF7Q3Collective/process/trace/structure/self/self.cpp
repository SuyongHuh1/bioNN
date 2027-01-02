// Sensor and relation learning, with output-only interventions in parallel.
// The environment knows path identity. The learner never accepts it.
#include "ge.hpp"
#include <iomanip>
namespace windowlab {
static float ge_(const char*n,float d){auto p=getenv(n);return p?atof(p):d;}
static const float LA=ge_("LA",.5f),KK=ge_("KK",1),RB=ge_("RB",1.f/64),BI=ge_("BI",0),LV=ge_("LV",.5f);static const bool QK=getenv("QK");
using namespace ge;
enum RouteID {Mean,Span,Leak};
enum RuleID {Tag,Gate,Nest,Raw};
enum ArmID {Q8,D8,One,Soft,Count};
constexpr const char* routeName[]={"mean","span","leak"};
constexpr const char* ruleName[]={"tag","self","nest","selfv"};
constexpr const char* armName[]={"q8","free","stay","nolast"};
constexpr const char* pointName[]={"first","e1","e6","e24","mix12","mix24","all64"};

struct Sensor {
    RouteID type;
    J u={1,-1}; // empty range only. Mean starts with the original F averages.
    int read(J j)const{
        if(type==Mean)return bits(j,u);
        if(u[0]>=u[1])return 0;
        float twice=2*j[0],sum=u[0]+u[1];
        return int(twice>sum)+2*int(5*abs(twice-sum)>4*(u[1]-u[0]));
    }
    void observe(J j){
        if(type==Mean){adapt(u,j);return;}
        float x=j[0];
        if(u[0]>u[1])u={x,x};
        if(type==Leak)for(auto&y:u)y+=(x-y)/2048.f;
        u[0]=min(x,u[0]);u[1]=max(x,u[1]);
        assert(u[0]<=x&&u[1]>=x);
    }
};
using D=array<int,4>;
struct Cost {
    int writes=0,changes=0,clip=0,peak=0,two=0,far=0;
};
struct Scores {
    D x[4]{};
    D read(int i,int base)const{
        D z=x[i];z[base]+=32;return z;
    }
    void apply(int mode,int i,int base,int y,unsigned self,unsigned dest,Cost& c){
        bool broadcast=false;
        
        assert(dest>>i&1);
        D err=read(i,base);
        for(int t=0;t<4;t++)err[t]=32*int(t==y)-err[t];
        for(int j=0;j<4;j++){
            bool near=dest>>j&1;
            if(!near&&!broadcast)continue;
            // Numerators for a common denominator of 128.
            int a=j==i?128:near?(broadcast?72:56):30;
            
            c.writes+=4;c.two+=4*(near&&!(self>>j&1));c.far+=4*!near;
            for(int t=0;t<4;t++){
                int v=128*x[j][t]+a*err[t];
                int r=(abs(v)+64)>>7;
                if(v<0)r=-r;
                int z=clamp(r,-128,127);
                c.clip+=r!=z;c.changes+=x[j][t]!=z;
                c.peak=max(c.peak,abs(z));x[j][t]=z;
            }
        }
        for(int t=0;t<4;t++)
            assert(x[i][t]==32*(int(t==y)-int(t==base)));
    }
};
unsigned neighbors(const Synapse&l,int i){
    unsigned z=0;
    for(int k=0;k<4;k++)if(l.open(i,k))z|=1U<<k;
    return z;
}
// Diagnostic counters are never read to make a decision.
struct Stats {
    int flips=0,move=0,eligible=0,kept=0,inner=0,longer=0,adds=0;
    bool hit[6]{};
};
struct Net {
    Sensor sensor{Mean};
    RuleID rule=Tag;
    Synapse l{Tag0};
    Scores scores[Count];
    bool marked=false;
    float tr[4]{},vis[4]{},rate[4]{.5f,.5f,.5f,.5f},ev[6]{},en[6]{};
    Cost cost[Count];
    Stats stats;
    Paths routes(const Inputs&in)const{
        Paths v{};
        for(int k=0;k<3;k++){
            v[k]=in[k].v;v[k].p=sensor.read(in[k].j);
        }
        return v;
    }
    void learn(int i,int y){
        auto old=l.w;
        for(float& x:l.w)x*=2047.f/2048;
        if(rule==Gate||rule==Raw){
            bool e=l.last[i]>=0&&l.last[i]!=y;
            float ex=rule==Raw?1-vis[i]:1.f;
            for(int k=0;k<6;k++){ev[k]*=2047.f/2048;en[k]*=2047.f/2048;}
            for(int q=0;q<4;q++)if(q!=i&&tr[q]>0&&l.last[i]>=0){
                float d=tr[q]*(e-rate[i]*ex-BI);int k=Branch::edge(i,q);
                ev[k]+=d;en[k]+=d*d;stats.adds++;stats.hit[k]=true;
            }
            if(l.last[i]>=0)rate[i]+=(e-rate[i]*ex)*ex*RB;
            for(int q=0;q<4;q++){tr[q]*=LA;vis[q]*=LV;}
            tr[i]=e;vis[i]=1;
            for(int k=0;k<6;k++)l.w[k]=(ev[k]>0&&ev[k]*ev[k]>KK*en[k])?1.f:-1.f;
        }
        l.scan(i,y,[&](const alignlab::Pair& v){
            stats.eligible++;
            if(rule==Gate||rule==Raw)return;
            if(rule!=Tag&&v.L<v.a+v.M)return;
            assert(v.L!=v.a+v.M);
            stats.kept++;stats.inner+=v.f;stats.longer+=v.M>=3;
            float dw=coupling::Link::score(v.L,v.e,v.M,v.f);
            if(rule==Nest||rule==Raw){
                float raw=2*v.f*(2*v.e-1-1.f/16);
                if(v.M<3)assert(raw==dw);
                dw=rule==Raw?2*v.f*(2*v.e-1):raw;
            }
            int e=Branch::edge(i,v.q);
            l.w[e]+=dw;
            if(dw!=0){stats.adds++;stats.hit[e]=true;}
        });
        for(int j=0;j<6;j++)stats.flips+=(l.w[j]>0)!=(old[j]>0);
    }
    void step(J j,int base,int y){
        int i=sensor.read(j),p=-1;
        for(int k=0;k<4;k++)if(l.r[k].age==0){assert(p<0);p=k;}
        bool move=marked&&p>=0&&i!=p&&l.open(i,p)&&l.last[i]>=0&&l.last[p]>=0&&l.last[i]!=l.last[p];
        unsigned self=neighbors(l,i),dest=move?neighbors(l,p):self;
        stats.move+=move;
        bool link=p>=0&&i!=p&&l.open(i,p)&&l.last[i]>=0&&l.last[p]>=0;
        bool diff=link&&l.last[i]!=l.last[p];
        bool go[4]={move,diff,false,link&&marked};
        for(int mode=0;mode<Count;mode++)scores[mode].apply(mode,i,base,y,self,go[mode]?neighbors(l,p):self,cost[mode]);
        marked=(p==i&&marked)||(l.last[i]>=0&&l.last[i]!=y);
        learn(i,y);sensor.observe(j);
    }
};
struct PastSet {
    Net net;
    bool ok[Count]{},graph=false,sep=false,sepF=false,emptyF=false;
    int drift=0,absent=0;
};
struct ResultSet {
    bool se=false,all=false,pair=false,sep=false;
    int correct[3]{},fresh=0,ties=0;
    double peak=0;
    int clip=0;
};
using Trial=array<array<ResultSet,Count>,4>;
struct Aggregate {
    int n=0,pre=0,graph=0,sep=0,pair=0,ok=0,seen=0,correct[3]{},fresh[4]{},sb=0,sd=0,ties=0;
    double writes=0,changes=0,clip=0,peak=0,move=0,flips=0;
    double sep0=0,sepF=0,emptyF=0,drift=0,eligible=0,kept=0,inner=0,longer=0,adds=0,absent=0,two=0,far=0;
    void add(const Trial&t,int mode,const PastSet&x,const PastSet&y,int len){
        n++;pre+=x.ok[mode]&&y.ok[mode];graph+=x.graph&&y.graph;
        bool a=true,b=true,c=true,d=true;
        for(int w=0;w<4;w++){
            auto &r=t[w][mode];
            a&=r.sep;b&=r.pair;c&=r.all;d&=r.se;
            for(int j=0;j<3;j++)correct[j]+=r.correct[j];
            fresh[w]+=r.fresh;
            if(w==1)sb+=r.correct[0];
            if(w==3)sd+=r.correct[0];
            ties+=r.ties;peak=max(peak,r.peak);
            clip+=r.clip/double(N+len);
        }
        sep+=a;pair+=b;ok+=c;seen+=d;
        for(auto prev:{&x,&y}){
            auto&cost=prev->net.cost[mode];auto&o=prev->net.stats;
            writes+=cost.writes;changes+=cost.changes;two+=cost.two;far+=cost.far;
            move+=o.move;flips+=o.flips;
            sep0+=prev->sep;sepF+=prev->sepF;emptyF+=prev->emptyF;drift+=prev->drift;
            eligible+=o.eligible;kept+=o.kept;inner+=o.inner;longer+=o.longer;
            adds+=o.adds;absent+=prev->absent;
        }
    }
    void emit()const{
        assert(n==12&&ok<=pre&&ok<=pair&&ok<=seen&&changes<=writes);
        for(int k:{pre,graph,sep,pair,ok,seen})cout<<','<<k/12.;
        for(int k:correct)cout<<','<<k/48.;
        for(int k:fresh)cout<<','<<k/12.;
        cout<<','<<sb/12.<<','<<sd/12.<<','<<ties/144.;
        double z=24.*N;
        cout<<",4,"<<writes/z<<','<<changes/z<<','<<clip/48<<','<<peak<<','<<move/z<<','<<flips/z;
        cout<<','<<sep0/24<<','<<sepF/24<<','<<emptyF/24<<','<<drift/z;
        for(double k:{eligible,kept,inner,longer,adds})cout<<','<<k/z;
        cout<<','<<absent/72<<','<<two/z<<','<<far/z<<'\n';
    }
};
int best(const D&x){return int(max_element(x.begin(),x.end())-x.begin());}
bool want(int j,int w){return !j||(j==1&&w%2==0)||(j==2&&w==0);}
using RowsSet=array<array<Aggregate,Count>,7>;
void test(Model&m,const Task&t,const Indices&ids,const PastSet&left,const PastSet&right,
          const Schedule&s,const Future&f,RowsSet&rows){
    int g=t.g[CHANGE];
    array<Trial,7> results{};
    for(int w=0;w<4;w++){
        auto &past=w<2?left:right;
        Net net=past.net;
        for(int u=0;u<s.len;u++){
            net.step(f.pulses[u].j,m.base.ask(f.pulses[u].v.a.x,g),t.out[want(s.order[u],w)?3:0]);
            for(int pt=0;pt<7;pt++)if(s.when[pt]==u+1){
                auto &v=f.views[pt];
                auto paths=net.routes(v.in);
                bool sep=nPulse(paths)==3;
                for(int mode=0;mode<Count;mode++){
                    auto &r=results[pt][w][mode];
                    r.sep=sep;r.peak=net.cost[mode].peak/32.;r.clip=net.cost[mode].clip;
                    bool valid=past.ok[mode]&&v.valid;
                    for(int j=0;j<3;j++){
                        int id=ids[j];auto &path=paths[id];
                        int base=m.base.ask(path.a.x,g);
                        auto x=net.scores[mode].read(path.p,base);
                        int ans=best(x);
                        r.ties+=count(x.begin(),x.end(),x[ans])>1;
                        bool z=want(j,w);
                        r.correct[j]=ans==t.out[z?3:0];
                        valid&=path.a.ok&&r.correct[j]&&v.tail[id][z];
                        if(j==1)r.se=valid;
                        if(j==2){r.pair=r.correct[j];r.fresh=ans==t.out[3];}
                    }
                    r.all=valid;

                }
            }
        }
    }
    for(int pt=0;pt<7;pt++)if(s.when[pt]>0)
        for(int a=0;a<Count;a++)rows[pt][a].add(results[pt],a,left,right,s.when[pt]);
}
void experiment(const Task&t,Mix mix,Layer layer,const Run&base){
    auto run=base;auto&m=run.m;int g=t.g[CHANGE];
    assert(mode<=0);
    World env(t,mix,tests[layer.which],layer.gap);
    mt19937 delay(t.seed+633423),suffix(t.seed+75437);
    if(layer.gap>=0)for(auto&gap:env.env.gaps)gap.pre=delay()&1?8:layer.gap;
    Schedule mixed(t.seed,layer,false),natural(t.seed,layer,true),only=mixed;
    only.len=25;
    for(int i=0;i<26;i++){
        only.gaps[i]={layer.gap<0?-1:int(suffix()&1?8:layer.gap),0};
        only.order[i]=int(i>0);
    }
    assert(only.gaps[0].pre==mixed.gaps[0].pre);
    env.env.gaps[FN+N]=natural.gaps[0]=mixed.gaps[0];
    only.when.fill(-1);mixed.when.fill(-1);natural.when.fill(-1);
    only.when[0]=1;only.when[1]=2;only.when[2]=7;only.when[3]=25;
    mixed.when[4]=12;mixed.when[5]=24;natural.when[6]=64;
    Physical d(run,t,mix,env.env);
    Indices ix{0,1,2};
    map<Indices,vector<Future>> streams;
    do{
        for(auto* s:{&only,&mixed,&natural})streams[ix].emplace_back(m,t,mix,d,ix,*s);
    }while(next_permutation(ix.begin(),ix.end()));
    for(auto routeID:{Span}){
      Sensor start{routeID};
      if(routeID==Mean)start.u=mu(d.clear);
      else for(float j:d.fast)start.observe({j,0});
      for(auto ruleID:{Tag,Gate,Nest}){if(QK&&(ruleID==Tag||ruleID==Nest))continue;
    RowsSet rows{};
    for(int inv:{0,1}){
        map<Indices,PastSet> bank;
        do{
            auto &pre=bank[ix];auto&net=pre.net;
            net.sensor=start;net.rule=ruleID;auto role=invert(ix);
            pre.sepF=nPulse(net.routes(d.firstIn))==3;
            pre.emptyF=routeID!=Mean&&start.u[1]<=start.u[0];
            int prev[3]={-1,-1,-1};
            for(int j=0;j<N;j++){
                int x=env.env.x[j],word=j<H?(env.env.state[j]^(inv?7:0)):7;
                auto &v=d.past[j];
                int i=net.sensor.read(v.j);
                pre.drift+=prev[x]>=0&&prev[x]!=i;
                prev[x]=i;
                net.step(v.j,m.base.ask(v.v.a.x,g),symbol(t,word,role[x]));
            }
            auto paths=net.routes(d.in);
            pre.graph=topology({paths[ix[0]],paths[ix[1]],paths[ix[2]]},net.l)==3;
            pre.sep=nPulse(paths)==3;
            if(pre.sep)for(int j=0;j<3;j++)
                pre.absent+=!net.stats.hit[Branch::edge(paths[j].p,paths[(j+1)%3].p)];
            for(int mode=0;mode<Count;mode++)pre.ok[mode]=d.ctrl;
            for(int idx=0;idx<3;idx++){
                auto &path=paths[idx];int base=m.base.ask(path.a.x,g);
                bool tail=path.a.ok&&continuation(m,t,t.out[0],afterG(m,d.in[idx]),t.out[0]);
                for(int mode=0;mode<Count;mode++)
                    pre.ok[mode]&=tail&&best(net.scores[mode].read(path.p,base))==t.out[0];
            }

        }while(next_permutation(ix.begin(),ix.end()));
        for(auto&[ids,f]:streams){
            Indices swapSE{ids[1],ids[0],ids[2]};
            int index=0;
            for(auto* s:{&only,&mixed,&natural}){
                test(m,t,ids,bank.at(swapSE),bank.at(ids),*s,f.at(index++),rows);
            }
        }
    }
    for(int a=0;a<Count;a++)for(int pt=0;pt<7;pt++){
        cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<layer.name<<','<<routeName[routeID]<<','<<ruleName[ruleID]<<','<<armName[a]<<','<<pointName[pt];
        rows[pt][a].emit();
    }
      }
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    cout<<setprecision(13);
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);auto init=t;init.out[1]=t.out[0];auto base=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})
            for(int l:{4,0,6,3,5,7})windowlab::experiment(t,mix,ge::layers[l],base);
    }
}
