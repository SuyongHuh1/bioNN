#include "flow.hpp"
using namespace flow;
namespace timing{
constexpr int FN=1920,N=545*3;
struct Config{
    const char* name;
    Law law;
    int gap=-1; // -1 reset, -2 0/8, otherwise fixed
    int inner=0; // -2 0/2
    Arm mode=EQUAL;
};
const Config configs[]={
    {"grid",IDLE},{"iid",IID},{"burst",BURST},{"skew",SKEW},{"mix",MIX},{"clock",IDLE},
    {"g4",IDLE,4},{"g08",IDLE,-2},{"i4",IID,4},{"i08",IID,-2},{"m08",MIX,-2},
    {"g32",IDLE,32},{"g0",IDLE,0},{"h1",IDLE,-1,1},{"h2",IDLE,-1,2},{"h02",IDLE,-1,-2},
    {"off",IID,-1,0,OFF},{"frozen",IID,-1,0,FROZEN},{"lag",IID,-1,0,LATE},
    {"high",LESSL},{"low",LESSH}
};
struct Lag{int pre,h;};
struct Plan{
    vector<Lag> gaps;
    Streams f,x;
    vector<int> state;
    Plan(const Task&t,Mix mix,Config c){
        mt19937 gen(t.seed+909001),rnd(t.seed+610387),tm(t.seed+372133);
        for(int i=0;i<FN+N+26;i+=2){
            int q=rnd()%2;
            for(int j:{q,1-q})gaps.push_back({c.gap==-2?j*8:c.gap,c.inner==-2?j*2:c.inner});
        }
        auto frames=timeline(t.seed,itinerary(t.seed,true),3);
        auto hist=frames;
        if(string(c.name)=="clock"){
            int idx=0;
            for(int i=1;i<513;i+=2){
                frames[i].state=hist[idx+(tm()%2)*2].state;
                idx+=2;frames[i+1].state=hist[idx].state;
            }
        }
        for(int i=0;i<545;i++)for(int j=0;j<3;j++)state.push_back(i<513?frames[i].state:7);
        if(c.law==IDLE){
            Indices order{0,1,2};
            for(int i=0;i<FN/3;i++){
                shuffle(order.begin(),order.end(),gen);
                f.insert(f.end(),order.begin(),order.end());
            }
            for(auto&v:frames)x.insert(x.end(),v.order.begin(),v.order.end());
        }else{
            auto seq=sample(t.seed,FN+N,mix,c.law,11819);
            if(c.law>=LESSL){
                auto lm=lowMidHigh[mix]; if(c.law==LESSH)swap(lm[0],lm[2]);
                mt19937 gen2(t.seed+310035+11819);
                for(int& j:seq){
                    int u=gen2()>>27;gen2();j=lm[u<7?0:u<12?1:2];
                }
            }
            f.assign(seq.begin(),seq.begin()+FN);x.assign(seq.begin()+FN,seq.end());
        }
        assert(f.size()==FN&&x.size()==N);
    }
};
void waitTicks(State&z,int g){
    if(g==-1){z={};return;}
    for(int k=0;k<g;k++)
        for(int j=0;j<DIM;j++)z[j]*=(j/4%2?.75f:.25f);
}
Arrived path(Model&m,const Task&t,int id,State z,Lag gap){
    waitTicks(z,gap.pre);
    Arrived a{t.sym[0],z,true};
    for(int k=0;k<int(t.moves[0].size());k++){
        if(k==2)waitTicks(a.z,gap.h);
        int op=k<2?(id<2?t.moves[id][k]:(id==2?int(SET_A):int(SET_B))):t.moves[0][k];
        int y=m.step(a.x,t.g[op],a.z);
        a.ok&=y==t.rule[op][a.x];a.x=y;
    }
    return a;
}
Pulse arrive3(Model&m,const Task&t,int id,State z,Lag gap,bool&ctrl){
    auto a=path(m,t,id,z,gap);
    auto j=current(feature(m,a.x,a.z),true);
    int p=m.step(a.x,t.g[FORK],a.z);
    ctrl&=a.ok&&p==t.out[0];
    for(int i=0;i<2;i++)m.step(p,t.g[MERGE],a.z);
    return {{a,-1,{}},j,-1};
}
Inputs at(Model&m,const Task&t,Mix mix,const State&z,Lag gap,bool&ctrl){
    Inputs b{};
    for(int i=0;i<3;i++){
        auto a=path(m,t,kinds[mix][i],z,gap);
        int p=m.step(a.x,t.g[FORK],a.z);
        ctrl&=a.ok&&continuation(m,t,p,a.z,t.out[0]);
        b[i]=arrive3(m,t,kinds[mix][i],z,gap,ctrl);
    }
    return b;
}
// Model.step emits this same charge update before computing G's winner.
// It depends only on x,z. No previously observed G can enter the next path.
State afterG(Model&m,const Pulse&p){
    State z=p.v.a.z;
    for(int i=0;i<DIM;i++)z[i]=(i/4%2?.75f:.25f)*z[i]+m.base.u[p.v.a.x*DIM+i];
    return z;
}
struct Cov{
    double n=0,x=0,y=0,both=0;
    void add(int a,int b){n++;x+=a;y+=b;both+=a*b;}
    double value()const{return n?both/n-x*y/(n*n):0;}
};
struct Row{
    int pre=0,sep=0,graph=0,sw=0,ok=0,after=0,final=0,canon=0,own=0,peer=0,spill=0,keep=0,events=0;
    double direct=0,other=0;
};
void run(const Task&t,Mix mix,const Run&origin,Config c){
    auto r=origin;auto&m=r.m;int g=t.g[CHANGE];
    Plan env(t,mix,c);
    State carry{};
    Tap center{g,true};
    for(int i=0;i<FN;i++){
        auto a=path(m,t,kinds[mix][env.f[i]],carry,env.gaps[i]);
        center.sample(m,a.x,a.z);
        r.teach(a.x,t.g[FORK],t.out[0],a.z);
        carry=a.z;
    }
    auto empty=m.h[g];
    bool ctrl=common(m,t);
    vector<Pulse> past;
    for(int i=0;i<N;i++){
        auto v=arrive3(m,t,kinds[mix][env.x[i]],carry,env.gaps[FN+i],ctrl);
        carry=afterG(m,v);
        if(i%101==0){
            auto z=v.v.a.z;auto u=unpack(m.h[g]);
            m.step(v.v.a.x,g,z);pack(m.h[g],u);
            assert(carry==z);
        }
        past.push_back(v);
    }
    auto in=at(m,t,mix,carry,env.gaps[FN+N],ctrl);
    bool canonicalOk=common(m,t);
    auto standard=at(m,t,mix,{},Lag{-1,0},canonicalOk);
    // Precompute the physical trajectory, never the route p, w or readout.
    Pulse pulse[3][24];
    Inputs checks[3][2];
    bool control[3][2]{};
    for(int j=0;j<3;j++){
        auto z=carry;bool valid=ctrl;
        for(int i=0;i<24;i++){
            auto v=arrive3(m,t,kinds[mix][j],z,env.gaps[FN+N+i],valid);
            if(!i)assert(v.j==in[j].j);
            pulse[j][i]=v;z=afterG(m,v);
            if(i==5||i==23){
                int b=i==23;control[j][b]=valid;
                checks[j][b]=at(m,t,mix,z,env.gaps[FN+N+i+1],control[j][b]);
            }
        }
    }
    Row out;
    for(int inv:{0,1}){
        map<Indices,Snapshot> states;
        Indices ix{0,1,2};
        do{
            m.h[g]=empty; Local l(c.mode==LATE?DELAY:ADAPT);
            auto role=invert(ix);
            int last[3]={-1,-1,-1},prev=-1,e=-1;
            Cov direct,other;
            for(int k=0;k<N;k++){
                int j=env.x[k],state=k<513*3?(env.state[k]^(inv?7:0)):7;
                int y=symbol(t,state,role[j]);
                write(m,g,l,c.mode,past[k],y);
                if(k<513*3){
                    int flip=last[j]<0?-1:int(y!=last[j]);
                    if(e>=0&&flip>=0&&j!=prev)
                        (role[j]==1||role[prev]==1?direct:other).add(e,flip);
                    last[j]=y;prev=j;e=flip;
                }
            }
            out.direct+=direct.value();out.other+=other.value();
            out.events+=int(direct.n+other.n);
            auto v=probe(in,mu(m.h[g]),c.mode,l);
            bool ready=ctrl;
            for(auto vi:v)ready&=succeeds(m,t,vi,t.out[0]);
            bool graph=topology({v[ix[0]],v[ix[1]],v[ix[2]]},l)==3;
            states.emplace(ix,Snapshot{m.h[g],l,v,ready,graph});
        }while(next_permutation(ix.begin(),ix.end()));
        for(auto&[ids,x]:states){
            auto alt=ids;swap(alt[1],alt[2]);auto&y=states.at(alt);
            int s=ids[0],b=ids[1],a=ids[2];
            out.pre+=x.ready;out.sep+=nPulse(x.v)==3;out.graph+=x.graph;
            out.sw+=switched(x,y,s,b,a);
            for(int src=0;src<3;src++){
                m.h[g]=x.h;auto l=x.l;
                for(int i=0;i<24;i++){
                    write(m,g,l,c.mode,pulse[src][i],t.out[3]);
                    if(i==0)first(m.h[g],x.v[src].f,t.out[3]);
                    if(i!=5&&i!=23)continue;
                    int n=i==23;
                    auto v=probe(checks[src][n],mu(m.h[g]),c.mode,l);
                    bool ready=x.ready&&control[src][n];
                    bool pass=correct(m,t,v,src,b,ready);
                    if(n){out.final+=pass;continue;}
                    out.ok+=pass;out.after+=nPulse(v)==3;
                    auto st=probe(standard,mu(m.h[g]),c.mode,l);
                    out.canon+=correct(m,t,st,src,b,x.ready&&canonicalOk);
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
    cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<c.name<<','<<ctrl;
    for(int q:{out.pre,out.sep,out.graph,out.sw,out.ok,out.after,out.final,out.canon,out.own,out.peer,out.spill,out.keep})cout<<','<<q;
    cout<<','<<out.direct/12<<','<<out.other/12<<','<<out.events/12.<<'\n';
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);auto init=t;init.out[1]=t.out[0];
        auto origin=initial(init);
        for(auto mix:{noBB,noAA,noBA,noAB})for(auto c:timing::configs)timing::run(t,mix,origin,c);
    }
}
