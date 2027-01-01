// Only a synaptic input override for a single G call. Cleared before
// any other call, including the eight continuations.
const float* branchInput=nullptr;
#include "history.hpp"
#include "fast.hpp"
static_assert(DIM==48);
enum Mode{PLAIN,ISO,ALL,LINK,LAG,MASK,PULSE,PRED,CUT,RESET};
const string names[]={"plain","iso","all","link","lag","mask","pulse","pred","cut","reset"};
struct Event{int p=-1;bool flip=false;};
struct Branch{
    Mode mode;
    int last[4]={-1,-1,-1,-1};
    array<Event,5> trace{}; // element zero only except in the lag-5 control
    array<float,6> w{};
    explicit Branch(Mode k):mode(k){}
    static int edge(int a,int b){
        if(a>b)swap(a,b);
        assert(a>=0&&a<b&&b<4);return b*(b-1)/2+a;
    }
    bool open(int p,int b)const{
        return p==b||mode==ALL||mode==PLAIN||w[edge(p,b)]>0;
    }
    // Inputs: internally emitted F pulse, actual next G observation, G prediction.
    void observe(int p,int y,int guess){
        if(mode==PLAIN||mode==ISO||mode==ALL)return;
        auto e=mode==PRED?Event{p,y!=guess}:
               last[p]<0?Event{}:Event{p,last[p]!=y};
        if(mode!=PRED)last[p]=y;
        int k=mode==LAG?4:0;
        auto earlier=trace[k];
        for(int j=k;j>0;j--)trace[j]=trace[j-1];
        trace[0]=e;
        for(float& x:w)x*=2047.f/2048.f;
        if(earlier.p>=0&&e.p>=0&&earlier.p!=p){
            int n=int(e.flip)+int(earlier.flip);
            w[edge(earlier.p,p)]+=n==2?3.f:-float(n);
        }
    }
    State input(int p,const State&f)const{
        if(mode==PLAIN)return f;
        State x{};
        for(int j=0;j<4;j++)if(open(p,j))for(int d=j*12;d<(j+1)*12;d++){
            int s=d%4<2?1:-1;
            x[d]=mode==MASK?f[d]:(7*s+(mode==PULSE?0.f:f[d]))*.125f;
        }
        return x;
    }
};
struct Visit{Arrived a;int p;State f;};
Visit arrive(Model&m,const Task&t,int i){
    Arrived a{t.sym[0],{},true};
    if(i<2)a=pass(m,t,i,false);
    else for(int k=0;k<int(t.moves[0].size());k++){
        int op=k<2?int(SET_A):t.moves[0][k];
        int y=m.step(a.x,t.g[op],a.z);
        a.ok&=y==t.rule[op][a.x];a.x=y;
    }
    int p=m.step(a.x,t.g[FORK],a.z);
    for(int k=0;k<2;k++)m.step(p,t.g[MERGE],a.z);
    return {a,p,feature(m,a.x,a.z)};
}
bool continuation(Model&m,const Task&t,int ans,State z,int want){
    if(ans!=want)return false;
    for(int code=0;code<8;code++){
        int x=ans,y=want;auto q=z;
        for(int j=0;j<3;j++){
            int k=3+((code>>j)&1);
            x=m.step(x,t.g[k],q);y=t.rule[k][y];
            if(x!=y)return false;
        }
    }
    return true;
}
int stepG(Model&m,int g,const Visit&v,const Branch&l,State&z,int y=-1){
    auto h=l.input(v.p,v.f);
    assert(!branchInput);
    branchInput=h.data();
    int guess=m.step(v.a.x,g,z,y);
    branchInput=nullptr;
    return guess;
}
bool full(Model&m,const Task&t,const Visit&v,const Branch&l,int want){
    State z=v.a.z;
    int ans=stepG(m,t.g[CHANGE],v,l,z);
    return v.a.ok&&continuation(m,t,ans,z,want);
}
void learn(Model&m,int g,const Visit&v,Branch&l,int y){
    auto z=v.a.z;int guess=stepG(m,g,v,l,z,y);
    l.observe(v.p,y,guess);
}
bool control3(Run&r,const Task&t){
    auto&m=r.m;int g=t.g[FORK];
    // Cache only the prefix before F, which is invariant during F training.
    Arrived c{t.sym[0],{},true};
    for(int j=0;j<int(t.moves[0].size());j++){
        int op=j<2?int(SET_A):t.moves[0][j];
        int y=m.step(c.x,t.g[op],c.z);c.ok&=y==t.rule[op][c.x];c.x=y;
    }
    array<Arrived,3> a{pass(m,t,0,false),pass(m,t,1,false),c};
    mt19937 gen(t.seed+909001);
    array<int,3> order{0,1,2};
    for(int j=0;j<640;j++){
        shuffle(order.begin(),order.end(),gen);
        for(int i:order){
            auto z=a[i].z;r.teach(a[i].x,g,t.out[i],z);
        }
    }
    State z=c.z;
    int y=m.step(c.x,g,z);
    return controls(m,t)&&c.ok&&continuation(m,t,y,z,t.out[2]);
}
double q6(const Branch&l,const Visit&a,const Visit&b){
    auto u=l.input(a.p,a.f),v=l.input(b.p,b.f);
    double k=1+dotp(u,u);
    return (1-pow(1-k/32,6))*(1+dotp(u,v))/k;
}
using Indices=array<int,3>;
struct Frame{Indices order;int state;};
vector<Frame> timeline(int s,const vector<int>&hist,int count){
    vector<Frame> frames;
    mt19937 gen(s+37293);
    for(int i=0;i<545;i++){
        Indices ix{0,1,2};
        if(count==2){if(gen()%2)swap(ix[0],ix[1]);}
        else shuffle(ix.begin(),ix.end(),gen);
        frames.push_back({ix,i<513?hist[i]:0});
    }
    return frames;
}
void testSet(const Task&t,Run r,const vector<int>&hist,int n,bool fast){
    auto&m=r.m;int g=t.g[CHANGE],old=t.out[2],fresh=t.out[3];
    bool ctrl=n==3?control3(r,t):controls(m,t);
    auto original=m;
    Visit v[3]{};
    for(int i=0;i<n;i++)v[i]=arrive(m,t,i);
    set<int> actual;
    for(int i=0;i<n;i++)actual.insert(v[i].p);
    if(n==2){
        auto cached=prefix(m,t,"E2");
        for(int i:{0,1})assert(v[i].a.z==cached[i].z&&v[i].a.x==cached[i].x);
        auto q=original;
        Branch plain(PLAIN);
        for(int i:{0,1})for(int y:t.out){
            auto z=cached[i].z;q.step(cached[i].x,g,z,y);
            learn(m,g,v[i],plain,y);
            assert(q.h[g].b==m.h[g].b&&q.h[g].R==m.h[g].R);
        }
    }
    auto frames=timeline(t.seed,hist,n);
    auto trial=[&](Indices ix,int dep){
        // ix maps role to physical path in the harness. The circuit sees v.p.
        auto& a=v[ix[0]];auto& b=v[ix[1]];auto& c=v[ix[2]];
        for(Mode kind:{PLAIN,ISO,ALL,LINK,LAG,MASK,PULSE,PRED}){
            if((arm=='T'||fast)&&kind!=LINK)continue;
            Branch historyState(kind);
            m.h[g]=original.h[g];
            for(const auto&frame:frames)for(int j=0;j<n;j++){
                int col=frame.order[j];
                int bit=n==2&&col?2-dep:col;
                learn(m,g,v[ix[col]],historyState,symbol(t,frame.state,bit));
            }
            const Head before=m.h[g];
            bool pre=true;
            for(int j=0;j<n;j++)pre&=full(m,t,v[j],historyState,old);
            for(Mode intervention:{LINK,CUT,RESET}){
                if(intervention!=LINK&&(kind!=LINK||fast||arm=='T'))continue;
                Mode label=intervention==LINK?kind:intervention;
                auto l=historyState;
                m.h[g]=before;
                if(intervention==CUT)l=Branch(ISO);
                if(intervention==RESET)m.h[g]=original.h[g];
                bool ready=true;
                for(int j=0;j<n;j++)ready&=full(m,t,v[j],l,old);
                auto w=l.w;
                double qb=q6(l,a,b),qc=n==3?q6(l,a,c):0;
                for(int it=0;it<6;it++)learn(m,g,a,l,fresh);
                // Repeated p has no new cross-p pair after the first visit.
                int flips=0;
                for(int j=0;j<6;j++)flips+=((w[j]>0)!=(l.w[j]>0));
                auto emit=[&](const Visit&other,int coupled,double q){
                    bool hit=full(m,t,other,l,fresh),kept=full(m,t,other,l,old);
                    bool changed=full(m,t,a,l,fresh);
                    cout<<t.seed<<','<<t.L<<','<<arm<<','<<(fast?"fast":n==3?"three":"two")
                        <<','<<names[label]<<','<<ix[0]<<','<<ix[1]<<','<<coupled<<','<<ctrl<<','<<pre
                        <<','<<ready<<','<<changed<<','<<hit<<','<<kept<<','<<l.open(a.p,other.p)
                        <<','<<q<<','<<q6(l,a,other)<<','<<flips<<','<<actual.size()<<'\n';
                };
                emit(b,dep,qb);
                if(n==3)emit(c,0,qc);
            }
            same(m,original,g);
        }
    };
    if(n==2)for(int i:{0,1})for(int dep:{0,1})trial({i,1-i,2},dep);
    else{
        Indices ix{0,1,2};
        do{trial(ix,1);}while(next_permutation(ix.begin(),ix.end()));
    }
    for(int i=0;i<n;i++){
        auto now=arrive(m,t,i);
        assert(now.a.x==v[i].a.x&&now.p==v[i].p&&now.a.z==v[i].a.z);
    }
}
int main(int argc,char**argv){
    assert(argc==3);setup();
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++){
        auto h=history(s),fast=fastHistory(s);
        for(int d:{0,1})for(char ac:string("LT")){
            arm=ac;Task t(s,d);auto r=initial(t);
            testSet(t,r,h,2,false);
            if(arm=='L'){
                testSet(t,r,h,3,false);
                testSet(t,r,fast,2,true);
            }
        }
    }
}

