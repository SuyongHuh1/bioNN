// Q3-Contact: every relation is learned by the two ends of one contact.
// Input cells, charges, F phase and the judge of successor commands are the repository's.
#include "red.hpp"
namespace contact {
using namespace ge;
// route 0 two means / 1 range. rel 0 tag score / 1 broadcast scene / 2 two-ended contact.
// gain scales the split write; 0 selects the original 1/32 write. move: shared part goes to the previous other branch.
struct Arm{const char*name;int route,rel;float gain;bool move,known;float K=1;};
// rel 3: same two-ended evidence, threshold moves with the change each contact has lived through
// rel 4: one-sided trace against the branch's own change rate (Q3-Self), same threshold
const vector<Arm> arms={{"contact",1,2,.4f,true,false},{"k6",1,3,.4f,true,false,6},{"k4",1,3,.4f,true,false,4},{"self1",1,4,.4f,true,false,1}};
inline float env_(const char*n,float d){auto p=getenv(n);return p?atof(p):d;}
const float FADE=env_("FADE",1.f/4096);
constexpr float R=128,TH=.1f,LEAK=.8f,C0=.875f;
double sigma=0;mt19937 nz(1);
inline float jit(){return sigma?1+float(normal_distribution<double>(0,sigma)(nz)):1.f;}
inline float sg(int i){return i%4<2?1.f:-1.f;}
// State of one contact: nothing here refers to a third branch, a path name or a clock.
struct Contact{int seen[2]={-1,-1},since[2]={-1,-1};float trace[2]={},w=0,P=0,V=0;
    void tick(){for(float&t:trace)t*=LEAK;}
    void fire(int i,int y){int j=1-i;
        // The other end changed while this end was silent. Did this end change as well?
        if(seen[i]>=0&&since[j]>=0&&since[j]!=seen[j]){w+=trace[i]*((y!=seen[i]?1.f:-1.f)-w)/R;float d=trace[i]*(y!=seen[i]?.5f:-.5f);P+=d-P*FADE;V+=d*d-V*FADE;}
        // since[] is the first symbol of the current run of visits, seen[] the latest one
        if(since[i]<0)since[i]=y;
        seen[i]=y;since[j]=-1;trace[i]=1;}
};
struct Net{
    Arm a;Head h;J u{};float lo=1e9f,hi=-1e9f;alignlab::Synapse tag{alignlab::Tag0};
    int last[4]={-1,-1,-1,-1},now[4]={-1,-1,-1,-1},ref[4]={-1,-1,-1,-1},prev=-1,cur=-1;
    float w[6]={};bool made[6]={};Contact k[6];int lead[6]={-1,-1,-1,-1,-1,-1};float tr[4]={},rate[4]={.5f,.5f,.5f,.5f},P[6]={},V[6]={};bool fixed[4][4]={};
    Net(const Arm&a0,const Head&clear,const vector<J>&warm,int mid):a(a0),h(clear){u=unpack(h);for(auto&j:warm)span(j);
        if(a.known)for(int i=0;i<3;i++)if(i!=mid)fixed[i][mid]=fixed[mid][i]=true;}
    void span(const J&j){lo=min(lo,j[0]);hi=max(hi,j[0]);}
    int route(const J&j,int id)const{if(a.known)return id;if(!a.route)return bits(j,u);
        float d=2*j[0]-lo-hi,W=hi-lo;return int(d>0)+2*int(5*abs(d)>4*W);}
    bool pick(int p,int q)const{float v=w[Branch::edge(p,q)],b=-1e9f;for(int o=0;o<4;o++)if(o!=p&&o!=q&&made[Branch::edge(p,o)])b=max(b,w[Branch::edge(p,o)]);return b<-1e8f?v>0:v>b;}
    bool open(int p,int q)const{if(p==q)return true;if(a.known)return fixed[p][q];int e=Branch::edge(p,q);
        return !a.rel?tag.open(p,q):a.rel==3?k[e].P>0&&k[e].P*k[e].P>a.K*k[e].V:a.rel==4?P[e]>0&&P[e]*P[e]>a.K*V[e]:a.rel==1?made[e]&&(pick(p,q)||pick(q,p)):k[e].w>TH;}
    Scores read(Model&m,int p,int x,int g)const{Scores s=h.b;s[m.base.ask(x,g)]+=1;bool o[4];for(int j=0;j<4;j++)o[j]=open(p,j);
        for(int y=0;y<4;y++){float t=0;for(int j=0;j<4;j++)if(o[j])for(int d=0;d<(j==p?12:8);d++)t+=sg(d)*C0*h.R[y][12*j+d];s[y]+=t;}return s;}
    void relate(int p,int y){
        if(!a.rel){tag.learn(p,y,false);return;}
        if(a.rel==4){bool e=last[p]>=0&&last[p]!=y;
            if(last[p]>=0){for(int q=0;q<4;q++)if(q!=p&&tr[q]>0){int c=Branch::edge(p,q);float d=tr[q]*(e-rate[p]);P[c]+=d-P[c]*FADE;V[c]+=d*d-V[c]*FADE;}
                rate[p]+=(e-rate[p])/64;}
            for(float&t:tr)t*=.5f;tr[p]=e;return;}
        if(a.rel>=2){for(auto&c:k)c.tick();for(int q=0;q<4;q++)if(q!=p)k[Branch::edge(p,q)].fire(p<q?0:1,y);return;}
        for(float&v:w)v*=2047.f/2048;
        if(now[p]>=0&&now[p]!=y)for(int i=0;i<4;i++){ref[i]=now[i];now[i]=-1;}
        if(now[p]>=0)return;now[p]=y;
        for(int q=0;q<4;q++)if(q!=p&&now[q]>=0&&ref[q]>=0&&ref[p]>=0){int e=Branch::edge(p,q);made[e]=true;w[e]+=(now[p]!=ref[p])==(now[q]!=ref[q])?1.f:-1.f;}}
    void learn(Model&m,int g,const Pulse&v,int id,int y){
        int p=route(v.j,id);auto s=read(m,p,v.v.a.x,g);if(p!=cur){prev=cur;cur=p;}
        int to=p;if(a.move&&prev>=0&&last[prev]>=0&&last[p]>=0&&last[prev]!=last[p]&&open(prev,p)&&(a.rel==1||lead[Branch::edge(prev,p)]==prev))to=prev;
        // which end left the other: one bit at the contact, set by the end that moved
        if(last[p]>=0&&last[p]!=y)for(int q=0;q<4;q++)if(q!=p&&last[q]!=y)lead[Branch::edge(p,q)]=p;
        for(int c=0;c<4;c++){float d=float(c==y)-s[c];
            if(!a.gain){float z=d/32;h.b[c]+=z;for(int j=0;j<4;j++)if(open(p,j))for(int i=0;i<(j==p?12:8);i++)h.R[c][12*j+i]+=z*sg(i)*C0;}
            else{d*=a.gain;h.b[c]+=d*15/64*jit();for(int i=8;i<12;i++)h.R[c][12*p+i]+=sg(i)*d/8*jit();for(int i=0;i<8;i++)h.R[c][12*to+i]+=sg(i)*d*3/64*jit();}}
        adapt(u,v.j);span(v.j);if(!a.known)relate(p,y);last[p]=y;}
    int answer(Model&m,int g,const Pulse&v,int id)const{auto s=read(m,route(v.j,id),v.v.a.x,g);return max_element(s.begin(),s.end())-s.begin();}
};
enum{CHAIN,PAIR,NONE,TRI};
struct Visits{vector<int>x,w;};
Visits history(const Task&t,int which,int str,int mult){
    Visits o;vector<int>st{0};mt19937 g(t.seed*13+str*101+55),vis(t.seed+991177),tm(t.seed+772133),as(t.seed+260717);
    if(str==CHAIN)for(int k=0;k<mult;k++){auto p=itinerary(t.seed+k*1000003,true);st.insert(st.end(),p.begin()+1,p.end());}
    else for(int i=0;i<512*mult;i++){int b=g()%8;if(str==PAIR){b&=5;int a=b&1;b|=((g()%4)?a:!a)<<1;}if(str==TRI)b=g()%2?(g()%2?7:0):int(g()%8);st.push_back(st.back()^b);}
    double pr[3]={1/3.,1/3.,1/3.};if(which==5||which==7){pr[0]=.1;pr[1]=.3;pr[2]=.6;shuffle(pr,pr+3,as);}
    bool jump=which==2||which==3,stick=which==6||which==7;int F=st.size(),pm[3]={0,1,2};
    for(int f=0;f<F;f++){int q=f;if(jump&&f%2&&f+1<F)q=f-1+2*int(tm()%2);if(which==0)shuffle(pm,pm+3,vis);
        for(int j=0;j<3;j++){double a=vis()/4294967296.,b=vis()/4294967296.;int v=a<pr[0]?0:a<pr[0]+pr[1]?1:2;
            if(which==0)v=pm[j];if(stick&&o.x.size()&&b<.85)v=o.x.back();o.x.push_back(v);o.w.push_back(st[q]);}}
    return o;}
struct Stream{vector<Pulse>p;map<int,View>at;};
const int W[4][3]={{1,1,1},{1,0,0},{1,1,0},{1,0,0}};
const char*pt[]={"once","S3E3","S3E6","S3E24","mix12","mix24","slip","free64","slip12"};
constexpr int NP=9;
void experiment(const Task&t,Mix mix,Layer L,const Run&origin,const vector<int>&mults){
    auto run=origin;auto&m=run.m;int g=t.g[CHANGE];
    World env(t,mix,tests[L.which],L.gap);mt19937 dl(t.seed+633423),gp(t.seed+75437),od(t.seed+41);
    if(L.gap>=0)for(auto&x:env.env.gaps)x.pre=dl()&1?8:L.gap;
    warmJ.clear();Physical d(run,t,mix,env.env);auto warm=warmJ;
    auto gap=[&]{return Lag{L.gap<0?-1:int(gp()&1?8:L.gap),0};};
    for(int str=0;str<4;str++){
        auto hist=history(t,L.which,str,mults.back());State carry=afterG(m,d.past.back());bool ctrl=d.ctrl;
        vector<Pulse>past;for(int x:hist.x){auto v=arrive3(m,t,kinds[mix][x],carry,gap(),ctrl);carry=afterG(m,v);past.push_back(v);}
        vector<map<Indices,array<Net,2>>> bank(arms.size());
        Indices ix{0,1,2};
        for(size_t a=0;a<arms.size();a++)do{Net n(arms[a],d.clear,warm,ix[1]);bank[a].emplace(ix,array<Net,2>{n,n});}while(next_permutation(ix.begin(),ix.end()));
        size_t k=0;
        for(int mult:mults){
            size_t end=513*3+size_t(mult-1)*1536;
            for(;k<end;k++)for(size_t a=0;a<arms.size();a++)for(auto&[r,n]:bank[a]){auto role=invert(r);
                for(int inv:{0,1})n[inv].learn(m,g,past[k],hist.x[k],symbol(t,hist.w[k]^(inv?7:0),role[hist.x[k]]));}
            // settle on the old answers, then branch into the tests
            State z=afterG(m,past[k-1]);vector<pair<int,Pulse>>tail;
            for(int i=0;i<96;i++){int x=od()%3;auto v=arrive3(m,t,kinds[mix][x],z,gap(),ctrl);z=afterG(m,v);tail.push_back({x,v});}
            View start;auto g0=gap();start.capture(m,t,mix,z,g0,ctrl);
            auto make=[&](const Indices&ids,vector<int>order,vector<int>marks){Stream s;State q=z;Lag now=g0;bool ok=ctrl;
                for(size_t i=0;i<order.size();i++){auto v=arrive3(m,t,kinds[mix][ids[order[i]]],q,now,ok);s.p.push_back(v);q=afterG(m,v);now=gap();
                    if(count(marks.begin(),marks.end(),int(i+1)))s.at[i+1].capture(m,t,mix,q,now,ok);}return s;};
            vector<int>o1(27,1),o2{0,0,0},o3{0,0,0};o1[0]=o1[1]=o1[2]=0;
            for(int i=0;i<24;i++)o2.push_back(od()%2);for(int i=0;i<64;i++)o3.push_back(od()%3);
            auto o4=o2;o4.push_back(0);for(int i=0;i<12;i++)o4.push_back(od()%2);
            map<Indices,array<Stream,4>> st;ix={0,1,2};
            if(str==CHAIN)do st.emplace(ix,array<Stream,4>{make(ix,o1,{1,6,9,27}),make(ix,o2,{15,27}),make(ix,o3,{67}),make(ix,o4,{28,40})});while(next_permutation(ix.begin(),ix.end()));
            for(size_t a=0;a<arms.size();a++){
                double pre=0,sep=0,graph=0,both=0,ok[NP]={},links=0,wrong=0;
                map<Indices,array<Net,2>> set=bank[a];map<Indices,array<array<bool,2>,2>> good;
                for(auto&[r,n]:set)for(int inv:{0,1}){auto&c=n[inv];
                    for(auto&[x,v]:tail)c.learn(m,g,v,x,t.out[0]);
                    bool p0=start.valid;for(int i=0;i<3;i++)p0&=c.answer(m,g,start.in[i],i)==t.out[0]&&start.tail[i][0];
                    int b[3];for(int i=0;i<3;i++)b[i]=c.route(start.in[r[i]].j,r[i]);
                    bool s=b[0]!=b[1]&&b[1]!=b[2]&&b[0]!=b[2];bool e[3]={c.open(b[0],b[1]),c.open(b[1],b[2]),c.open(b[0],b[2])};
                    const bool want[4][3]={{1,1,0},{1,0,0},{0,0,0},{1,1,1}};bool gr=s;
                    for(int i=0;i<3;i++){gr&=e[i]==want[str][i];links+=s&&e[i]&&want[str][i];wrong+=s&&e[i]&&!want[str][i];}
                    pre+=p0;sep+=s;graph+=gr;good[r][inv]={p0,gr};}
                if(str==CHAIN)for(int inv:{0,1})for(auto&[ids,ss]:st){Indices alt{ids[1],ids[0],ids[2]};
                    both+=good[alt][inv][1]&&good[ids][inv][1];bool base=good[alt][inv][0]&&good[ids][inv][0];bool hit[NP];fill(hit,hit+NP,base);
                    auto judge=[&](const Net&c,const View&v,const int*w,int nj=3){bool r=v.valid;for(int j=0;j<nj;j++){int id=ids[j];
                        r&=v.in[id].v.a.ok&&c.answer(m,g,v.in[id],id)==t.out[w[j]?3:0]&&v.tail[id][w[j]];}return r;};
                    const int zero[3]={};
                    for(int w=0;w<4;w++){const Net&b=set.at(w<2?alt:ids)[inv];
                        {Net c=b;for(int i=0;i<27;i++){c.learn(m,g,ss[0].p[i],ids[o1[i]],t.out[W[w][o1[i]]?3:0]);if(i==0)hit[0]&=judge(c,ss[0].at[1],zero);
                            if(i==5)hit[1]&=judge(c,ss[0].at[6],W[w]);if(i==8)hit[2]&=judge(c,ss[0].at[9],W[w]);if(i==26)hit[3]&=judge(c,ss[0].at[27],W[w]);}}
                        {Net c=b;for(int i=0;i<27;i++){c.learn(m,g,ss[1].p[i],ids[o2[i]],t.out[W[w][o2[i]]?3:0]);if(i==14)hit[4]&=judge(c,ss[1].at[15],W[w]);if(i==26)hit[5]&=judge(c,ss[1].at[27],W[w]);}}
                        {Net c=b;for(int i=0;i<67;i++)c.learn(m,g,ss[2].p[i],ids[o3[i]],t.out[W[w][o3[i]]?3:0]);hit[7]&=judge(c,ss[2].at[67],W[w]);}
                        {Net c=b;for(int i=0;i<40;i++){c.learn(m,g,ss[3].p[i],ids[o4[i]],t.out[(i!=27&&W[w][o4[i]])?3:0]);if(i==27)hit[6]&=judge(c,ss[3].at[28],W[w],2);if(i==39)hit[8]&=judge(c,ss[3].at[40],W[w]);}}}
                    for(int i=0;i<NP;i++)ok[i]+=hit[i];}
                cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<L.name<<','<<str<<','<<mult<<','<<arms[a].name<<','<<pre/12<<','<<sep/12<<','<<graph/12<<','<<both/12<<','<<links/12<<','<<wrong/12;
                for(double v:ok)cout<<','<<v/12;cout<<'\n';
            }
        }
    }
}
}
int main(int argc,char**argv){
    assert(argc>=6);setup();arm='L';mixedLeak=true;
    if(string(argv[3])=="head"){cout<<"seed,d,mix,env,structure,mult,arm,pre,sep,graph,both,links,wrong";for(auto p:contact::pt)cout<<','<<p;cout<<'\n';return 0;}
    // args: first last mix(-1 all) layer maxmult
    if(auto q=getenv("SIGMA"))contact::sigma=atof(q);
    int mx=atoi(argv[3]),l=atoi(argv[4]),M=atoi(argv[5]);vector<int>mu;for(int i=1;i<=M;i*=2)if(i!=2)mu.push_back(i);
    if(getenv("LASTONLY"))mu={M};
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++){contact::nz.seed(s);Task t(s,0);auto init=t;init.out[1]=t.out[0];auto base=initial(init);
        for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})if(mx<0||int(mix)==mx)contact::experiment(t,mix,ge::layers[l],base,mu);}
}
