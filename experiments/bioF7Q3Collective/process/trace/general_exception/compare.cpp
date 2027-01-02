// No path identity, role, phase boundary or success bit reaches the two learners.
const float* writeOnly=nullptr;
#include "../alignment/stream.hpp"
namespace ge {
using namespace alignlab;
enum ArmID {Native, Self, Late, Off, GivenN, GivenS};
const char* arms[]={"native","self","late","off","givenN","givenS"};
const char* points[]={"h1","hBefore","hAfter","h6","h12","h24",
                      "nBefore","nAfter","n6","n24","n64"};
struct Layer{const char* name; int which,gap;};
constexpr Layer layers[]={{"gridR",0,-1},{"iidR",1,-1},{"bothR",3,-1},{"iid",1,4},
    {"both",3,4},{"skew",5,4},{"burst",6,4},{"mix",7,4},{"both08",3,0}};

struct Schedule {
    int len,firstE=99,firstP=99;
    array<int,65> order{};
    array<Lag,65> gaps{};
    array<int,11> when{};
    Schedule(int seed,Layer c,bool natural):len(natural?64:24) {
        mt19937 random(seed+640213+natural*5000), delay(seed+75437+natural*307);
        bool skew=c.which==5||c.which==7,cluster=c.which==6||c.which==7;
        when.fill(-1);
        for(int j=0;j<=len;j++){
            gaps[j]={c.gap<0?-1:int((delay()&1)?8:c.gap),0};
            if(!j||j==len)continue;
            double u=random()/4294967296.,r=random()/4294967296.;
            if(cluster&&r<.85)order[j]=order[j-1];
            else if(natural)order[j]=u<(skew?.6:1./3)?0:u<(skew?.9:2./3)?1:2;
            else order[j]=u<(skew?.7:.5)?0:1;
            if(order[j]==1)firstE=min(firstE,j+1);
            if(order[j]==2)firstP=min(firstP,j+1);
        }
        if(!natural){
            when[0]=1;when[3]=6;when[4]=12;when[5]=24;
            if(firstE<=len){when[1]=firstE-1;when[2]=firstE;}
        }else{
            when[8]=6;when[9]=24;when[10]=64;
            if(firstP<=len){when[6]=firstP-1;when[7]=firstP;}
        }
    }
};

// Separate the immutable physical input stream from G. G's next charge
// depends on input and previous charge, not its predicted or observed class.
struct View {
    Inputs in;
    bool valid=true,tail[3][2]{};
    void capture(Model&m,const Task&t,Mix mix,State z,Lag gap,bool prefixOK){
        valid=prefixOK;
        in=at(m,t,mix,z,gap,valid);
        for(int j=0;j<3;j++)for(int a=0;a<2;a++){
            int y=t.out[a?3:0];
            tail[j][a]=continuation(m,t,y,afterG(m,in[j]),y);
        }
    }
};
struct Future {
    vector<Pulse> pulses;
    array<View,11> views;
    Future(Model&m,const Task&t,Mix mix,const Physical&d,Indices ids,const Schedule&s){
        State z=afterG(m,d.past.back());
        bool valid=d.ctrl;
        pulses.reserve(s.len);
        for(int j=0;j<s.len;j++){
            int path=ids[s.order[j]];
            auto pulse=arrive3(m,t,kinds[mix][path],z,s.gaps[j],valid);
            if(!j)assert(pulse.j==d.in[path].j);
            pulses.push_back(pulse);z=afterG(m,pulse);
            for(int k=0;k<11;k++)if(s.when[k]==j+1)
                views[k].capture(m,t,mix,z,s.gaps[j+1],valid);
        }
    }
};

struct Circuit {
    Synapse l{Tag0};
    Head h{};
    int columns=0;
    bool known=false,off=false;
    void init(ArmID a,int middle,const Head&blank){
        h=blank;known=a>=GivenN;off=a==Off;
        if(known)for(int i=0;i<3;i++)if(i!=middle)l.w[Branch::edge(i,middle)]=1;
    }
    int routeOf(const Pulse&v,int diagnostic)const{
        assert(known==(diagnostic>=0));
        return known?diagnostic:bits(v.j,mu(h));
    }
    void observe(Model&m,int g,const Pulse&v,int y,bool localOnly,int diagnostic=-1){
        int p=routeOf(v,diagnostic);
        auto f=mask(p,l);
        auto u=mu(h);
        m.h[g]=h;
        State w{};
        if(localOnly){
            copy_n(f.begin()+p*12,12,w.begin()+p*12);
            columns+=12;
        }else for(int j=0;j<4;j++)columns+=j==p?12:l.open(p,j)?8:0;
        assert(!writeOnly&&!branchInput);
        if(localOnly)writeOnly=w.data();
        if(!known)formed::write(m,g,l,OFF,v,y);
        else {
            auto z=v.v.a.z;unpack(m.h[g]);branchInput=f.data();
            m.step(v.v.a.x,g,z,y);branchInput=nullptr;
            adapt(u,v.j);pack(m.h[g],u);
        }
        writeOnly=nullptr;h=m.h[g];
        if(!known&&!off)l.learn(p,y,false);
    }
    Paths routes(const Inputs&in)const{
        auto v=probe(in,mu(h),EQUAL,l);
        if(known)for(int j=0;j<3;j++){v[j].p=j;v[j].f=mask(j,l);}
        return v;
    }
};
void sameRoute(const Circuit&a,const Circuit&b){
    assert(mu(a.h)==mu(b.h)&&a.l.w==b.l.w);
    for(int j=0;j<4;j++){
        auto x=a.l.r[j],y=b.l.r[j];
        assert(a.l.last[j]==b.l.last[j]&&x.age==y.age&&x.span==y.span&&x.bit==y.bit);
    }
}
void sameState(const Circuit&a,const Circuit&b){
    sameRoute(a,b);assert(a.h.R==b.h.R&&a.h.b==b.h.b&&a.columns==b.columns);
}
struct Past {
    Circuit c;
    bool ok,sep,graph;
};
using Bank=map<Indices,Past>;
struct Result {int y;bool se,all,sep;int cols;};
using Outcomes=array<Result,4>;
struct Row{
    int n=0,time=0,es=0,ps=0,ef=0,pre=0,sep0=0,graph=0,sep=0,pair=0,ok=0,seen=0;
    int newer[4]{},all[4]{},other=0,stable=0,lost=0,gain=0,changed=0,writes=0,acc=0;
    bool count(const Outcomes& o,const Schedule&s,int t,const Past& x,const Past& y,
               bool previous,bool end){
        n++;time+=t;es+=s.firstE<=t;ps+=s.firstP<=t;ef+=s.firstE<s.firstP;
        pre+=x.ok&&y.ok;sep0+=x.sep&&y.sep;graph+=x.graph&&y.graph;
        bool held=true,both=true,read=true,distinct=true;
        for(int k=0;k<4;k++){
            bool match=o[k].y==int(k==0);
            held&=match;acc+=match;newer[k]+=o[k].y==1;other+=o[k].y<0;
            both&=o[k].all;all[k]+=o[k].all;read&=o[k].se;
            distinct&=o[k].sep;writes+=o[k].cols;
        }
        assert(!both||(held&&read));assert(!held||t>=min(s.firstP,s.firstE));
        // A graph-independent read of the common suffix cannot pass A and C together.
        if(o[0].y==o[2].y)assert(!held);
        pair+=held;ok+=both;seen+=read;sep+=distinct;changed+=o[0].y!=o[1].y;
        if(end){stable+=previous&&both;lost+=previous&&!both;gain+=!previous&&both;}
        return both;
    }
    void emit()const{
        for(int x:{n,time,es,ps,ef,pre,sep0,graph,sep,pair,ok,seen})cout<<','<<x;
        for(int x:newer)cout<<','<<x;
        for(int x:all)cout<<','<<x;
        for(int x:{other,stable,lost,gain,changed,writes,acc})cout<<','<<x;
        cout<<'\n';
    }
};
Result evaluate(Model&m,const Task&t,const Circuit&c,const View&view,
                const Indices&ids,int k,bool previous){
    int g=t.g[CHANGE];m.h[g]=c.h;
    auto v=c.routes(view.in);
    auto u=unpack(m.h[g]);Local plain(ADAPT);plain.mode=PLAIN;
    bool good=previous&&view.valid;
    Result r{-1,false,false,nPulse(v)==3,c.columns};
    for(int j=0;j<3;j++){
        int id=ids[j];auto& q=v[id];auto z=q.a.z;
        int ans=stepG(m,g,q,plain,z);
        int want=j==0||(j==1&&k%2==0)||(j==2&&k==0);
        good&=q.a.ok&&ans==t.out[want?3:0]&&view.tail[id][want];
        if(j==1)r.se=good;
        if(j==2)r.y=ans==t.out[3]?1:ans==t.out[0]?0:-1;
    }
    r.all=good;pack(m.h[g],u);
    assert(m.h[g].R==c.h.R&&m.h[g].b==c.h.b);
    return r;
}
using Rows=array<Row,11>;
void extend(Model&m,const Task&t,const Schedule&s,const Future&f,const Indices&ids,
            int nArms,Rows* rows,const Bank* banks,
            const Indices& first,const Indices& second){
    int g=t.g[CHANGE];
    array<array<Circuit,4>,6> state;
    for(int a=0;a<nArms;a++){
        for(int k=0;k<4;k++)state[a][k]=banks[a].at(k<2?first:second).c;
    }
    bool prev[6]{};
    for(int i=0;i<s.len;i++){
        int path=s.order[i];
        for(int k=0;k<4;k++){
            int yobs=t.out[(path==0||(path==1&&k%2==0)||(path==2&&k==0))?3:0];
            for(int a=0;a<nArms;a++){
                Circuit& c=state[a][k];
                c.observe(m,g,f.pulses[i],yobs,a==Self||a==Late||a==GivenS,c.known?ids[path]:-1);
            }
            sameRoute(state[Native][k],state[Self][k]);
            if(nArms>2){sameRoute(state[Native][k],state[Late][k]);sameRoute(state[GivenN][k],state[GivenS][k]);}
        }
        for(int a=0;a<nArms;a++){
            if(i+1<min(s.firstP,s.firstE))sameState(state[a][0],state[a][1]);
            if(i+1<s.firstE)sameState(state[a][2],state[a][3]);
        }
        for(int point=0;point<11;point++)if(s.when[point]==i+1){
            for(int a=0;a<nArms;a++){
                Outcomes out;
                auto& left=banks[a].at(first);auto& right=banks[a].at(second);
                for(int k=0;k<4;k++)out[k]=evaluate(m,t,state[a][k],f.views[point],ids,k,
                                                     k<2?left.ok:right.ok);
                if(i+1<min(s.firstP,s.firstE))assert(out[0].y==out[1].y);
                if(i+1<s.firstE)assert(out[2].y==out[3].y);
                bool done=rows[a][point].count(out,s,i+1,left,right,prev[a],point==10);
                if(point==9)prev[a]=done;
            }
        }
    }
}
void run(const Task&t,Mix mix,Layer layer,const Run&origin){
    const int g=t.g[CHANGE];
    bool focus=mix==noBB&&t.L==0&&string(layer.name)=="both";
    const int nArms=focus?6:2;
    auto r=origin;auto&m=r.m;
    World env(t,mix,tests[layer.which],layer.gap);
    Schedule hidden(t.seed,layer,false),natural(t.seed,layer,true);
    mt19937 delay(t.seed+633423);
    if(layer.gap>=0)for(auto&gap:env.env.gaps)gap.pre=delay()&1?8:layer.gap;
    // A common first gap for the prefix and both post-change streams.
    natural.gaps[0]=hidden.gaps[0];
    env.env.gaps[FN+N]=hidden.gaps[0];
    Physical d(r,t,mix,env.env);
    Rows rows[6]{};
    // Precompute only the physical paths and the observer's continuation checks.
    map<Indices,vector<Future>> suffix;
    Indices ix{0,1,2};
    do{
        suffix[ix].emplace_back(m,t,mix,d,ix,hidden);
        suffix[ix].emplace_back(m,t,mix,d,ix,natural);
    }while(next_permutation(ix.begin(),ix.end()));
    int refPre=0,refSep=0,refGraph=0;
    for(int inv:{0,1}){
        Bank banks[6];
        do{
            auto role=invert(ix);
            Circuit c[6];
            for(int a=0;a<nArms;a++)c[a].init(ArmID(a),ix[1],d.clear);
            for(int j=0;j<N;j++){
                int x=env.env.x[j],word=j<H?(env.env.state[j]^(inv?7:0)):7;
                int y=symbol(t,word,role[x]);
                for(int a=0;a<nArms;a++){
                    if(a==Late)continue;
                    c[a].observe(m,g,d.past[j],y,a==Self||a==GivenS,c[a].known?x:-1);
                }
                sameRoute(c[Native],c[Self]);
                if(nArms>2)sameRoute(c[GivenN],c[GivenS]);
            }
            assert(c[Self].columns==12*N);
            if(nArms>2)c[Late]=c[Native];
            for(int a=0;a<nArms;a++){
                m.h[g]=c[a].h;
                auto v=c[a].routes(d.in);
                bool ready=d.ctrl;
                for(auto& q:v)ready&=succeeds(m,t,q,t.out[0]);
                bool graph=topology({v[ix[0]],v[ix[1]],v[ix[2]]},c[a].l)==3;
                bool sep=nPulse(v)==3;
                if(a==Native){refPre+=ready;refSep+=sep;refGraph+=graph;}
                if(a>=GivenN)assert(sep&&graph);
                banks[a].emplace(ix,Past{c[a],ready,sep,graph});
            }
        }while(next_permutation(ix.begin(),ix.end()));
        for(auto&[ids,f]:suffix){
            Indices alt{ids[1],ids[0],ids[2]};
            assert(invert(alt)[ids[2]]==invert(ids)[ids[2]]);
            extend(m,t,hidden,f[0],ids,nArms,rows,banks,alt,ids);
            extend(m,t,natural,f[1],ids,nArms,rows,banks,alt,ids);
        }
    }
    if(getenv("GE_AUDIT")&&layer.gap<0)
        cerr<<t.seed<<','<<t.L<<','<<label[mix]<<','<<tests[layer.which].name
            <<','<<refPre<<','<<refSep<<','<<refGraph<<'\n';
    for(int a=0;a<nArms;a++)for(int j=0;j<11;j++){
        cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<layer.name<<','<<arms[a]<<','<<points[j];
        rows[a][j].emit();
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);auto init=t;init.out[1]=t.out[0];auto origin=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})
            for(auto c:ge::layers)ge::run(t,mix,c,origin);
    }
}
