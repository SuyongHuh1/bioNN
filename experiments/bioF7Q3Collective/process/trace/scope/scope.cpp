// Existing Q3 Run, H, K and Analog(3). No new state or learning rule.
#include "../context/base.inc"
static_assert(DIM==48);
constexpr int G6=6;
enum {A,P,Q,T,D,B,C,E,F,G,H,I};
using Seq=vector<int>;
struct World {
 int seed,w; bool blank;
 array<int,12> a{},right{};
 int y[6][2]{};
 Analog pre;
 World(int s,int sign,bool omit):seed(s),w(sign),blank(omit),pre(s,settings(),3){
    mt19937 rng(s+81201);
    iota(a.begin(),a.end(),0); shuffle(a.begin(),a.end(),rng);
    for(int k:{D,C,F,G,I,w>0?P:Q})right[k]=1;
    for(int g=0;g<6;g++){
      array<int,4> lab{0,1,2,3};shuffle(lab.begin(),lab.end(),rng);
      for(int j:{0,1})y[g][j]=lab[(g+j)%4];
    }
    for(int r=0;r<8;r++)for(int g=0;g<6;g++){
       array<int,12> ids{};iota(ids.begin(),ids.end(),0);
       shuffle(ids.begin(),ids.end(),rng);
       if(!blank)for(int k:ids)pre.see(a[k],g,y[g][right[k]]);
    }
    for(int k:{A,P,Q,T,D,E,F,G})pre.see(a[k],G6,1);
    for(int r=0;r<20;r++)pre.rest();
 }
 int recall(Analog& m)const{
    int n=0;for(int g=0;g<6;g++)for(int k=0;k<12;k++)
      n+=m.ask(a[k],g)==y[g][right[k]];
    return n;
 }
 Seq seq(int t)const{return t==1?Seq{P,D,Q,T}:Seq{Q,D,P,T};}
};
double dot(const State& f,const State& g){return inner_product(f.begin(),f.end(),g.begin(),0.);}
State diff(const State& x,const State& y){
 State ans{};for(int d=0;d<DIM;d++)ans[d]=x[d]-y[d];return ans;
}
State row(Analog& m,int i){
 State u;copy_n(m.u.begin()+i*DIM,DIM,u.begin());return u;
}
State prefix(Model& m,const World& o,const Seq& path){
 State z{};
 for(int k:path)m.step(o.a[k],G6,z);
 return z;
}
// Score meter. No feedback into learning. Check against actual Model::step.
struct Meter{double gap;int out;State f;};
Meter readout(Model& m,const World& o,const Seq& path,int k){
 State z=prefix(m,o,path);int a=o.a[k],old=m.base.ask(a,G6);
 const auto &head=m.h[G6];auto x=head.b;x[old]+=1;
 static const int S[3][4]={{1,1,-1,-1},{1,-1,1,-1},{1,-1,-1,1}};
 State f{};
 for(int d=0;d<DIM;d++)
   f[d]=S[a/4][d%4]*readX(d,m.base.u[DIM*a+d],z[d]);
 for(int v=0;v<4;v++)x[v]+=inner_product(f.begin(),f.end(),head.R[v].begin(),0.f);
 int win=m.step(a,G6,z);
 assert(win==max_element(x.begin(),x.end())-x.begin());
 return {x[2]-x[1],win,f};
}
struct Probes{
 Meter train,b,c,h,i,u,v;
 Probes(Run& r,const World& o,int t):
 train(readout(r.m,o,o.seq(t),A)),b(readout(r.m,o,{B,T},A)),
 c(readout(r.m,o,{C,T},A)),h(readout(r.m,o,{H,T},A)),
 i(readout(r.m,o,{I,T},A)),u(readout(r.m,o,{},B)),v(readout(r.m,o,{},C)){}
};
void testR(const World&o,Analog& pre,int t,string tag,bool erase,int nmax){
 Run r(pre,o.seed);
 auto& m=r.m;auto& a=o.a;
 Probes p(r,o,t);
 Seq s=o.seq(t);
 double rel=dot(diff(row(pre,a[Q]),row(pre,a[P])),diff(row(pre,a[B]),row(pre,a[C])));
 for(int n=0;n<=nmax;n++){
   if(n>0){
     State z=prefix(m,o,s);
     if(erase)z.fill(0);
     r.teach(a[A],G6,2,z);
   }
   if(n!=0&&n!=1&&n!=4&&n!=5&&n!=6&&n!=8&&n!=12&&n!=32)continue;
   Probes v(r,o,t);
   double db=v.b.gap-p.b.gap,dc=v.c.gap-p.c.gap;
   bool positive=o.w*t==1;
   int joint=(p.b.out==1&&p.c.out==1&&v.b.out==(positive?2:1)&&v.c.out==(positive?1:2));
   auto f=erase?readout(m,o,{},A).f:p.train.f;
   double den=1+dot(f,f),err=0;
   if(n==1&&p.train.out==1){
     for(auto pair: {make_pair(v.b,p.b),make_pair(v.c,p.c),make_pair(v.train,p.train)}){
       double dx=pair.first.gap-pair.second.gap;
       err=max(err,abs(dx-.2*(1+dot(pair.second.f,f))/den));
     }
     assert(err<2e-6);
   }
   assert(m.base.u==pre.u&&m.base.W==pre.W&&m.base.writes==pre.writes);
   cout<<o.seed<<','<<o.w<<','<<t<<','<<tag<<','<<n<<','<<db-dc<<','
       <<(v.h.gap-p.h.gap)-(v.i.gap-p.i.gap)<<','<<joint<<','<<db<<','<<dc<<','
       <<p.train.out<<','<<v.train.out<<','<<v.b.out<<','<<v.c.out<<','
       <<(v.u.gap-p.u.gap)-(v.v.gap-p.v.gap)<<','<<v.train.gap-p.train.gap
       <<','<<den<<','<<rel<<','<<err<<','<<r.m.base.ask(a[B],G6)<<','<<r.m.base.ask(a[C],G6)<<'\n';
 }
}
double shared(Analog&m,int i){
 float x[4];m.logits(i,G6,x);return x[2]-x[1];
}
void testW(const World&o,int t,string label,int mid,int late,bool erase,bool follow){
 auto &a=o.a;
 Analog prior=o.pre;
 int j=0;
 for(int k:o.seq(t)){prior.see(a[k],G6,2,j==2?mid:1);j++;}
 if(erase)for(auto&bank:prior.dest)bank.h.fill(0);
 Analog post=prior;
 post.see(a[A],G6,2,late);
 int pulses=post.pulses-prior.pulses;
 double err=0; int gates=0;
 float x[4];int old=prior.said(a[A],G6,x);
 bool mismatch=old!=2&&prior.gap(x,old)>=1.2f;
 if(mismatch){
    // Check increments directly, including spent flag and address recovery.
    int id=(G6*4+old)*4+2; auto bank=prior.dest[id];bank.advance(prior.now+late,false);
    double time=prior.last[a[A]][G6];
    double amount=(!time||prior.previous[a[A]*7+G6]==old)?1:-expm1(-(prior.now+late-time)/100);
    double expected=0;
    for(int d=0;d<DIM;d++){
       if(prior.u[a[A]*DIM+d]<.25||bank.h[d]+amount<2.6||prior.spent[id][d])continue;
       gates++;expected+=(old==1?.6:.3)*(prior.u[a[B]*DIM+d]-prior.u[a[C]*DIM+d]);
    }
    assert(gates==pulses);
    err=abs(expected-((shared(post,a[B])-shared(prior,a[B]))-(shared(post,a[C])-shared(prior,a[C]))));
    assert(err<1e-5);
 }
 int start[12];for(int k=0;k<12;k++)start[k]=prior.ask(a[k],G6);
 // No-event control advances the same clock without injecting any observation.
 double noWrite[12]{}; for(int k:{B,C,H,I})noWrite[k]=shared(prior,a[k]);
 prior.now+=late;
 for(int k:{B,C,H,I})assert(noWrite[k]==shared(prior,a[k]));
 auto record=[&](string tag,int naps){
    int ans[12];for(int k=0;k<12;k++)ans[k]=post.ask(a[k],G6);
    auto delta=[&](int k){return shared(post,a[k])-shared(prior,a[k]);};
    auto joint=[&](int b,int c){
       return start[A]==1&&start[b]==1&&start[c]==1&&ans[A]==2&&ans[b]==(o.w*t>0?2:1)&&ans[c]==1;};
    cout<<o.seed<<','<<o.w<<','<<t<<','<<tag<<','<<mid<<','<<delta(B)-delta(C)<<','
       <<delta(H)-delta(I)<<','<<joint(B,C)<<','<<delta(B)<<','<<delta(C)<<','
       <<start[A]<<','<<ans[A]<<','<<ans[B]<<','<<ans[C]<<','<<start[B]<<','<<start[C]
       <<','<<pulses<<','<<mismatch<<','<<err<<','<<joint(H,I)<<','<<o.recall(post)
       <<','<<o.recall(prior)<<','<<prior.ask(a[B],G6)<<','<<prior.ask(a[C],G6)
       <<','<<naps<<','<<late<<'\n';
 };
 record(label,0);
 if(follow){
   for(int j=0;j<5;j++){prior.rest();post.rest();}
   record(label+"5",5);
   if(label=="W"){
      testR(o,post,t,"both",false,1);
      testR(o,prior,t,"omit",false,1);
   }
 }
}
int main(int argc,char**argv){
 assert(argc==3);gate='K';setMode(-2);cout<<setprecision(10);
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++)for(int w:{-1,1})for(bool omit:{false,true}){
   World o(seed,w,omit);
   for(int t:{-1,1}){
     testR(o,o.pre,t,omit?"R0":"R",false,32);
     if(!omit)testR(o,o.pre,t,"Rz",true,32);
     if(omit)testW(o,t,"W0",32,1,false,true);
     else{
       for(int gap:{1,4,8,12,16,20,24,32,48,80})testW(o,t,"W",gap,1,false,gap==32);
       testW(o,t,"Wz",32,1,true,true);
       testW(o,t,"late",32,32,false,false);
     }
   }
 }
}
