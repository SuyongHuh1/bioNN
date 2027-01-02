// External intervention, null in pretraining and in every native operation.
const float* writeOnly=nullptr;
#include "../alignment/stream.hpp"
namespace scope {
using namespace alignlab;
enum Method { TAG, PASSIVE, FLAT, EVENT, PERM };
const char* methodNames[]={"tag","passive","flat","event","perm"};
const char* edits[]={"native","self","swap"};
const char* boundaries[]={"reset","linked","independent"};
struct Learner:Synapse {
    Method method;
    array<float,4> v{};
    explicit Learner(Method m):Synapse(Tag0),method(m){}
    // Elapsed ticks advance the simulation. No tick count or latent time
    // goes to the local update. The tag reference has its original counters.
    void tick(){for(auto& z:v)z*=.75f;}
    void accept(int p,int y){
        if(method==TAG){learn(p,y,false);return;}
        for(auto& a:w)a*=2047.f/2048;
        if(last[p]>=0){
            int e=y!=last[p];
            if(e)for(int q=0;q<4;q++)if(q!=p)w[edge(p,q)]+=v[q];
            v[p]=e-rate[p]-.125f;
            rate[p]+=(e-rate[p])/32;
        }
        last[p]=y;
    }
};
struct Gaps {
    Times physical{},permuted{};
    int boundary,base;
    Gaps(World& e,int s,int d,int b):boundary(b),base(7+d){
        if(!b)return;
        physical.fill(4);
        mt19937 gen(s+318739);
        for(int i=0;i<H;i++){
            bool progress=i>0&&e.tau[i]>e.tau[i-1];
            if(gen()%4<(progress?3u:1u))physical[i]=8;
        }
        if(b==2){
            mt19937 sh(s+920951);
            shuffle(physical.begin(),physical.begin()+H,sh);
        }
        for(int i=0;i<N+24;i++)e.env.gaps[FN+i].pre=physical[i];
        permuted=physical;
        mt19937 sh(s+532133);
        shuffle(permuted.begin(),permuted.begin()+H,sh);
        assert(accumulate(permuted.begin(),permuted.end(),0)==accumulate(physical.begin(),physical.end(),0));
    }
    void advance(Learner& l,int k)const{
        if(l.method==TAG||l.method==FLAT)return;
        int gap=l.method==EVENT?4:(l.method==PERM?permuted[k]:physical[k]);
        for(int j=0;j<base+gap;j++)l.tick();
    }
};
// The swap uses the three PRE-edit branch identities, without looking at
// which two paths should transfer. No ground truth enters the native learner.
State intervene(State f,int p,const Paths& seen,int code){
    if(code==1)for(int j=0;j<48;j++){if(j/12!=p)f[j]=0;}
    if(code==2&&nPulse(seen)==3){
        vector<int> q;
        for(auto& x:seen)if(x.p!=p)q.push_back(x.p);
        if(q.size()==2)for(int j=0;j<8;j++)swap(f[12*q[0]+j],f[12*q[1]+j]);
    }
    return f;
}
struct Pre {int ready=0,sep=0,graph=0,sw=0,near=0,far=0,links=0;};
struct Post {int ok=0,after=0,own=0,peer=0,spill=0,keep=0;};
struct Cost {int changes=0,columns=0;double l1=0;};
struct Saved {Snapshot ref; Learner l;};
void trial(const Task&t,Mix mix,Layout c,const World&e,const Physical&d,
           const Gaps&gaps,Model&m,Method mode,bool noise,bool split){
    int g=t.g[CHANGE];
    auto&seq=noise?e.nulls:e.env.state;
    Pre pre;
    Post post[3][2][2];
    Cost costs[3][2];
    int nw=split?3:1,nr=split?2:1;
    for(int inv:{0,1}){
        map<Indices,Saved> states;
        Indices ix{0,1,2};
        do{
            m.h[g]=d.clear;Learner l(mode);auto role=invert(ix);
            for(int k=0;k<N;k++){
                int j=e.env.x[k],state=k<H?(seq[k]^(inv?7:0)):7;
                int y=symbol(t,state,role[j]);auto& u=d.past[k];
                gaps.advance(l,k);
                int p=bits(u.j,mu(m.h[g]));
                formed::write(m,g,l,OFF,u,y);
                l.accept(p,y);
            }
            for(auto x:l.w)pre.links+=x>0;
            if(noise)continue;
            auto v=probe(d.in,mu(m.h[g]),EQUAL,l);
            bool ready=d.ctrl;
            for(auto&vi:v)ready&=succeeds(m,t,vi,t.out[0]);
            int a=ix[0],b=ix[1],h=ix[2];
            if(nPulse(v)==3){
                pre.near+=l.open(v[a].p,v[b].p)+l.open(v[b].p,v[h].p);
                pre.far+=l.open(v[a].p,v[h].p);
            }
            bool graph=topology({v[a],v[b],v[h]},l)==3;
            states.emplace(ix,Saved{{m.h[g],l,v,ready,graph},l});
        }while(next_permutation(ix.begin(),ix.end()));
        for(auto& [ids,z]:states){
            auto&x=z.ref;int b=ids[1];
            auto alt=ids;swap(alt[1],alt[2]);
            pre.ready+=x.ready;pre.sep+=nPulse(x.v)==3;pre.graph+=x.graph;
            pre.sw+=switched(x,states.at(alt).ref,ids[0],b,ids[2]);
            for(int src=0;src<3;src++){
                array<J,24> means;
                array<array<float,6>,24> rel;
                for(int W=0;W<nw;W++){
                    m.h[g]=x.h;auto l=z.l;
                    Cost cost;
                    for(int i=0;i<24;i++){
                        auto& u=d.edit[src][i];
                        gaps.advance(l,N+i);
                        int p=bits(u.j,mu(m.h[g]));
                        auto read=mask(p,l),write=intervene(read,p,x.v,W);
                        if(W==2)assert(dotp(read,read)==dotp(write,write));
                        cost.changes+=read!=write;
                        for(float a:write)cost.columns+=a!=0;
                        Head old=m.h[g];unpack(old);
                        assert(!writeOnly);writeOnly=W?write.data():nullptr;
                        formed::write(m,g,l,OFF,u,t.out[3]);
                        writeOnly=nullptr;
                        l.accept(p,t.out[3]);
                        Head now=m.h[g];unpack(now);
                        for(int a=0;a<4;a++)for(int j=0;j<48;j++)
                            cost.l1+=abs(double(now.R[a][j])-old.R[a][j]);
                        if(!i)first(m.h[g],write,t.out[3]);
                        if(!W){means[i]=mu(m.h[g]);rel[i]=l.w;}
                        else{assert(means[i]==mu(m.h[g])&&rel[i]==l.w);}
                        if(i!=5&&i!=23)continue;
                        int n=i==23;
                        auto& total=costs[W][n];
                        total.changes+=cost.changes;
                        total.columns+=cost.columns;
                        total.l1+=cost.l1;
                        auto v=probe(d.checks[src][n],mu(m.h[g]),EQUAL,l);
                        for(int R=0;R<nr;R++){
                            if(R)for(auto&vi:v)vi.f=intervene(vi.f,vi.p,x.v,1);
                            auto& out=post[W][R][n];
                            out.ok+=correct(m,t,v,src,b,x.ready&&d.valid[src][n]);
                            out.after+=nPulse(v)==3;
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
        }
    }
    for(int W=0;W<nw;W++)for(int R=0;R<nr;R++)for(int i=0;i<(noise?1:2);i++){
        auto& o=post[W][R][i];auto& f=costs[W][i];
        cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<c.name<<','<<boundaries[gaps.boundary]
            <<','<<methodNames[mode]<<','<<noise<<','<<edits[W]<<','<<edits[R];
        for(int q:{noise?0:i?24:6,pre.ready,pre.sep,pre.graph,pre.sw,pre.near,pre.far,pre.links,
                   o.ok,o.after,o.own,o.peer,o.spill,o.keep,f.changes,f.columns})cout<<','<<q;
        cout<<','<<setprecision(12)<<f.l1<<'\n';
    }
}
void run(const Task&t,Mix mix,const Run& origin){
    bool focus=mix==noBB&&t.L==0;
    for(int j=0;j<(focus?8:4);j++)for(int b:{0,1,2}){
        if(b&&(!focus||(j!=1&&j!=3)))continue;
        auto c=tests[j];World e(t,mix,c,b?4:-1);
        Gaps gaps(e,t.seed,t.L,b);
        auto r=origin;Physical d(r,t,mix,e.env);
        for(auto method:{TAG,PASSIVE,FLAT,EVENT,PERM}){
            if(!b&&method>=EVENT)continue;
            bool split=method==TAG||(method==PASSIVE&&!b&&focus);
            trial(t,mix,c,e,d,gaps,r.m,method,false,split);
            if(focus&&!b&&j<4)trial(t,mix,c,e,d,gaps,r.m,method,true,false);
        }
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);auto init=t;init.out[1]=t.out[0];auto origin=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})scope::run(t,mix,origin);
    }
}
