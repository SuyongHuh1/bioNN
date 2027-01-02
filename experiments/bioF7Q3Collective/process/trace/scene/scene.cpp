// Q3-Scene: range branch, scene relation, split write. Input paths, tasks and
// judge are the repository's own (World, Physical, Future, FutureSE, evaluate rules).
#include "red.hpp"
#include <cstring>
namespace scene {
using namespace ge;
struct Arm{const char*name;int route,rel,write;bool known;float need;};
// route 0 two means, 1 range. rel 0 tag score, 1 scene. write 0 native, 1 split, 2 split + move.
std::vector<Arm> arms={
 {"old",0,0,0,false,0},{"scene",1,1,2,false,0},
 {"-range",0,1,2,false,0},{"-scene",1,0,2,false,0},{"-write",1,1,0,false,0},{"-move",1,1,1,false,0},
 {"scene.m8",1,1,2,false,8},{"given",1,1,2,true,0},{"givenOld",0,0,0,true,0}};
extern double sigma;extern mt19937 nz;
inline float jit(){return sigma?1+float(normal_distribution<double>(0,sigma)(nz)):1.f;}
constexpr float S0=.875f;
inline float sg(int i){return i%4<2?1.f:-1.f;}
struct Net{
    Arm a; Head h; J u{}; float lo=1e9f,hi=-1e9f;
    alignlab::Synapse tag{alignlab::Tag0};
    int last[4]={-1,-1,-1,-1},now[4]={-1,-1,-1,-1},ref[4]={-1,-1,-1,-1},prev=-1;
    float w[6]={};bool made[6]={};
    bool fixed[4][4]={};
    long moved=0,wrote=0;
    Net(const Arm&a0,const Head&clear,const std::vector<J>&warm,int mid):a(a0),h(clear){
        u=unpack(h);
        for(auto&j:warm)span(j);
        if(a.known)for(int i=0;i<3;i++)if(i!=mid)fixed[i][mid]=fixed[mid][i]=true;
    }
    void span(const J&j){lo=min(lo,j[0]);hi=max(hi,j[0]);}
    int route(const J&j,int id)const{
        if(a.known)return id;
        if(!a.route)return bits(j,u);
        float d=2*j[0]-lo-hi,W=hi-lo;
        return int(d>0)+2*int(5*abs(d)>4*W);
    }
    bool prefers(int p,int q)const{          // one branch compares its own three contacts
        float v=w[Branch::edge(p,q)],best=-1e9f;
        for(int o=0;o<4;o++)if(o!=p&&o!=q&&made[Branch::edge(p,o)])best=max(best,w[Branch::edge(p,o)]);
        return best<-1e8f?v>0:v-best>a.need;
    }
    bool open(int p,int q)const{
        if(p==q)return true;
        if(a.known)return fixed[p][q];
        if(!a.rel)return tag.open(p,q);
        return made[Branch::edge(p,q)]&&(prefers(p,q)||prefers(q,p));
    }
    Scores read(Model&m,int p,int x,int g)const{
        Scores s=h.b;s[m.base.ask(x,g)]+=1;
        for(int y=0;y<4;y++){float t=0;for(int j=0;j<4;j++)if(open(p,j))for(int d=0;d<(j==p?12:8);d++)t+=sg(d)*S0*h.R[y][12*j+d];s[y]+=t;}
        return s;
    }
    void relate(int p,int y){
        if(!a.rel){tag.learn(p,y,false);return;}
        for(float&v:w)v*=2047.f/2048;
        if(now[p]>=0&&now[p]!=y)             // contradiction closes the scene
            for(int i=0;i<4;i++){ref[i]=now[i];now[i]=-1;}
        if(now[p]>=0)return;
        now[p]=y;
        for(int q=0;q<4;q++)if(q!=p&&now[q]>=0&&ref[q]>=0&&ref[p]>=0){
            int e=Branch::edge(p,q);made[e]=true;
            w[e]+=(now[p]!=ref[p])==(now[q]!=ref[q])?1.f:-1.f;
        }
    }
    void learn(Model&m,int g,const Pulse&v,int id,int y){
        int p=route(v.j,id);auto s=read(m,p,v.v.a.x,g);
        int k=p;
        if(a.write==2&&prev>=0&&prev!=p&&last[prev]>=0&&last[p]>=0&&last[prev]!=last[p]&&open(prev,p)){k=prev;moved++;}
        wrote++;
        for(int c=0;c<4;c++){
            float d=float(c==y)-s[c];
            if(!a.write){
                float z=d/32;h.b[c]+=z*jit();
                for(int j=0;j<4;j++)if(open(p,j))for(int i=0;i<(j==p?12:8);i++)h.R[c][12*j+i]+=z*sg(i)*S0*jit();
            }else{
                h.b[c]+=d*15/64*jit();
                for(int i=8;i<12;i++)h.R[c][12*p+i]+=sg(i)*d/8*jit();
                for(int i=0;i<8;i++)h.R[c][12*k+i]+=sg(i)*d*3/64*jit();
            }
        }
        adapt(u,v.j);span(v.j);
        if(!a.known)relate(p,y);
        last[p]=y;prev=p;
    }
    int answer(Model&m,int g,const Pulse&v,int id)const{
        auto s=read(m,route(v.j,id),v.v.a.x,g);return max_element(s.begin(),s.end())-s.begin();
    }
};
struct Out{bool all,se,pg[3];int p;};
Out judge(Model&m,const Task&t,const Net&c,const View&v,const Indices&ids,const int* want){
    int g=t.g[CHANGE];Out o{v.valid,true,{},-1};
    for(int j=0;j<3;j++){int id=ids[j];auto&q=v.in[id];int y=c.answer(m,g,q,id);
        bool ok=q.v.a.ok&&y==t.out[want[j]?3:0]&&v.tail[id][want[j]];
        o.pg[j]=ok;o.all&=ok;if(j<2)o.se&=ok;if(j==2)o.p=y==t.out[3]?1:y==t.out[0]?0:-1;}
    return o;
}
// Four worlds: A mid S common, B mid S exception, C mid E common, D mid E exception
const int W[4][3]={{1,1,1},{1,0,0},{1,1,0},{1,0,0}};
double sigma=0;bool nullHist=false;mt19937 nz(1);
struct Acc{double links=0,pre=0,sep=0,graph=0,ok[9]={},pair[9]={},one[9]={},acc[9]={};int n=0;double move=0;};
const char*pt[9]={"E1","E6","E24","mix6","mix12","mix24","free24","free64","Sonly6"};
void experiment(const Task&t,Mix mix,Layer layer,const Run&origin){
    auto run=origin;auto&m=run.m;int g=t.g[CHANGE];
    World env(t,mix,tests[layer.which],layer.gap);
    Schedule hidden(t.seed,layer,false),natural(t.seed,layer,true);
    mt19937 delay(t.seed+633423),suffix(t.seed+75437);
    if(layer.gap>=0)for(auto&gap:env.env.gaps)gap.pre=delay()&1?8:layer.gap;
    array<Lag,26> gaps{};for(auto&v:gaps)v={layer.gap<0?-1:int(suffix()&1?8:layer.gap),0};
    natural.gaps[0]=hidden.gaps[0];env.env.gaps[FN+N]=gaps[0];
    assert(hidden.gaps[0].pre==gaps[0].pre);
    warmJ.clear();
    Physical d(run,t,mix,env.env);auto warm=warmJ;assert(warm.size()==FN);
    map<Indices,redirect::FutureSE> se;map<Indices,vector<Future>> fu;
    Indices ix{0,1,2};
    do{se.try_emplace(ix,m,t,mix,d,ix,gaps);
       fu[ix].emplace_back(m,t,mix,d,ix,hidden);fu[ix].emplace_back(m,t,mix,d,ix,natural);
    }while(next_permutation(ix.begin(),ix.end()));
    View start;start.in=d.in;start.valid=d.ctrl;
    for(int j=0;j<3;j++)for(int b=0;b<2;b++){int y=t.out[b?3:0];start.tail[j][b]=continuation(m,t,y,afterG(m,d.in[j]),y);}
    const int zero[3]={0,0,0};
    for(auto&a:arms){
        Acc r;
        for(int inv:{0,1}){
            map<Indices,Net> bank;map<Indices,array<bool,3>> info;
            do{
                auto role=invert(ix);Net c(a,d.clear,warm,ix[1]);
                for(int j=0;j<N;j++){int x=env.env.x[j],word=j<H?((nullHist?env.nulls[j]:env.env.state[j])^(inv?7:0)):7;
                    c.learn(m,g,d.past[j],x,symbol(t,word,role[x]));}
                int b[3];for(int i=0;i<3;i++)b[i]=c.route(d.in[ix[i]].j,ix[i]);
                bool sep=b[0]!=b[1]&&b[1]!=b[2]&&b[0]!=b[2];
                bool graph=sep&&c.open(b[0],b[1])&&c.open(b[1],b[2])&&!c.open(b[0],b[2]);
                r.links+=(c.open(b[0],b[1])+c.open(b[1],b[2])+c.open(b[0],b[2]))/36.;
                info[ix]={judge(m,t,c,start,ix,zero).all,sep,graph};
                r.move+=double(c.moved)/c.wrote/12;
                bank.emplace(ix,c);
            }while(next_permutation(ix.begin(),ix.end()));
            for(auto&[ids,f]:se){
                Indices alt{ids[1],ids[0],ids[2]};
                auto&x=info[alt];auto&y=info[ids];r.n++;
                r.pre+=x[0]&&y[0];r.sep+=x[1]&&y[1];r.graph+=x[2]&&y[2];
                bool ok[9],pr[9];fill(ok,ok+9,x[0]&&y[0]);fill(pr,pr+9,true);
                auto mark=[&](int k,int w,const Net&c,const View&v,const int*want){
                    auto o=judge(m,t,c,v,ids,want);ok[k]&=o.all;bool hit=o.p==want[2];pr[k]&=hit;r.acc[k]+=hit/4.;r.one[k]+=o.all/4.;(void)w;};
                for(int w=0;w<4;w++){
                    const Net&base=bank.at(w<2?alt:ids);
                    {Net c=base;c.learn(m,g,f.visit[0],ids[0],t.out[3]);
                     for(int i=1;i<=24;i++){c.learn(m,g,f.visit[i],ids[1],t.out[W[w][1]?3:0]);
                        if(i==1||i==6||i==24){int k=i==1?0:i==6?1:2;mark(k,w,c,f.probeAt[k],W[w]);}}}
                    for(int z=0;z<2;z++){auto&s=z?natural:hidden;auto&ff=fu[ids][z];Net c=base;
                        for(int i=0;i<s.len;i++){int o=s.order[i];c.learn(m,g,ff.pulses[i],ids[o],t.out[W[w][o]?3:0]);
                            for(int p=0;p<11;p++)if(s.when[p]==i+1){int k=p==3?3:p==4?4:p==5?5:p==9?6:p==10?7:-1;if(k>=0)mark(k,w,c,ff.views[p],W[w]);}}}
                    // S alone: an unsupported change is provisionally shared with direct partners only
                    if(w==0||w==2){Net c=base;Pulse const* e=d.edit[ids[0]];for(int i=0;i<6;i++)c.learn(m,g,e[i],ids[0],t.out[3]);
                        View v;v.in=d.checks[ids[0]][0];v.valid=d.valid[ids[0]][0];
                        for(int j=0;j<3;j++)for(int b=0;b<2;b++){int y=t.out[b?3:0];v.tail[j][b]=continuation(m,t,y,afterG(m,v.in[j]),y);}
                        const int want[2][3]={{1,1,1},{1,1,0}};
                        auto o=judge(m,t,c,v,ids,want[w/2]);ok[8]&=o.all;pr[8]&=o.p==want[w/2][2];r.acc[8]+=(o.p==want[w/2][2])/2.;r.one[8]+=o.all/2.;}
                }
                for(int k=0;k<9;k++){r.ok[k]+=ok[k];r.pair[k]+=pr[k];}
            }
        }
        assert(r.n==12);
        cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<layer.name<<','<<a.name<<','<<r.pre/12<<','<<r.sep/12<<','<<r.graph/12<<','<<r.move<<','<<r.links;
        for(int k=0;k<9;k++)cout<<','<<r.ok[k]/12<<','<<r.pair[k]/12<<','<<r.one[k]/12<<','<<r.acc[k]/12;
        cout<<'\n';
    }
}
}
int main(int argc,char**argv){
    assert(argc>=3);setup();arm='L';mixedLeak=true;
    string only=argc>3?argv[3]:"";
    if(auto q=getenv("SIGMA"))scene::sigma=atof(q);
    scene::nullHist=getenv("NULLH");
    if(only=="head"){cout<<"seed,d,mix,env,arm,pre,sep,graph,move,links";for(auto p:scene::pt)for(auto q:{"ok","P","one","acc"})cout<<','<<p<<'_'<<q;cout<<'\n';return 0;}
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        if(only=="main"&&d)continue;
        scene::nz.seed(s*2+d);Task t(s,d);auto init=t;init.out[1]=t.out[0];auto base=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})
            for(int l:{4,3,5,6,7,0}){
                if(only=="main"&&(mix!=audit::noBB||l!=4))continue;
                scene::experiment(t,mix,ge::layers[l],base);}
    }
}
