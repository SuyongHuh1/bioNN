// Interventions are in the experimenter's copies. Circuit::observe is unchanged.
#include "ge.hpp"
#include <iomanip>
namespace orderlab {
using namespace ge;
enum Cut {Live,Bit,Readout,Weights,FullCut,Cold,Freeze,Both,Fixed};
const char* cuts[]={"live","bit","readout","weights","all","cold","freeze","both","fixed"};
const char* namesO[]={"SE","shuffle","alt","block","twin"};
using Pattern=array<int,12>;
using Values=array<double,4>; // S0E0,S0E1,S1E0,S1E1
using Answers=array<int,4>; // A,B,C,D
double contrast(const Values&x){return (x[3]-x[2])-(x[1]-x[0]);}
struct Measurement{
    double ms[2]{},js[2]{},put=0,moved=0,relation=0,pulse=0,flip=0,opp=0,changed=0,
           edge=0,eligible=0,weight=0,next=0,absnext=0;
    Result pred[4]{};
    Answers symbols{};
};
struct Means {
    array<double,30> sum{};
    int n=0;
    void add(const Measurement&x,bool past,const Answers&ref){
        int count=0,change=0;
        bool all=true,seen=true,sep=true;double newP[4]{};
        for(int k=0;k<4;k++){
            auto y=x.pred[k];
            all&=y.all;seen&=y.se;sep&=y.sep;
            count+=y.y==int(k==0);newP[k]=y.y==1;
            change+=x.symbols[k]!=ref[k];
        }
        assert(!all||(past&&seen&&count==4));
        int i=0;
        auto add=[&](double a){sum[i++]+=a;};
        add(past);add(sep);add(all);add(count==4);add(seen);
        for(double a:newP)add(a);
        add(count*.25);
        for(auto q:{x.ms,x.js}){add(q[0]-q[1]);add(q[0]);add(q[1]);}
        add((abs(x.js[0])+abs(x.js[1]))*.5);
        for(auto a:{x.put,x.moved,x.relation,x.pulse,x.flip,x.opp,x.changed,x.edge,
                    x.eligible,x.weight,x.next,x.absnext,change*.25})add(a);
        assert(i==30);n++;
    }
    void emit(const Task&t,Mix m,int armID,int ord,int cut)const{
        assert(n==12);
        cout<<t.seed<<','<<t.L<<','<<label[m]<<','<<arms[armID]<<','<<namesO[ord]<<','<<cuts[cut];
        for(double a:sum)cout<<','<<a/n;
        cout<<'\n';
    }
};
struct Stream{
    array<Pulse,12> visits;
    View end;
    Inputs next{};
    Stream(Model&m,const Task&t,Mix mix,const Physical&d,Indices ids,const Schedule&s,
           const Pattern&seq,bool shortRun,bool cold){
        State z=afterG(m,d.past.back());
        bool good=d.ctrl;
        for(int j=0;j<(shortRun?3:12);j++){
            if(cold&&j&&(!shortRun||j==1))z={};
            int x=ids[seq[j]];
            visits[j]=arrive3(m,t,kinds[mix][x],z,s.gaps[j],good);
            if(!j)assert(visits[j].j==d.in[x].j);
            z=afterG(m,visits[j]);
            if(j==(shortRun?1:11))end.capture(m,t,mix,z,s.gaps[j+1],good);
            if(shortRun&&j==2)next=at(m,t,mix,z,s.gaps[j+1],good);
        }
    }
};
struct Reading{double m;int ans;Scores logits;};
Reading inspect(Model&m,const Task&t,const Circuit&c,const Pulse&p,J u,const Synapse&l){
    auto h=c.h;unpack(h);auto x=h.b;
    x[m.base.ask(p.v.a.x,t.g[CHANGE])]+=1;
    auto f=mask(bits(p.j,u),l);
    for(int i=0;i<4;i++)x[i]+=inner_product(f.begin(),f.end(),h.R[i].begin(),0.f);
    return {double(x[t.out[3]])-x[t.out[0]],int(max_element(x.begin(),x.end())-x.begin()),x};
}
Reading inspect(Model&m,const Task&t,const Circuit&c,const Pulse&p){
    return inspect(m,t,c,p,mu(c.h),c.l);
}
void score(Model&m,const Task&t,const Circuit&c,const View&v,Indices ids,int k,bool pre,
           Measurement&o,Reading y){
    auto a=evaluate(m,t,c,v,ids,k,pre);
    assert(a.y==(y.ans==t.out[3]?1:y.ans==t.out[0]?0:-1));
    o.pred[k]=a;o.symbols[k]=y.ans;
}
int outcome(const Task&t,int bit){return t.out[bit?3:0];}
struct Control{
    Values after{},afterNext{};
    bool separate=false,stable=false;Values pulse{};
};
Control event(Model&m,const Task&t,const Past&past,bool self,const Stream&f,
           const Indices&ids,Cut cut,int h,Measurement&o){
    int g=t.g[CHANGE],sgn=h?-1:1;
    int p=past.c.routeOf(f.visits[0],-1);
    Circuit c[2]={past.c,past.c};
    for(int b=0;b<2;b++)c[b].observe(m,g,f.visits[0],outcome(t,b),self);
    assert(mu(c[0].h)==mu(c[1].h));
    if(cut==Bit)c[1].l.r[p].bit=c[0].l.r[p].bit;
    if(cut==Readout)c[1].h=c[0].h;
    if(cut==Weights)c[1].l.w=c[0].l.w;
    if(cut==FullCut)c[1]=c[0];
    const Pulse &E=f.visits[1],&P=f.end.in[ids[2]];
    const int q=c[0].routeOf(E,-1);
    assert(c[1].routeOf(E,-1)==q);
    bool eligible=false;
    auto temp=c[0].l;
    temp.scan(q,t.out[0],[&](alignlab::Pair v){if(v.q==p)eligible=true;});
    eligible=eligible&&past.c.l.last[p]==t.out[0]&&past.c.l.last[q]==t.out[0];
    o.eligible+=.5*eligible;
    o.changed+=.5*(!self&&mask(q,c[0].l)!=mask(q,c[1].l));
    Values M{},put{},shift{},link{},pulse{},weights{},following{};
    int links=0,routeP=-1;bool stable=true;
    for(int s=0;s<2;s++){
        const auto& prev=c[s];
        const auto u=mu(prev.h);
        auto start=inspect(m,t,prev,P);
        auto curr=inspect(m,t,prev,E);
        for(int e=0;e<2;e++){
            int i=2*s+e;
            pulse[i]=((2*e-1)-curr.m)/32.;
            auto now=prev;
            now.observe(m,g,E,outcome(t,e),self);
            // Column 8 in a branch is private (neighbors can only see 0..7).
            double actual=0,roundScale=1;
            for(int b:{0,1}){
                int y=outcome(t,b),col=12*q+8;
                float step=((y==outcome(t,e)?1.f:0.f)-curr.logits[y])/32.f;
                assert(now.h.R[y][col]==prev.h.R[y][col]+step*.875f);
                roundScale+=abs(prev.h.R[y][col])+abs(step);
                actual+=(2*b-1)*(double(now.h.R[y][col])-prev.h.R[y][col])/.875;
            }
            assert(abs(pulse[i]-actual)<2e-6*roundScale);
            auto a=inspect(m,t,now,P,u,prev.l);
            auto b=inspect(m,t,now,P,mu(now.h),prev.l);
            auto end=inspect(m,t,now,P);
            if(i==0)routeP=now.routeOf(P,-1);
            assert(routeP==now.routeOf(P,-1));
            put[i]=a.m-start.m;shift[i]=b.m-a.m;link[i]=end.m-b.m;
            M[i]=end.m;
            if(p!=q){
                weights[i]=now.l.w[Branch::edge(p,q)];
                links+=now.l.open(p,q);
            }
            if(s)score(m,t,now,f.end,ids,2*h+1-e,past.ok,o,end);
            stable&=now.routeOf(f.visits[2],-1)==p;
            now.observe(m,g,f.visits[2],t.out[3],self);
            stable&=now.routeOf(f.next[ids[2]],-1)==routeP;
            following[i]=inspect(m,t,now,f.next[ids[2]]).m;
        }
    }
    if(eligible&&cut==Live)assert(abs(contrast(weights)-4)<.0001);
    assert(abs(contrast(pulse))<1e-12);
    if(cut==FullCut)assert(contrast(M)==0&&contrast(following)==0);
    o.edge+=.5*(links!=0&&links!=4);
    o.weight+=.5*contrast(weights);
    o.ms[h]=M[3]-M[2];o.js[h]=contrast(M);
    o.put+=sgn*contrast(put);o.moved+=sgn*contrast(shift);o.relation+=sgn*contrast(link);
    assert(abs(contrast(M)-contrast(put)-contrast(shift)-contrast(link))<1e-10);
    for(int b=0;b<2;b++){
        o.pulse+=.25*(pulse[2+b]-pulse[b]);o.flip+=.25*(pulse[2+b]*pulse[b]<0);
    }
    o.opp+=.5*(pulse[3]>0&&pulse[2]<0);
    o.next+=sgn*contrast(following);o.absnext+=.5*abs(contrast(following));
    return {M,following,p!=q&&p!=routeP&&q!=routeP,stable,pulse};
}
// Independent new-minus-old terminal vector, from the same trained float
// head. Uses double precision and follows the actual sequence of masks.
struct Shadow {
    array<double,48> a{};
    double bias=0;
    Shadow(const Task&t,Head h){
        unpack(h);
        bias=double(h.b[t.out[3]])-h.b[t.out[0]];
        for(int k=0;k<48;k++)a[k]=double(h.R[t.out[3]][k])-h.R[t.out[0]][k];
    }
    double apply(Model&m,const Task&t,const Circuit&c,const Pulse&v,bool self,int y=-1){
        int p=c.routeOf(v,-1),base=m.base.ask(v.v.a.x,t.g[CHANGE]);
        auto f=mask(p,c.l);
        double z=bias+int(base==t.out[3])-int(base==t.out[0]);
        for(int j=0;j<48;j++)z+=f[j]*a[j];
        if(y>=0){
            double d=(2*y-1-z)/32.;
            bias+=d;
            for(int j=0;j<48;j++)if(!self||j/12==p)a[j]+=d*f[j];
        }
        return z;
    }
};
struct Numeric {
    double mag=0,maxJ=0,doubleJ=0,diff=0;
    int high=0,count=0;
};
void series(Model&m,const Task&t,const Past&past,bool self,const Stream&f,
            const Indices&ids,Cut cut,int h,Measurement&o,const Pattern&seq,const Inputs&in,Numeric&num){
    Values M{},exact{};
    View end=f.end;
    if(cut==Fixed)for(int j=0;j<3;j++)end.in[j].j=in[j].j;
    for(int i=0;i<4;i++){
        auto c=past.c;Shadow mirror(t,c.h);
        for(int j=0;j<12;j++){
            auto v=f.visits[j];
            if(cut==Fixed)v.j=in[ids[seq[j]]].j;
            mirror.apply(m,t,c,v,self,seq[j]?i%2:i/2);
            c.observe(m,t.g[CHANGE],v,outcome(t,seq[j]?i%2:i/2),self);
            if(cut==Fixed){
                auto unused=unpack(c.h);(void)unused;pack(c.h,mu(past.c.h));
            }
            if(cut==Freeze||cut==Both||cut==Fixed)c.l.w=past.c.l.w;
        }
        auto ans=inspect(m,t,c,end.in[ids[2]]);
        M[i]=ans.m;
        exact[i]=mirror.apply(m,t,c,end.in[ids[2]],self);
        assert(isfinite(M[i])&&isfinite(exact[i]));
        num.diff=max(num.diff,abs(M[i]-exact[i]));
        num.mag=max(num.mag,abs(M[i]));
        if(i>=2)score(m,t,c,end,ids,2*h+3-i,past.ok,o,ans);
    }
    o.ms[h]=M[3]-M[2];o.js[h]=contrast(M);
    if(cut==Freeze||cut==Both||cut==Fixed){
        num.count++;num.high+=abs(contrast(M))>=5e-5;
        num.maxJ=max(num.maxJ,abs(contrast(M)));
        num.doubleJ=max(num.doubleJ,abs(contrast(exact)));
        assert(abs(contrast(exact))<1.e-9);
    }
}
struct Diag {
    int flip[2][3]{},stable=0,different=0,over=0;
    void detail(const Task&t,int a)const{
        cerr<<t.seed<<','<<arms[a]<<','<<n<<','<<dist<<','<<stable<<','<<different<<','<<over;
        for(auto &v:flip)for(int i:v)cerr<<','<<i;
        cerr<<'\n';
    }
    int n=0,dist=0,hit=0,delayed=0,distDelayed=0;
    void add(const Control&live,const Control&cut){
        assert(live.separate==cut.separate);
        if(live.separate)assert(live.after==cut.after);
        assert(live.stable==cut.stable&&live.pulse==cut.pulse);
        for(int e:{0,1}){
            double a=live.pulse[e],b=live.pulse[e+2];
            if(a*b<0){
                flip[e][0]++;
                flip[e][1]+=min(abs(a),abs(b))>=.0001;
                flip[e][2]+=min(abs(a),abs(b))>=.001;
            }
        }
        if(live.separate&&live.stable){
            stable++;different+=live.afterNext!=cut.afterNext;
            double peak=0;
            for(int i=0;i<4;i++)peak=max(peak,abs(live.afterNext[i]-cut.afterNext[i]));
            over+=peak>.0001;
        }
        n++;dist+=live.separate;hit+=live.after!=cut.after;
        delayed+=live.afterNext!=cut.afterNext;
        distDelayed+=live.separate&&live.afterNext!=cut.afterNext;
    }
};
void experiment(const Task&t,Mix mix,const Run&origin){
    auto r=origin;auto&m=r.m;
    int g=t.g[CHANGE];
    World env(t,mix,tests[3],4);
    Schedule s(t.seed,layers[4],false);
    mt19937 delay(t.seed+633423);
    for(auto&gap:env.env.gaps)gap.pre=delay()&1?8:4;
    env.env.gaps[FN+N]=s.gaps[0];
    Physical d(r,t,mix,env.env);
    Pattern seq[5]={{0,1,0},{0,0,0,0,0,1,1,1,1,1,0,1},
                    {0,1,0,1,0,1,0,1,0,1,0,1},{0,0,0,0,0,1,1,1,1,1,0,1},{}};
    mt19937 rng(t.seed+539471);
    shuffle(seq[1].begin()+1,seq[1].begin()+10,rng);
    seq[4]=seq[1];reverse(seq[4].begin()+1,seq[4].begin()+10);
    for(int j=1;j<5;j++)
        assert(count(seq[j].begin(),seq[j].end(),1)==6&&seq[j][0]==0&&seq[j][10]==0&&seq[j][11]==1);
    Means rows[2][5][9]{};
    Diag check[2];Numeric num[2];
    int ref[2][3]{};
    map<Indices,vector<Stream>> streams;
    Indices ix{0,1,2};
    do {
        for(int j=0;j<5;j++)for(bool cold:{false,true})
            streams[ix].emplace_back(m,t,mix,d,ix,s,seq[j],j==0,cold);
    }while(next_permutation(ix.begin(),ix.end()));
    for(int inv:{0,1}){
        ge::Bank banks[2];
        do{
            auto role=invert(ix);
            Circuit c[2];
            for(int a=0;a<2;a++)c[a].init(ArmID(a),ix[1],d.clear);
            for(int j=0;j<N;j++){
                int x=env.env.x[j],word=j<H?(env.env.state[j]^(inv?7:0)):7;
                int y=symbol(t,word,role[x]);
                for(int a=0;a<2;a++)c[a].observe(m,g,d.past[j],y,a==Self);
                sameRoute(c[Native],c[Self]);
            }
            for(int a=0;a<2;a++){
                m.h[g]=c[a].h;
                auto v=c[a].routes(d.in);
                bool ready=d.ctrl;
                for(auto& q:v)ready&=succeeds(m,t,q,t.out[0]);
                bool graph=topology({v[ix[0]],v[ix[1]],v[ix[2]]},c[a].l)==3;
                banks[a].emplace(ix,Past{c[a],ready,nPulse(v)==3,graph});
            }
        }while(next_permutation(ix.begin(),ix.end()));
        for(auto&[ids,f]:streams)for(int a=0;a<2;a++){
            Indices alt{ids[1],ids[0],ids[2]};
            const Past* past[]={&banks[a].at(alt),&banks[a].at(ids)};
            bool ready=past[0]->ok&&past[1]->ok;
            ref[a][0]+=ready;ref[a][1]+=past[0]->sep&&past[1]->sep;
            ref[a][2]+=past[0]->graph&&past[1]->graph;
            Control live[2];
            for(Cut k:{Live,Bit,Readout,Weights,FullCut,Cold}){
                Measurement out;
                for(int h=0;h<2;h++){
                    auto log=event(m,t,*past[h],a==Self,f[k==Cold],ids,k,h,out);
                    if(k==Live)live[h]=log;
                    if(k==Bit)check[a].add(live[h],log);
                }
                rows[a][0][k].add(out,ready,out.symbols);
            }
            for(Cut k:{Live,Freeze,Cold,Both,Fixed}){
                Answers reference{};
                for(int j=1;j<5;j++){
                    Measurement out;
                    for(int h=0;h<2;h++)
                        series(m,t,*past[h],a==Self,f[2*j+(k==Cold||k==Both)],ids,k,h,out,seq[j],d.in,num[a]);
                    if(j==1)reference=out.symbols;
                    rows[a][j][k].add(out,ready,reference);
                }
            }
        }
    }
    for(int a=0;a<2;a++){
        if(getenv("ORDER_DETAIL"))check[a].detail(t,a);
        if(getenv("ORDER_AUDIT")){
            auto x=check[a];assert(x.n==24);
            cerr<<t.seed<<','<<t.L<<','<<label[mix]<<','<<arms[a];
            for(int k:ref[a])cerr<<','<<k;
            for(int k:{x.n,x.dist,x.hit,x.delayed,x.distDelayed})cerr<<','<<k;
            auto z=num[a];assert(z.count==288);
            cerr<<','<<z.count<<','<<z.high<<setprecision(14);
            for(double v:{z.mag,z.maxJ,z.doubleJ,z.diff})cerr<<','<<v;
            cerr<<'\n';
        }
        for(int j=0;j<5;j++)for(int k=0;k<9;k++)
            if(rows[a][j][k].n)rows[a][j][k].emit(t,mix,a,j,k);
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    cout<<setprecision(13);
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        if(getenv("ORDER_DETAIL")&&d!=0)continue;
        Task t(s,d);auto init=t;init.out[1]=t.out[0];auto origin=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})
            if(!getenv("ORDER_DETAIL")||mix==audit::noBB)orderlab::experiment(t,mix,origin);
    }
}
