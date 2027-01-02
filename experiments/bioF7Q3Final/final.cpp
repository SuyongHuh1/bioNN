// Q3-Final: Q3-Join (../bioF7Q3Join/join.cpp) plus contacts between cues that learn who changes together. Everything added is between the two marks.
// Q3-Join: Q3-Vec's shared cells and its writing rule (gather beside the contact, write whole pulses, and before the rest empties the capacitor write what is left as one pulse with that chance), with Q3's direct contacts and Q3's race in place of the two parts that were still formulas.
#include <bits/stdc++.h>
using namespace std;
struct Knob{ float D,lr,ud,wd,co,let,dn,up,fade,U,R,pool,gate,hold,hum,flush, race,margin,jit,half,sureg, own,grain,down,theta,back,backg,age, dev,lev,nu,nd,skew,c2c,d2d,off,offs,rho, bias,vg,slip,beta,free,wander,readb, act,all, skip, shock, sure_, wipe, rel, relR, relth, rell, share, move, revive, surety, doubt, usual; };      // act 1: only the cells that are on fade; 2: and the same cost is charged to u. all: on top of it, a fade of every contact of the situation. skip: the chance that a night passes over a record already handed on. shock: the contacts that spoke for a wrong answer fade by how wrong it was, in all cells. wipe: the same by plain erasing pulses on the whole line, as many as how sure it was
enum{V=4};
struct Net{ Knob k; int A,G,D; mt19937 r; normal_distribution<float> N{0,1}; vector<float> u,gu,zu,ou,au,W,gw,ow,aw; 
  struct Rec{ int val=-1,str=0; bool gone=false; float w=0,lit=0; float c[V]={0,0,0,0}; bool lived=false; float Y=1,rate=.1f; bool has()const{return val>=0;} int best()const{ int b=-1; float t=0; for(int v=0;v<V;v++) if(c[v]>t) t=c[v],b=v; return b; } }; vector<Rec> m; vector<int> list_; double writes=0,ownw=0,passes=0,fixes=0; float bi[V]={0,0,0,0},g0[V]={1,1,1,1},g1[V]={1,1,1,1};
  float un(){ return (r()>>8)/16777216.f; }
  Net(int A_,int G_,int seed,Knob k_):k(k_),A(A_),G(G_),D((int)k_.D),r(seed*2654435761u+11){ u.resize(A*D); W.resize(G*V*D); m.resize(A*G); for(auto&x:u) x=fabs(.3f*N(r)); for(auto&x:W) x=.3f*N(r); for(int v=0;v<V;v++){ if(k.bias>0) bi[v]=k.bias*N(r); if(k.vg>0) g0[v]=1+k.vg*N(r),g1[v]=1+k.vg*N(r); } for(auto&q:m) q.rate=k.wander>0&&k.dev?min(.5f,max(.02f,k.fade*(1+k.wander*N(r)))):k.fade;
    if(k.dev){ gu=zu=ou=au=u; gw.assign(2*W.size(),0); ow=gw; aw.assign(W.size(),0); for(size_t i=0;i<u.size();i++) gu[i]=min(1.f,u[i]/k.U),zu[i]=max(.2f,1+k.d2d*N(r)),ou[i]=k.off*k.d2d*N(r),au[i]=0,ru(i); size_t n=W.size(); for(size_t i=0;i<n;i++){ gw[i]=min(1.f,max(0.f,W[i]/k.R)); gw[n+i]=min(1.f,max(0.f,-W[i]/k.R)); ow[i]=k.off*k.d2d*N(r); ow[n+i]=k.off*k.d2d*N(r); rw(i); } } }
  void ru(size_t i){ u[i]=max(0.f,k.U*(gu[i]*(1-k.off)+ou[i])); } void rw(size_t i){ size_t n=W.size(); W[i]=k.R*((gw[i]-gw[n+i])*(1-k.off)+ow[i]-ow[n+i]); }
  float spread(){ return sqrt(k.c2c*k.c2c+k.offs*k.offs); }
  void ver(float&w,int p){ writes++; w=min(1.f,max(0.f,w+p/k.lev+spread()*N(r))); }      // cut at a reference: even steps, the spread of the last pulse stays
  void raw(float&w,int p,float z){ writes++; float q=abs(p)*z/k.lev,v=p>0?k.nu:k.nd,a=max(.01f,fabs(v)),c=1-exp(-a); if(p>0) w=(1-(1-w*c)*exp(-a*q))/c; else if(v<0) w=1-(1-(1-(1-w)*c)*exp(-a*q*k.skew))/c; else w=(1-(1-w*c)*exp(a*q*k.skew))/c; w=min(1.f,max(0.f,w+k.c2c*sqrt((float)abs(p))*N(r))); }
  void word(size_t i,int p){ size_t n=W.size(); float&P=gw[i],&M=gw[n+i]; if(p>0){ if(M>.5f/k.lev) ver(M,-p); else ver(P,p); } else { if(P>.5f/k.lev) ver(P,p); else ver(M,-p); } rw(i); }
  // my own contact: the same device and the same rule, a part of a pulse is a chance of a pulse
  void mine(float&w,float d){ if(!k.dev){ w=min(1.f,max(0.f,w+d)); return; } float n=fabs(d)*k.lev; int p=(int)n; if(un()<n-p) p++; if(!p) return; ownw++; w=min(1.f,max(0.f,w+(d>0?1:-1)*p/k.lev+spread()*N(r))); }
  void logits(int a,int g,float*x,bool clean=false){ float s=1; float*ua=&u[a*D]; if(k.dev){ float t=0; for(int d=0;d<D;d++) t+=gu[a*D+d]*(1-k.off)+k.off; s=1+k.rho*t; } for(int v=0;v<V;v++){ float t=0,*w=&W[(g*V+v)*D]; for(int d=0;d<D;d++) t+=w[d]*ua[d]; x[v]=t/s; if(!clean){ x[v]+=bi[v]; if(k.slip>0) x[v]+=k.slip*N(r); } } }
  static void soft(float*x){ float t=*max_element(x,x+V),s=0; for(int v=0;v<V;v++) s+=x[v]=exp(x[v]-t); for(int v=0;v<V;v++) x[v]/=s; }
  static float gap(const float*x,int y){ float t=-1e9; for(int v=0;v<V;v++) if(v!=y) t=max(t,x[v]); return x[y]-t; }
  void learn(int a,int g,int y,float scale){ passes++; float x[V],e[V]={0,0,0,0}; logits(a,g,x);
    if(k.race){ float z[V]; for(int v=0;v<V;v++) z[v]=x[v]+k.jit*N(r); int s=max_element(z,z+V)-z; float q=gap(z,y); if(k.race>1){ float c=min(1.f,max(0.f,.5f-k.half*q)); if(c<k.gate) return; int o=-1; for(int v=0;v<V;v++) if(v!=y&&(o<0||z[v]>z[o])) o=v; e[y]=c; e[o]=-c; }      // the time between the two arrivals, as a charge that saturates
    else if(q>=k.margin) return; else if(s==y){ int o=-1; for(int v=0;v<V;v++) if(v!=y&&(o<0||z[v]>z[o])) o=v; e[y]=k.half; e[o]=-k.half; } else e[y]=1,e[s]=-1; }      // two arrivals: which line came first, and did the right one lead by enough
    else { if(k.beta!=1) for(int v=0;v<V;v++) x[v]*=k.beta; soft(x); for(int v=0;v<V;v++) e[v]=-x[v]*g0[v]; e[y]+=g1[y]; if(k.gate>0&&e[y]<k.gate) return; }
    fixes++; if(k.wipe>0) for(int v=0;v<V;v++) if(v!=y&&-e[v]>k.sure_){ float q=k.wipe*(-e[v]-k.sure_)*scale; size_t n=W.size(); for(int d=0;d<D;d++){ size_t j=(g*V+v)*D+d; if(!k.dev){ float&w_=W[j]; w_=w_>0?max(0.f,w_-q*k.R):min(0.f,w_+q*k.R); continue; } int p=(int)(q*k.lev+.5f); if(!p) break; for(size_t i:{j,n+j}) if(gw[i]>0) raw(gw[i],-min(p,(int)k.lev),max(.2f,1+k.d2d*N(r))); rw(j); } } float lr=k.lr*scale; vector<float> du(D,0),dw(V*D); float*ua=&u[a*D],*w=&W[g*V*D]; for(int v=0;v<V;v++) if(e[v]!=0) for(int d=0;d<D;d++) du[d]+=e[v]*w[v*D+d]; for(int v=0;v<V;v++) for(int d=0;d<D;d++) dw[v*D+d]=lr*(e[v]*ua[d]-((k.act>0?k.wd*ua[d]+k.all:k.wd)+k.shock*max(0.f,-e[v]-k.sure_))*w[v*D+d]); if(k.act>1) for(int v=0;v<V;v++) for(int d=0;d<D;d++) du[d]-=.5f*k.wd*w[v*D+d]*w[v*D+d];
    for(int d=0;d<D;d++) du[d]=lr*(du[d]-k.ud*ua[d]-k.co);
    if(!k.dev){ for(int i=0;i<V*D;i++) w[i]+=dw[i]; for(int d=0;d<D;d++) ua[d]=max(0.f,ua[d]+du[d]); return; }
    for(int i=0;i<V*D;i++){ size_t j=g*V*D+i; float q=aw[j]+dw[i]/k.R*k.lev*(1+k.hum*N(r)); int p=fabs(q)>=k.pool?(int)q:0; aw[j]=q-p; if(p) word(j,p); }
    for(int d=0;d<D;d++){ size_t j=a*D+d; float q=au[j]+du[d]/k.U*k.lev*(1+k.hum*N(r)); if(gu[j]<=0) q=max(q,0.f); int p=fabs(q)>=k.pool?(int)q:0; au[j]=q-p; if(p) raw(gu[j],p,zu[j]),ru(j); } }
  int said(int a,int g,float*x){ logits(a,g,x); return max_element(x,x+V)-x; }
  bool sure(float*x,int y){ if(k.free>0) return gap(x,y)>=k.free; if(k.race) return gap(x,y)>=k.sureg; float p[V]; memcpy(p,x,sizeof p); soft(p); return p[y]>k.let; }
  int word_of(Rec&q){ return k.own>=2?q.best():q.val; }
  float put(float w,float d){ if(!k.dev) return min(1.f,max(0.f,w+d)); ownw++; return min(1.f,max(0.f,w+(d>0?1:-1)*nearbyint(fabs(d)*k.lev)/k.lev+spread()*N(r))); }
  float was[V],before_=0; int held_=-1;
  void event(int a,int g,int y){ if(k.revive>0&&m[a*G+g].gone){ float x[V]; held_=said(a,g,x); before_=gap(x,held_); } learn(a,g,y,1); if(k.own==4){ Rec&q=m[a*G+g]; float x[V]; int b=q.best(); bool held=b>=0&&q.c[b]>.2f; if(held||!q.lived||said(a,g,x)!=y){ bool nw=q.c[y]<=.2f; for(int v=0;v<V;v++){ if(v==y) q.c[v]=put(q.c[v],.4f); else if(q.c[v]>.05f) q.c[v]=put(q.c[v],-.4f); } if(nw) q.Y=1; } if(!q.lived) q.lived=true,list_.push_back(a*G+g); q.lit=1; return; } Rec&q=m[a*G+g]; if(!q.lived) q.lived=true,list_.push_back(a*G+g); q.lit=1; float x[V];
    if(k.own>=2){ if(k.revive>0&&q.gone&&held_!=y){ q.gone=false; memset(q.c,0,sizeof q.c); q.c[held_]=k.revive*min(1.f,max(0.f,before_/(k.surety*k.free))); memcpy(was,q.c,sizeof was); } /* how sure the cells were before I spoke: others who already said it have lowered it */ if(q.gone){ if(said(a,g,x)!=y) q.gone=false,mine(q.c[y],k.grain); } else { mine(q.c[y],k.grain); for(int v=0;v<V;v++) if(v!=y&&q.c[v]>0){ mine(q.c[v],-k.down); if(q.c[v]<.1f) q.c[v]=0; } } return; }
    int was=q.val; if(q.gone){ if(said(a,g,x)!=y) q.gone=false,q.val=y,q.str=1; } else if(q.val>=0){ if(q.val==y) q.str=min(3,q.str+1); else if(--q.str<=0) q.val=y,q.str=1; } else q.val=y,q.str=1; if(q.val>=0&&q.val!=was) q.w=1; }
  void night(){ vector<float> top(G,0); for(int i:list_) top[i%G]=max(top[i%G],m[i].lit); vector<int> o=list_; shuffle(o.begin(),o.end(),r); float x[V]; float hm=k.wander>0&&k.dev?.05f:0;
    if(k.own==4){ vector<char> held(m.size(),0); for(int i:list_){ int b=m[i].best(); held[i]=b>=0&&m[i].c[b]>.2f; } for(int i:o){ auto&q=m[i]; int a=i/G,g=i%G; float z=min(1.f,q.lit/max(top[g],1e-9f)*(1+hm*N(r))); int y=held[i]?q.best():said(a,g,x); if(y<0) continue; learn(a,g,y,max(0.f,z)); }
      for(int i:list_) if(held[i]){ auto&q=m[i]; int a=i/G,g=i%G,y=q.best(); if(y<0) continue; logits(a,g,x); float d=gap(x,y); bool same=d>0; if((same&&q.Y>0)||(!same&&q.Y<1)) q.Y=put(q.Y,same?-k.dn:k.up); if(d>=k.free) memset(q.c,0,sizeof q.c); } }
    else {
    for(int i:o){ auto&q=m[i]; if(k.skip>0&&q.gone&&un()<k.skip) continue; int a=i/G,g=i%G; int y=q.gone?said(a,g,x):word_of(q); if(y<0) continue; float z=k.age?max(0.f,min(1.f,q.lit/top[g]*(1+hm*N(r)))):1; if(k.doubt>0&&!q.gone){ float s1=0; for(int v=0;v<V;v++) if(v!=y) s1=max(s1,q.c[v]); z*=1-k.doubt*s1/max(q.c[y],1e-6f); if(z<.02f) continue; } learn(a,g,y,z); }
    for(int i:list_){ auto&q=m[i]; int a=i/G,g=i%G,y=word_of(q); int s=said(a,g,x); if(q.gone){ if(k.back>0&&gap(x,s)<k.backg) q.gone=false,memset(q.c,0,sizeof q.c),q.c[s]=k.back; continue; } if(y<0) continue; bool same=s==y;
      if(k.own>=2){ if(k.own==3) mine(q.c[y],same?-k.dn:k.up); if(same&&sure(x,y)) memset(q.c,0,sizeof q.c),q.gone=true; else if(q.c[y]<.05f&&k.own==3) q.c[y]=.05f; }
      else { q.w=same?max(0.f,q.w-k.dn):min(1.f,q.w+k.up); if(same&&sure(x,y)) q.val=-1,q.str=0,q.w=0,q.gone=true; } } }
    for(int i:list_) m[i].lit*=1-m[i].rate;
    if(k.dev){ if(k.flush>0){ for(size_t i=0;i<aw.size();i++) if(fabs(aw[i])>=k.flush&&un()<fabs(aw[i])) word(i,aw[i]>0?1:-1); for(size_t i=0;i<au.size();i++) if(fabs(au[i])>=k.flush&&un()<fabs(au[i])) raw(gu[i],au[i]>0?1:-1,zu[i]),ru(i); fill(aw.begin(),aw.end(),0); fill(au.begin(),au.end(),0); } for(auto&x_:aw) x_*=k.hold; for(auto&x_:au) x_*=k.hold; } }
  // ---- added: contacts between cues
  // Each record keeps its last word and when it last spoke, last changed, and last spoke before that change (leaking traces on a chip). A pair keeps one conductance, shared by all situations.
  struct Mark{ int far=-1,since=0,y=-1,act=-1,chg=-1,before=-1; }; vector<Mark> t_; vector<int> tick; vector<float> tie,usual_,rate_; double votes=0,passed=0;
  float&bond(int a,int b){ return tie[a<b?a*A+b:b*A+a]; }
  bool linked(int a,int b){ return a!=b&&bond(a,b)>k.relth; }
  void wake(int a,int g){ Rec&q=m[a*G+g]; if(!q.gone) return; float x[V]; int s=said(a,g,x); q.gone=false; memset(q.c,0,sizeof q.c); q.c[s]=1; }      // an emptied contact gets back what the cells say, then is corrected like any other
  void meet(int a,int g,int y){
    if(k.rel<=0&&k.revive<=0){ event(a,g,y); return; }
    if(t_.empty()){ t_.resize(A*G); tick.assign(G,0); tie.assign(A*A,0); usual_.assign(A,k.usual!=0?1-1.f/V:.5f); rate_.assign(A,0); }
    int now=++tick[g]; Mark&me=t_[a*G+g]; bool moved=me.y>=0&&me.y!=y;
    int from=a;
    if(k.rel>0){
      if(k.move>0&&me.y>=0){ int late=me.chg; for(int b=0;b<A;b++) if(linked(a,b)){ Mark&o=t_[b*G+g]; if(o.y>=0&&o.y!=me.y&&o.chg>late) late=o.chg,from=b; } }      // of the partners I differ from, the one that left last, if after me: what I learn now goes to its neighbours
      if(me.y>=0){ float w=pow(k.rell>0?k.rell:pow(.8f,3.f/A),(float)(now-me.act-1)); for(int b=0;b<A;b++) if(b!=a){ Mark&o=t_[b*G+g]; if(o.before>me.act){ votes++; float&x=bond(a,b); float h=usual_[a]; h=min(.95f,max(.05f,h)); x+=w*((moved-h)/(2*h*(1-h))-x)/k.relR; if(k.dev&&k.c2c>0) x=min(1.f,max(-1.f,x+w/k.relR*k.c2c*k.lev*.5f*N(r))); } } } }
    if(k.usual>0){ if(me.far<0) me.far=y,me.since=0; else if(++me.since>=8){ rate_[a]+=1; usual_[a]+=((me.far!=y)-usual_[a])/min(2048.f,rate_[a]+8); if(me.since>=16) me.far=y,me.since=0; } }      // how often two of my words far apart differ by chance: kept per cue, one old word per record
    Rec&q=m[a*G+g]; float x[V]; memcpy(was,q.c,sizeof was); bool spoke=q.gone&&k.revive<=0; int old_=spoke?said(a,g,x):-1;
    event(a,g,y);
    if(k.rel>0){ float gain=max(0.f,q.c[y]-was[y]),loss=0; for(int v=0;v<V;v++) if(v!=y) loss+=max(0.f,was[v]-q.c[v]);      // what goes out is one word and how much I really moved
      if(spoke&&!q.gone&&old_!=y) loss=1;      // my contact was empty, but the cells were saying the old word for me in full
      if(gain+loss>1e-6f) for(int b=0;b<A;b++) if(b!=a&&(b==from||linked(from,b))&&m[b*G+g].lived){ Rec&o=m[b*G+g]; if(o.gone){ if(said(b,g,x)==y) continue; wake(b,g); } passed++; if(gain>0) mine(o.c[y],k.share*gain); if(loss>0) for(int v=0;v<V;v++) if(v!=y&&o.c[v]>0) mine(o.c[v],-k.share*loss); } }
    if(moved) me.before=me.act,me.chg=now; me.act=now; me.y=y; }
  // ---- end
  int ask(int a,int g){ Rec&q=m[a*G+g]; if(k.own==4){ int b=q.best(); if(b>=0&&q.c[b]>.2f&&q.Y>.5f) return b; float x[V]; logits(a,g,x,k.readb<.5f); return max_element(x,x+V)-x; } if(k.own>=2){ int b=q.best(); if(b>=0&&q.c[b]>k.theta) return b; } else if(q.val>=0&&(k.dn<=0||q.w>.5f)) return q.val; float x[V]; logits(a,g,x,k.readb<.5f); return max_element(x,x+V)-x; } };
