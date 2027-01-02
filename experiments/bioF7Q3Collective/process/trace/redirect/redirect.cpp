// Exactly the previous Q3 input path, branch assignment, tag and evaluation.
// The two write multipliers below act before the new observation updates the tag.
#include "ge.hpp"
#include <iomanip>
namespace redirect {
using namespace ge;
enum ModeID {Base,Move,Half,Reverse,Recent,Once,TruthN,TruthM,Count};
constexpr const char* name[]={"native","move","half","reverse","recent","once","givenN","givenM"};
constexpr int reps[]={1,6,24};
struct Gate {
    int p=-1,q;
    bool open=false,tagged=false;
    float alpha=0;
    Gate(const Circuit&c,const Pulse&v,int path,int mode){
        q=c.routeOf(v,c.known?path:-1);
        for(int i=0;i<4;i++)if(c.l.r[i].age==0){assert(p<0);p=i;}
        open=p>=0&&p!=q&&c.l.last[q]>=0&&c.l.open(p,q);
        tagged=open&&c.l.r[p].bit;
        if(open&&(tagged||mode==Recent)){
            if(mode==Move||mode==TruthM||mode==Recent)alpha=1;
            if(mode==Half)alpha=.5;
            if(mode==Reverse)alpha=-1;
        }
    }
};
void apply(Circuit&c,Model&m,int g,const Pulse&v,int y,const Gate&z){
    // Preserve the original code path and add the same tag scan for fixed graphs.
    if(z.alpha==0){
        c.observe(m,g,v,y,false,c.known?z.q:-1);
        if(c.known)c.l.scan(z.q,y,[](auto){});
        return;
    }
    auto f=mask(z.q,c.l),w=f;
    for(int i=0;i<8;i++){
        int a=12*z.p+i,b=12*z.q+i;
        assert(f[a]==f[b]&&f[a]!=0);
        w[a]*=1+z.alpha;w[b]*=1-z.alpha;
        assert(abs(w[a])+abs(w[b])==abs(f[a])+abs(f[b]));
    }
    assert(!writeOnly&&!branchInput);
    m.h[g]=c.h;
    writeOnly=w.data();
    if(!c.known)formed::write(m,g,c.l,OFF,v,y);
    else{
        auto u=unpack(m.h[g]);auto x=v.v.a.z;
        branchInput=f.data();m.step(v.v.a.x,g,x,y);branchInput=nullptr;
        adapt(u,v.j);pack(m.h[g],u);
    }
    writeOnly=nullptr;
    c.h=m.h[g];
    if(c.known)c.l.scan(z.q,y,[](auto){});
    else c.l.learn(z.q,y,false);
}
struct Read{int y;double margin;};
Read inspect(const Circuit&c,Model&m,const Task&t,const Pulse&v,int id){
    auto h=c.h;auto f=mask(c.routeOf(v,c.known?id:-1),c.l);
    unpack(h);auto x=h.b;
    x[m.base.ask(v.v.a.x,t.g[CHANGE])]+=1;
    for(int y=0;y<4;y++)x[y]+=inner_product(f.begin(),f.end(),h.R[y].begin(),0.f);
    return {int(max_element(x.begin(),x.end())-x.begin()),double(x[t.out[3]])-x[t.out[0]]};
}
int target(const Task&t,int b){return t.out[b?3:0];}
struct FutureSE{
    array<Pulse,25> visit;
    array<View,3> probeAt;
    FutureSE(Model&m,const Task&t,Mix mix,const Physical&d,Indices ids,const array<Lag,26>& gap){
        auto carry=afterG(m,d.past.back());bool valid=d.ctrl;
        for(int i=0;i<25;i++){
            int id=ids[i>0];
            auto v=arrive3(m,t,kinds[mix][id],carry,gap[i],valid);
            if(!i)assert(v.j==d.in[id].j);
            visit[i]=v;carry=afterG(m,v);
            for(int k=0;k<3;k++)if(i==reps[k])
                probeAt[k].capture(m,t,mix,carry,gap[i+1],valid);
        }
    }
};
struct Start{
    Past past;
    double rate;
};
struct Cell {
    double m=0,delta=0,priv=0,err=0;
    int answer=-1;
    bool s=false,e=false,total=false,se=false,sep=false;
    bool tagged=false,disjoint=false,stable=false,distinct=false;
};
using Table=array<array<Cell,4>,2>; // chain and S*2+E
struct Counts {
    int n=0,pre=0,sep0=0,graph=0,sep=0,ok=0,pair=0,seen=0,acc=0,oldP=0;
    int s[4]{},e[4]{},a[4]{},reach=0,distinct=0,stable=0,up=0,down=0;
    double effects[2]{},j=0,common=0,except=0,priv=0,err=0,peak=0,rate=0;
    int good=0,held=0,cleanI=0,noAlias=0,eligible=0,safe=0,flipP=0,kept=0,dropB=0,dropD=0;
    double cleanM=0,cleanC=0,cleanX=0;
    void add(const Table&v,const Table&base,const Start* b[2],const Task&t){
        n++;pre+=b[0]->past.ok&&b[1]->past.ok;
        sep0+=b[0]->past.sep&&b[1]->past.sep;
        graph+=b[0]->past.graph&&b[1]->past.graph;
        bool all=true,pOnly=true,both=true,apart=true,clean=true,dist=true;
        double mc=0,mx=0,motion=0;
        int inter=0;
        for(int h=0;h<2;h++){
            int sign=h?-1:1;
            rate+=b[h]->rate/2;
            auto& r=v[h];
            double diff=r[3].m-r[2].m;
            effects[h]+=diff;motion+=sign*diff;
            j+=sign*(diff-r[1].m+r[0].m);
            reach+=r[3].tagged;
            noAlias+=r[3].disjoint;
            up+=r[3].delta>1.e-5;down+=r[2].delta< -1.e-5;
            mc+=.5*r[3].delta;mx+=.5*r[2].delta;
            for(int i=0;i<4;i++){
                const auto& r0=r[i];
                peak=max(peak,abs(r0.m));priv=max(priv,r0.priv);err=max(err,r0.err);
                if(i<2){oldP+=r0.answer==t.out[0];continue;}
                int k=h*2+3-i;
                int fresh=r0.answer==t.out[3];
                s[k]+=r0.s;e[k]+=r0.e;a[k]+=fresh;
                inter+=sign*(i==3?1:-1)*fresh;
                all&=r0.total;both&=r0.se;apart&=r0.sep;
                bool hit=r0.answer==target(t,k==0);
                acc+=hit;pOnly&=hit;
                dist&=r0.distinct;clean&=r0.stable;
                eligible+=r0.tagged;
                safe+=r0.stable&&r0.tagged;
                flipP+=r0.answer!=base[h][i].answer;
                kept+=r0.s&&r0.e;
                if(k==1)dropB+=!r0.s&&hit;
                if(k==3)dropD+=!r0.s&&hit;
            }
        }
        assert(!all||(both&&pOnly));assert(!clean||dist);
        sep+=apart;ok+=all;pair+=pOnly;seen+=both;
        distinct+=dist;stable+=clean;common+=mc;except+=mx;
        if(clean){good+=all;held+=pOnly;cleanM+=motion;cleanI+=inter;cleanC+=mc;cleanX+=mx;}
    }
    void emit(const Task&t,Mix mix,Layer layer,int armID,int k)const{
        assert(n==12);
        auto prefix=[&](ostream&os){
            os<<t.seed<<','<<t.L<<','<<label[mix]<<','<<layer.name<<','<<name[armID]<<','<<reps[k];
        };
        prefix(cout);
        for(int x:{pre,sep0,graph,sep,ok,pair,seen})cout<<','<<x/12.;
        for(int x:a)cout<<','<<x/12.;
        cout<<','<<acc/48.;
        for(int x:s)cout<<','<<x/12.;
        for(int x:e)cout<<','<<x/12.;
        for(double x:{effects[0],effects[1],j,effects[0]-effects[1]})cout<<','<<x/12.;
        for(double x:{reach/24.,distinct/12.,stable/12.,up/24.,down/24.,common/12.,
                      except/12.,priv,err,oldP/48.,peak,rate/12.})cout<<','<<x;
        cout<<'\n';
        prefix(cerr);
        for(double x:{double(stable),double(good),double(held),cleanM,double(cleanI),cleanC,cleanX,
                      double(noAlias),double(eligible),double(safe),double(flipP),double(kept),
                      double(dropB),double(dropD)})cerr<<','<<x;
        cerr<<'\n';
    }
};
int branch(const Circuit&c,const Pulse&v,int path){return c.routeOf(v,c.known?path:-1);}
double shared(Head&h,const Task&t,int p){
    double diff=0;
    for(int i=0;i<8;i++){
        int k=p*12+i;
        diff+=(i%4<2?.875:-.875)*(double(h.R[t.out[3]][k])-h.R[t.out[0]][k]);
    }
    return diff;
}
void track(Model&m,const Task&t,const FutureSE&f,const Indices&ids,const Start&start,
           int armID,int h,Table* results,const Inputs&in){
    const int g=t.g[CHANGE];
    int normal=armID==Once?Base:armID;
    int S=ids[0],E=ids[1],P=ids[2];
    for(int s=0;s<2;s++){
        Circuit origin=start.past.c;
        Gate first(origin,f.visit[0],S,normal);
        const int p=first.q,priorP=branch(origin,in[P],P);
        apply(origin,m,g,f.visit[0],target(t,s),first);
        auto refH=origin.h;unpack(refH);
        double refShare=shared(refH,t,p);
        const Gate second(origin,f.visit[1],E,armID==Once?Move:normal);
        const int q=second.q;
        assert(second.p==p);
        auto before=inspect(origin,m,t,f.visit[1],E);
        for(int e=0;e<2;e++){
            Circuit c=origin;
            int idx=2*s+e;
            bool exclusive=true,consistent=true;
            double err=0;
            for(int j=1;j<=24;j++){
                Gate z(c,f.visit[j],E,j==1&&armID==Once?Move:normal);
                exclusive&=z.q!=p;consistent&=z.q==q;
                apply(c,m,g,f.visit[j],target(t,e),z);
                if(j!=1&&j!=6&&j!=24)continue;
                int k=j==1?0:j==6?1:2;
                auto& cell=results[k][h][idx];
                const View&v=f.probeAt[k];
                const auto& x=v.in;
                int pathP=branch(c,x[P],P);
                auto a=inspect(c,m,t,x[P],P);
                cell.answer=a.y;cell.m=a.margin;
                auto head=c.h;unpack(head);
                cell.delta=shared(head,t,p)-refShare;
                cell.disjoint=exclusive;cell.tagged=second.tagged;
                cell.distinct=p!=q&&pathP!=p&&pathP!=q;
                cell.stable=cell.distinct&&consistent&&pathP==priorP&&branch(c,x[S],S)==p&&branch(c,x[E],E)==q;
                if(exclusive){
                    for(int u=8;u<12;u++)for(int y=0;y<4;y++){
                        double dif=double(head.R[y][p*12+u])-refH.R[y][p*12+u];
                        cell.priv=max(cell.priv,abs(dif));
                    }
                    assert(cell.priv==0);
                }
                if(j==1){
                    const double r=(2*e-1-before.margin)/32;
                    double coupling=p==q?8:origin.l.open(p,q)?(1+second.alpha)*8:0;
                    double expected=(49./64)*coupling*r;
                    err=abs(cell.delta-expected);
                    assert(err<1.e-5*(1+abs(refShare)+abs(expected)));
                    // Compare the same E update with an unmodified write vector.
                    if(second.alpha!=0){
                        Circuit copy=origin;
                        auto vanilla=second;vanilla.alpha=0;
                        apply(copy,m,g,f.visit[1],target(t,e),vanilla);
                        sameRoute(copy,c);
                        for(int path:ids){
                            int b=branch(c,x[path],path);
                            double effect=6.125*second.alpha*r*(int(c.l.open(b,p))-int(c.l.open(b,q)));
                            auto aa=inspect(c,m,t,x[path],path),bb=inspect(copy,m,t,x[path],path);
                            double gap=abs(aa.margin-bb.margin-effect);
                            assert(gap<1.e-5*(1+abs(aa.margin)+abs(bb.margin)+abs(refShare)));
                            err=max(err,gap);
                        }
                    }
                }
                cell.err=err;
                if(!s)continue;
                cell.s=inspect(c,m,t,x[S],S).y==t.out[3];
                cell.e=inspect(c,m,t,x[E],E).y==target(t,e);
                int world=2*h+1-e;
                auto check=evaluate(m,t,c,v,ids,world,start.past.ok);
                assert(check.y==(a.y==t.out[3]?1:a.y==t.out[0]?0:-1));
                cell.total=check.all;cell.se=check.se;cell.sep=check.sep;
            }
        }
    }
}
void experiment(const Task&t,Mix mix,Layer layer,const Run&base){
    auto run=base;auto&m=run.m;int g=t.g[CHANGE];
    World env(t,mix,tests[layer.which],layer.gap);
    mt19937 delay(t.seed+633423),suffix(t.seed+75437);
    if(layer.gap>=0)for(auto&gap:env.env.gaps)gap.pre=delay()&1?8:layer.gap;
    array<Lag,26> gaps{};
    for(auto&v:gaps)v={layer.gap<0?-1:int(suffix()&1?8:layer.gap),0};
    env.env.gaps[FN+N]=gaps[0];
    Physical d(run,t,mix,env.env);
    Indices ix{0,1,2};
    map<Indices,FutureSE> streams;
    do{streams.try_emplace(ix,m,t,mix,d,ix,gaps);}while(next_permutation(ix.begin(),ix.end()));
    Counts rows[Count][3]{};
    for(int inv:{0,1}){
        map<Indices,Start> bank[Count];
        do{
            auto role=invert(ix);
            Circuit c[Count];int moves[Count]{};
            for(int a=0;a<Count;a++)
                c[a].init(a>=TruthN?GivenN:Native,ix[1],d.clear);
            for(int j=0;j<N;j++){
                int x=env.env.x[j],word=j<H?(env.env.state[j]^(inv?7:0)):7;
                int y=symbol(t,word,role[x]);
                for(int a=0;a<Count;a++){
                    if(a==Once)continue;
                    Gate z(c[a],d.past[j],x,a);
                    moves[a]+=z.alpha!=0;
                    apply(c[a],m,g,d.past[j],y,z);
                    if(a>Base&&a<TruthN)sameRoute(c[Base],c[a]);
                }
                sameRoute(c[TruthN],c[TruthM]);
            }
            c[Once]=c[Base];
            assert(moves[Move]==moves[Reverse]&&moves[Move]==moves[Half]);
            for(int a=0;a<Count;a++){
                m.h[g]=c[a].h;
                auto v=c[a].routes(d.in);
                bool ready=d.ctrl;
                for(auto& q:v)ready&=succeeds(m,t,q,t.out[0]);
                bool graph=topology({v[ix[0]],v[ix[1]],v[ix[2]]},c[a].l)==3;
                if(a>=TruthN)assert(graph&&nPulse(v)==3);
                bank[a].emplace(ix,Start{Past{c[a],ready,nPulse(v)==3,graph},moves[a]/double(N)});
            }
        }while(next_permutation(ix.begin(),ix.end()));
        for(auto&[ids,f]:streams){
            Indices alt{ids[1],ids[0],ids[2]};
            Table tables[Count][3]{};
            for(int a=0;a<Count;a++){
                const Start* v[2]={&bank[a].at(alt),&bank[a].at(ids)};
                for(int h=0;h<2;h++)track(m,t,f,ids,*v[h],a,h,tables[a],d.in);
                for(int k=0;k<3;k++)rows[a][k].add(tables[a][k],tables[Base][k],v,t);
            }
        }
    }
    for(int a=0;a<Count;a++)for(int k=0;k<3;k++)rows[a][k].emit(t,mix,layer,a,k);
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    cout<<setprecision(13);cerr<<nounitbuf<<setprecision(13);cerr.tie(nullptr);
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);auto init=t;init.out[1]=t.out[0];auto base=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})
            for(int l:{4,0,6})redirect::experiment(t,mix,ge::layers[l],base);
    }
}
