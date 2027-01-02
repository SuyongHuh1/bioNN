// All treatments observe the same G inputs. Only the evaluation harness sees ids.
#include "ge.hpp"
#include <iomanip>
namespace compact {
using namespace ge;
enum ModeID {Orig,Split,Direct,PairMode,Thin,Early,Free,Q6,Q8,Q10,Q12,Count};
constexpr const char* armName[]={"native","split","direct","pair","thin","early","free","q6","q8","q10","q12"};
constexpr const char* pointName[]={"first","e1","e6","e24","mix12","mix24","all64"};
using D=array<double,4>;
struct Cost {
    int reads=0,writes=0,changes=0,clip=0,move=0;
    double peak=0;
    void check(double before,double after){
        assert(isfinite(after));
        changes+=before!=after;
        peak=max(peak,abs(after));
    }
};
struct HeadG {
    // Split and PairMode use correction/private and shared. The direct
    // treatments use correction only. Absent fields are simulator padding.
    D correction[4]{},shared[4]{},offset{};
};
unsigned neighbors(const Synapse&l,int i){
    unsigned z=0;
    for(int k=0;k<4;k++)if(l.open(i,k))z|=1U<<k;
    return z;
}
struct Net {
    Circuit orig; // route/clock shared by all treatments, plus native head
    HeadG a[Count];
    Cost cost[Count];
    bool marked=false;
    int flips=0;
    void init(const Head&h){
        orig.init(Native,0,h);
        auto temp=h;unpack(temp);
        for(int v=0;v<4;v++){
            assert(temp.b[v]==0);
            for(float x:temp.R[v])assert(x==0);
        }
    }
    D score(int mode,int i,unsigned nb,int base)const{
        D x=a[mode].correction[i];
        if(mode==Split||mode==PairMode){
            for(int j=0;j<4;j++)if(nb>>j&1)
                for(int v=0;v<4;v++)x[v]+=a[mode].shared[j][v];
            if(mode==Split)for(int v=0;v<4;v++)x[v]+=a[mode].offset[v];
        }
        x[base]+=1;
        return x;
    }
    D probe(int mode,int i,int base)const{
        if(mode!=Orig)return score(mode,i,neighbors(orig.l,i),base);
        auto temp=orig.h;unpack(temp);
        auto f=mask(i,orig.l);
        D out{};
        for(int v=0;v<4;v++)out[v]=(temp.b[v]+float(base==v))
            +inner_product(f.begin(),f.end(),temp.R[v].begin(),0.f);
        return out;
    }
    void step(Model&m,int g,const Pulse&v,int y){
        const auto& l=orig.l;
        int i=orig.routeOf(v,-1),p=-1;
        for(int j=0;j<4;j++)if(l.r[j].age==0){assert(p<0);p=j;}
        bool disagree=p>=0&&i!=p&&l.open(i,p)&&l.last[i]>=0&&l.last[p]>=0&&l.last[i]!=l.last[p];
        bool changed=l.last[i]>=0&&l.last[i]!=y;
        unsigned self=neighbors(l,i),alt=disagree?neighbors(l,p):self;
        int n=__builtin_popcount(self);
        int base=m.base.ask(v.v.a.x,g);
        for(int mode=1;mode<Count;mode++){
            bool moved=disagree&&(mode==Free||marked);
            unsigned dest=moved?alt:self;
            int k=moved?p:i;
            assert(dest>>i&1);
            bool split=mode==Split||mode==PairMode;
            bool bias=mode==Split||mode==Direct;
            const double near=(bias||mode==Early)?9./16:7./16;
            const double far=bias?15./64:0;
            Cost&c=cost[mode];HeadG&h=a[mode];
            c.move+=moved;
            c.reads+=4*(split?(1+n+int(bias)):1);
            c.writes+=4*(split?(2+int(bias)):(bias?4:__builtin_popcount(dest)));
            auto pred=score(mode,i,self,base);
            D err{};
            for(int t=0;t<4;t++)err[t]=double(t==y)-pred[t];
            auto apply=[&](D&dst,double factor){
                for(int t=0;t<4;t++){
                    double before=dst[t],next=before+err[t]*factor;
                    if(mode>=Q6){
                        int unit=1<<(3+2*(mode-Q6));
                        double rounded=round(next*unit);
                        double bounded=clamp(rounded,-4.*unit,4.*unit-1);
                        c.clip+=rounded!=bounded;
                        next=bounded/unit;
                    }
                    c.check(before,next);dst[t]=next;
                }
            };
            if(split){
                apply(h.correction[i],1-near);
                apply(h.shared[k],near-far);
                if(bias)apply(h.offset,far);
            }else{
                for(int j=0;j<4;j++){
                    if(j==i)apply(h.correction[j],1);
                    else if(dest>>j&1)apply(h.correction[j],near);
                    else if(bias)apply(h.correction[j],far);
                }
                if(mode>=Q6){
                    auto check=score(mode,i,self,base);
                    for(int t=0;t<4;t++)assert(check[t]==int(t==y));
                }
            }
        }
        marked=(p==i&&marked)||changed;
        auto old=orig.h;unpack(old);auto links=orig.l.w;
        orig.observe(m,g,v,y,false);
        auto now=orig.h;unpack(now);
        Cost&c=cost[0];c.reads+=4*(5+8*n);c.writes=c.reads;
        for(int t=0;t<4;t++){
            c.check(old.b[t],now.b[t]);
            for(int j=0;j<4;j++)if(self>>j&1)for(int u=0;u<(j==i?12:8);u++){
                int d=j*12+u;c.check(old.R[t][d],now.R[t][d]);
            }
        }
        for(int j=0;j<6;j++)flips+=(links[j]>0)!=(orig.l.w[j]>0);
    }
};
struct PastSet {
    Net net;
    bool ok[Count]{},graph=false;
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
    double reads=0,writes=0,changes=0,clip=0,peak=0,move=0,flips=0;
    void add(const Trial&t,int mode,const PastSet&x,const PastSet&y,int len){
        n++;
        pre+=x.ok[mode]&&y.ok[mode];graph+=x.graph&&y.graph;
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
            auto&cost=prev->net.cost[mode];
            reads+=cost.reads;writes+=cost.writes;changes+=cost.changes;
            move+=cost.move;flips+=prev->net.flips;
        }
    }
    void emit()const{
        assert(n==12&&ok<=pre&&ok<=pair&&ok<=seen&&changes<=writes);
        for(int k:{pre,graph,sep,pair,ok,seen})cout<<','<<k/12.;
        for(int k:correct)cout<<','<<k/48.;
        for(int k:fresh)cout<<','<<k/12.;
        cout<<','<<sb/12.<<','<<sd/12.<<','<<ties/144.;
        for(double k:{reads,writes,changes})cout<<','<<k/(24.*N);
        cout<<','<<clip/48<<','<<peak<<','<<move/(24.*N)<<','<<flips/(24.*N)<<'\n';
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
            net.step(m,g,f.pulses[u],t.out[want(s.order[u],w)?3:0]);
            for(int pt=0;pt<7;pt++)if(s.when[pt]==u+1){
                auto &v=f.views[pt];
                auto paths=net.orig.routes(v.in);
                bool sep=nPulse(paths)==3;
                for(int mode=0;mode<Count;mode++){
                    auto &r=results[pt][w][mode];
                    r.sep=sep;r.peak=net.cost[mode].peak;r.clip=net.cost[mode].clip;
                    bool valid=past.ok[mode]&&v.valid;
                    for(int j=0;j<3;j++){
                        int id=ids[j];auto &path=paths[id];
                        int base=m.base.ask(path.a.x,g);
                        auto x=net.probe(mode,path.p,base);
                        int ans=best(x);
                        r.ties+=count(x.begin(),x.end(),x[ans])>1;
                        bool z=want(j,w);
                        r.correct[j]=ans==t.out[z?3:0];
                        valid&=path.a.ok&&r.correct[j]&&v.tail[id][z];
                        if(j==1)r.se=valid;
                        if(j==2){r.pair=r.correct[j];r.fresh=ans==t.out[3];}
                    }
                    r.all=valid;
                    if(mode==Orig){
                        auto ref=evaluate(m,t,net.orig,v,ids,w,past.ok[mode]);
                        assert(ref.se==r.se&&ref.all==r.all&&ref.sep==r.sep);
                        assert(r.fresh==(ref.y==1)&&r.pair==(ref.y==int(w==0)));
                    }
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
    RowsSet rows{};
    for(int inv:{0,1}){
        map<Indices,PastSet> bank;
        do{
            auto &pre=bank[ix];auto&net=pre.net;
            net.init(d.clear);auto role=invert(ix);
            for(int j=0;j<N;j++){
                int x=env.env.x[j],word=j<H?(env.env.state[j]^(inv?7:0)):7;
                net.step(m,g,d.past[j],symbol(t,word,role[x]));
            }
            auto paths=net.orig.routes(d.in);
            pre.graph=topology({paths[ix[0]],paths[ix[1]],paths[ix[2]]},net.orig.l)==3;
            m.h[g]=net.orig.h;
            bool native=d.ctrl;
            for(auto&path:paths)native&=succeeds(m,t,path,t.out[0]);
            for(int mode=0;mode<Count;mode++)pre.ok[mode]=d.ctrl;
            for(int idx=0;idx<3;idx++){
                auto &path=paths[idx];int base=m.base.ask(path.a.x,g);
                bool tail=path.a.ok&&continuation(m,t,t.out[0],afterG(m,d.in[idx]),t.out[0]);
                for(int mode=0;mode<Count;mode++)
                    pre.ok[mode]&=tail&&best(net.probe(mode,path.p,base))==t.out[0];
            }
            assert(pre.ok[0]==native);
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
        cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<layer.name<<','<<armName[a]<<','<<pointName[pt];
        rows[pt][a].emit();
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    cout<<setprecision(13);
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);auto init=t;init.out[1]=t.out[0];auto base=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})
            for(int l:{4,0,6})compact::experiment(t,mix,ge::layers[l],base);
    }
}