extern "C"{ Net* make(int A,int G,int seed,float*f){ Knob k; memcpy(&k,f,sizeof k); return new Net(A,G,seed,k); } int size_(){ return sizeof(Knob)/4; } Net* copy_(Net*m,int seed){ auto n=new Net(*m); n->r.seed(seed*2654435761u+77); return n; } void gone(Net*m){ delete m; }
 void live(Net*m,int*e,int n,int naps){ for(int i=0;i<n;i++){ m->meet(e[3*i],e[3*i+1],e[3*i+2]); for(int z=i*naps/n;z<(i+1)*naps/n;z++) m->night(); } if(!n) for(int z=0;z<naps;z++) m->night(); }
 void out(Net*m,int*o){ for(int a=0;a<m->A;a++) for(int g=0;g<m->G;g++) o[a*m->G+g]=m->ask(a,g); }
 void tell(Net*m,int a,int g,float*o){ m->logits(a,g,o,m->k.readb<.5f); auto&q=m->m[a*m->G+g]; int b=q.best(); bool h=b>=0&&q.c[b]>m->k.theta; for(int v=0;v<4;v++) o[4+v]=h?q.c[v]:0; }      // what the memory hands on: the cells' voltages and the own contact
 void ties(Net*m,float*o){ for(int i=0;i<m->A*m->A;i++) o[i]=m->tie.empty()?0:m->tie[i]; } void tally(Net*m,double*o){ o[0]=m->votes; o[1]=m->passed; }
 void work(Net*m,double*o){ o[0]=m->passes; o[1]=m->fixes; o[2]=m->writes; o[3]=m->ownw; }      // passes of the cells, passes that were corrected, pulses on the shared contacts, writes on the own ones
 void drive(Net*m,float*o){ copy(m->u.begin(),m->u.end(),o); }      // how strongly each cue drives each shared cell
 void count(Net*m,double*o){ double own=0,gone=0; for(auto&q:m->m) own+=q.val>=0||q.best()>=0,gone+=q.gone; o[0]=own; o[1]=gone; o[2]=m->writes; o[3]=m->ownw; } }
