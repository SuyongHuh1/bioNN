// Q3-Volt. Q3-Local without its list of grouping steps: rows stay high for a while, current leaks on through contacts,
// leaky cells fill and fire, contacts change by what is high at both ends and when. (volt=0 runs the old step list.)
//   contact : its own strength, the pulses inside its own delay line, a pulse at either end
//   branch  : its context contact, currents of its contacts          pair : two branches, its B and Y contacts
//   cell    : currents that reach it, its own recent firing
// rows/cols below are wires of the crossbar (who is soldered to whom), not a memory of experience.
#include <vector>
#include <cmath>
#include <random>
#include <queue>
#include <algorithm>
#include <cstring>
using namespace std;
struct Con{ int r,br; float w; int ri,ci,gen; bool on; vector<int> line; };            // line: pulses travelling, by the tick they entered
struct Knob{ float fail,shake,spread,lose; int lead; float tau; int drain; float born,mstep; int volt; float hold,rho,span,off,dt; int wake; float shed,ease; int echo; };
struct Net{
  int A,G,P,NQ,W,n; int DL[2]; Knob k; mt19937 rng; int t=0; double slept=0;
  vector<Con> c; vector<int> freec; vector<vector<int>> row,col; vector<int> gOf,bOf,yOf;
  vector<int> mq; vector<float> mw; vector<vector<int>> mline; vector<vector<int>> mem; vector<float> heat; vector<double> ht; vector<float> brimv; vector<char> met; vector<double> beat;
  struct Miss{int t,kind,id,gen,t0;}; struct L{bool operator()(const Miss&a,const Miss&b)const{return a.t>b.t;}}; priority_queue<Miss,vector<Miss>,L> miss;
  struct Fire{int t,a,g,d,b,y; vector<int> p;}; struct LF{bool operator()(const Fire&a,const Fire&b)const{return a.t>b.t;}}; priority_queue<Fire,vector<Fire>,LF> fire;
  struct Cue{int t,a,g;}; vector<Cue> cue; struct Prime{int t,a,g,d,b;}; vector<Prime> prime;
  int ph=0,pt=0,pa=0,px=0,pq=0; bool quiet=false; long ev[24]={0}; vector<int> tmp,I; long same=0,differ=0; bool replay=false;
  Net(int A_,int G_,int width,int NQ_,int n_,int seed,Knob k_):A(A_),G(G_),P(16*width),NQ(NQ_),W(width),n(n_),k(k_),rng(seed*7919+13){
    DL[0]=7;DL[1]=21; row.resize(A+NQ); col.resize(2*P); gOf.assign(2*P,-1); bOf.assign(P,-1); yOf.assign(P,-1); mq.assign(A,-1); mw.assign(A,0); mline.resize(A); mem.resize(NQ); heat.assign(NQ,0); ht.assign(NQ,0); met.assign((size_t)A*G,0); I.assign(A+NQ,0); beat.assign(A,0);
    brimv.assign(A+NQ,64); for(auto&x:brimv) if(k.spread>0) x=max(17.f,64*(1+k.spread*(2*u()-1))); }
  float u(){ return (rng()>>8)*(1.f/16777216.f);} int rnd(int m){ return rng()%m; }
  // ---- contacts
  float top(int r){ return r<A?8:16; } bool sure(int i){ return c[i].w>top(c[i].r)/2; } bool sureM(int a){ return mq[a]>=0&&mw[a]>4; }
  int find(int r,int br){ for(int i:row[r]) if(c[i].br==br) return i; return -1; }
  int add(int r,int br,float w){ int i; if(freec.empty()){ i=c.size(); c.push_back({}); c[i].gen=0; } else { i=freec.back(); freec.pop_back(); } c[i].r=r;c[i].br=br;c[i].w=w;c[i].on=true;c[i].line.clear();c[i].gen++; c[i].ri=row[r].size(); row[r].push_back(i); c[i].ci=col[br].size(); col[br].push_back(i); return i; }
  void drop(int i){ auto&x=c[i]; int j=row[x.r].back(); row[x.r][x.ri]=j; c[j].ri=x.ri; row[x.r].pop_back(); j=col[x.br].back(); col[x.br][x.ci]=j; c[j].ci=x.ci; col[x.br].pop_back(); x.on=false; x.gen++; freec.push_back(i);
    int br=x.br,p=br/2; if(col[br].empty()) gOf[br]=-1; if(col[2*p].empty()&&col[2*p+1].empty()){ bOf[p]=yOf[p]=-1; } }        // a branch or pair nothing holds on to is blank again
  float pulse(float w,float top,bool up,float step=1){ if(k.fail>0&&u()<k.fail) return w; float z=k.shake>0?1+k.shake*(2*u()-1):1; return min(top,max(0.f,w+step*(up?z:-z))); }
  void up(int i){ float T=top(c[i].r); bool two=c[i].w<=T/2; c[i].w=pulse(c[i].w,T,true); if(two) c[i].w=pulse(c[i].w,T,true); }
  void down(int i){ c[i].w=pulse(c[i].w,top(c[i].r),false); if(c[i].w<=1e-4) { drop(i); ev[1]++; } }
  static float lag(float w){ return w>.5f+1e-6f?2+1/(w-.5f):1e9f; }
  // ---- the answer: the first branch to fill silences the rest
  void first(int a,int g,float&to,float&tb){ to=tb=1e9; for(int i:row[a]) if(gOf[c[i].br]==g) to=min(to,lag(c[i].w/8)); if(sureM(a)){ float m=lag(mw[a]/8); for(int i:row[A+mq[a]]) if(gOf[c[i].br]==g) tb=min(tb,m+lag(c[i].w/16)); if(tb>1e8) tb=1e9; } }
  int read(int a,int g,int*out){ float to,tb; first(a,g,to,tb); float T=min(to,tb); int m=0; if(T>1e8) return 0; auto put=[&](int br){ int v[3]={DL[br&1],bOf[br/2],yOf[br/2]}; for(int j=0;j<m;j++) if(!memcmp(out+3*j,v,12)) return; if(m<16) memcpy(out+3*m++,v,12); };
    if(to<=tb){ for(int i:row[a]) if(gOf[c[i].br]==g&&lag(c[i].w/8)<=T+1e-4) put(c[i].br); } else { float q=lag(mw[a]/8); for(int i:row[A+mq[a]]) if(gOf[c[i].br]==g&&q+lag(c[i].w/16)<=T+1e-4) put(c[i].br); } return m; }
  bool slow(int a,int g){                                                                        // the same race with explicit charge: 1/50 tick at a time, travel 2 ticks per step
    const float h=.02f; vector<int> R; vector<float> need,V,t0; int nQ=-1; float vq=0; auto cand=[&](int r,float T,float from){ for(int i:row[r]) if(gOf[c[i].br]==g){ R.push_back(c[i].br); need.push_back(c[i].w/T-.5f); V.push_back(0); t0.push_back(from); } }; cand(a,8,2); size_t own=R.size(); float mI=sureM(a)?mw[a]/8-.5f:-1; float tq=-1; vector<int> won;
    for(float x=0;x<60&&won.empty();x+=h){ if(mI>0&&tq<0&&x>=2){ vq+=mI*h; if(vq>=1-1e-3){ tq=x+h; cand(A+mq[a],16,tq+2); } } for(size_t i=0;i<R.size();i++) if(need[i]>0&&x>=t0[i]-1e-4){ V[i]+=need[i]*h; if(V[i]>=1-1e-3) won.push_back(R[i]); } }
    int o[48]; int m=read(a,g,o); if(!m) return won.empty(); if(won.empty()) return false; int v[3]={DL[won[0]&1],bOf[won[0]/2],yOf[won[0]/2]}; for(int j=0;j<m;j++) if(!memcmp(o+3*j,v,12)) return true; (void)own; (void)nQ; return false; }
  // ---- a cue and a context arrive together
  void enter(int i){ c[i].line.push_back(t); miss.push({t+DL[c[i].br&1]+9+n+1,0,i,c[i].gen,t}); }
  void visit(int a,int g){ met[(size_t)a*G+g]=1; meet(a); float to,tb; first(a,g,to,tb);
    for(int i:row[a]) if(gOf[c[i].br]==g) enter(i);
    if(tb<1e8){ mline[a].push_back(t); miss.push({t+30+n+1,1,a,mq[a],t}); if(tb<to||k.echo) for(int i:row[A+mq[a]]) if(gOf[c[i].br]==g&&sure(i)) enter(i); }
    cue.push_back({t,a,g}); }
  void ends(){ while(!miss.empty()&&miss.top().t<=t){ Miss m=miss.top(); miss.pop();                                           // a pulse left the line without meeting its outcome
      if(m.kind==0){ auto&x=c[m.id]; if(!x.on||x.gen!=m.gen) continue; auto f=find_(x.line,m.t0); if(f<0) continue; x.line.erase(x.line.begin()+f); down(m.id); }
      else { int a=m.id; if(mq[a]!=m.gen) continue; int f=find_(mline[a],m.t0); if(f<0) continue; mline[a].erase(mline[a].begin()+f); mw[a]=pulse(mw[a],8,false,k.mstep); if(mw[a]<=4){ leave(a); ev[2]++; } } } }
  static int find_(vector<int>&v,int x){ for(size_t i=0;i<v.size();i++) if(v[i]==x) return i; return -1; }
  // ---- an outcome: context, B and Y meet on a branch at the right moment
  void outcome(int a,int g,int d,int b,int y){ int D=DL[d]+9; bool held=false; vector<pair<int,int>> mine; vector<int> said; 
    for(int s=-1;s<=1;s++){ int q0=((b+s+16)%16)*W; for(int p=q0;p<q0+W;p++) if(bOf[p]==b&&yOf[p]==y&&gOf[2*p+d]==g){ int br=2*p+d; tmp=col[br];
        for(int i:tmp){ auto&x=c[i]; int hit=-1; for(size_t j=0;j<x.line.size();j++) if(abs(t-x.line[j]-D)<=n) hit=j; if(x.r==a) held=true;
          if(hit>=0){ x.line.erase(x.line.begin()+hit); if(x.r<A&&k.echo) mine.push_back({i,c[i].gen}); else { up(i); if(sure(i)) said.push_back(x.r-A); } }
          if(x.r>=A&&sure(i)){ int q=x.r-A;                                                                                      // the pulse runs back to the bundle and on to the lines still carrying one
            for(int m:mem[q]) for(size_t j=0;j<mline[m].size();j++){ int age=t-mline[m][j]; if(abs(age-16)<=n||abs(age-30)<=n){ mline[m].erase(mline[m].begin()+j); mw[m]=pulse(mw[m],8,true,k.mstep); break; } }
            if(mq[a]==q&&sureM(a)) held=true; } } } }
    for(auto&z:mine) if(c[z.first].on&&c[z.first].gen==z.second){ int r=c[z.first].r; bool told=sureM(r)&&count(said.begin(),said.end(),mq[r]); if(told){ down(z.first); ev[12]++; } else up(z.first); }      // the bundle's pulse came back at the same moment: my own contact was not needed
    if(held){ ev[3]++; return; }
    // nothing of this cue reached it: pairs race to take it. charge = B line + own Y contact + own context contact
    int best=-1; vector<int> w; for(int s=0;s<3;s++){ int gr=(b+(s==0?0:s==1?15:1))%16; for(int p=gr*W;p<gr*W+W;p++){ int lev; int cg=gOf[2*p+d];
        if(bOf[p]<0) lev=s==0?2:1; else if(bOf[p]==b&&yOf[p]==y&&cg==g) lev=4; else if(bOf[p]==b&&yOf[p]==y&&cg<0) lev=3; else continue;
        int v=lev*16+rnd(16); if(v>best){ best=v; w.clear(); } if(v==best) w.push_back(p); } }
    if(w.empty()){ ev[4]++; return; } int T=80-best;
    for(int r=0;r<2&&w.size()>1;r++){ int lo=99; vector<int> z; for(int p:w){ int v=1+rnd(16); if(v<lo){ lo=v; z.clear(); } if(v==lo) z.push_back(p); } w=z; T+=1+lo; }
    fire.push({t+T,a,g,d,b,y,w}); }
  void writes(){ while(!fire.empty()&&fire.top().t<=t){ Fire f=fire.top(); fire.pop(); for(int p:f.p){ int br=2*p+f.d; if(!((bOf[p]<0||(bOf[p]==f.b&&yOf[p]==f.y))&&(gOf[br]<0||gOf[br]==f.g))){ ev[5]++; continue; }      // taken meanwhile: it no longer fits
        if(find(f.a,br)>=0) continue;
        bOf[p]=f.b; yOf[p]=f.y; gOf[br]=f.g; add(f.a,br,k.born); ev[6]++; } } }
  // ---- a cue fires: who else is wired like me?
  double now(){ return t+slept; } float warm(int q){ return heat[q]*exp((ht[q]-now())/k.tau); }
  float start(int x){ float z=rnd(16); if(x>=A&&k.lead) z+=k.lead*int(3*warm(x-A)+.5f)/3; return min(z,brimv[x]-1); }
  bool lost(){ return k.lose>0&&u()<k.lose; }
  void meet(int a){ if(ph) ev[7]++; if(sureM(a)){ int q=mq[a]; heat[q]=warm(q); heat[q]+=.125f*(1-heat[q]); ht[q]=now(); } if(k.volt){ ignite(a); return; } ph=1; pt=t+1; pa=a; }
  vector<int> lit(int r){ vector<int> v; for(int i:row[r]) if(sure(i)) v.push_back(c[i].br); return v; }
  bool race(const vector<int>&S,int skip1,int skip2,bool onlyQ,int&T,int&win,int&cur){           // currents run back along contacts; lines of the same context push the other way
    vector<int> x; for(int b:S) for(int i:col[b]) if(sure(i)){ int r=c[i].r; if(r==skip1||r==skip2||(r<A&&(onlyQ||mq[r]>=0))||lost()) continue; if(!I[r]) x.push_back(r); I[r]++; }
    int bt=1<<30; vector<int> w; vector<float> st; vector<int> net_;
    for(int r:x){ int net=I[r]-1; if(net<1) continue; for(int i:row[r]) if(sure(i)){ int b=c[i].br; bool in=false,ctx=false; for(int s:S){ in|=s==b; ctx|=gOf[s]==gOf[b]; } if(ctx&&!in&&!lost()) net-=2; } if(net<=0) continue;
      float s=start(r); int z=ceil((brimv[r]-s)/net-1e-4); if(replay){ float V=s; int q=0; while(V<brimv[r]-1e-3){ V+=net+1; V-=1; q++; } (q==max(1,z)?same:differ)++; } z=max(1,z); if(z<bt){ bt=z; w.clear(); } if(z==bt) w.push_back(r); }
    if(w.empty()){ for(int r:x) I[r]=0; return false; }
    for(int r=0;r<2&&w.size()>1;r++){ int lo=99; vector<int> z; for(int p:w){ int v=1+rnd(16); if(v<lo){ lo=v; z.clear(); } if(v==lo) z.push_back(p); } w=z; bt+=1+lo; }
    T=bt; win=w.size()==1?w[0]:-1; cur=win>=0?I[win]:0; for(int r:x) I[r]=0; return win>=0; }
  void blank(int q){ if(mem[q].empty()){ while(!row[A+q].empty()) drop(row[A+q].back()); heat[q]=0; } }                         // a bundle nothing drives is blank again
  void leave(int a){ int q=mq[a]; mem[q].erase(std::find(mem[q].begin(),mem[q].end(),a)); mq[a]=-1; mw[a]=0; mline[a].clear(); blank(q); }
  void enlist(int a,int q){ mq[a]=q; mw[a]=8; mline[a].clear(); mem[q].push_back(a); }
  void settle(int a){                                                                            // at rest: signal came, another branch of the same context was faster. a loser falls silent, a silent loser lets go
    tmp=row[a]; for(int i:tmp){ int g=gOf[c[i].br]; float to,tb; first(a,g,to,tb); if(!met[(size_t)a*G+g]) tb=1e9; float w=min(to,tb); if(w>1e8||lag(c[i].w/8)<=w+1e-4) continue; if(sure(i)) c[i].w=4; else { drop(i); ev[13]++; } } }

  // ---- grouping as voltages. theta 64, leak tau 42.7: one unit of current never fills a cell, two do.
  static constexpr float TAU=42.7f; vector<float> V,hi; vector<int> ep; int epoch=0,lead_=-1,tagq=-1,tagn=0; double vt=0; bool alive=false,dirty=true; double kick=-1; float seedt=0;
  vector<int> cc,cq,gx,gq,used,ctxs,cand; vector<float> cur; vector<int> rowsHi; vector<int> blanks; int fired_=0; long log_[8]={0}; bool trace=false; struct Tr{double t;int kind,who,x;}; vector<Tr> tr;
  void note(int k_,int w,int x=0){ log_[k_]++; if(trace) tr.push_back({vt-seedt,k_,w,x}); }
  float& vm(int r){ if(ep[r]!=epoch){ ep[r]=epoch; V[r]=start(r); } return V[r]; }
  bool high(int r){ return hi[r]>vt; }
  void ignite(int a){ if(V.empty()){ V.assign(A+NQ,0); hi.assign(A+NQ,-1); ep.assign(A+NQ,-1); cc.assign(2*P,0); cq.assign(2*P,0); gx.assign(G,0); gq.assign(G,0); cur.assign(A+NQ,0); }
    if(alive) ev[7]++; for(int r:rowsHi) hi[r]=-1; rowsHi.clear(); epoch++; alive=true; dirty=true; lead_=a; tagq=-1; tagn=0; vt=t; seedt=t; raise(a,k.span); kick=sureM(a)?vt+1:-1; }
  void raise(int r,float how){ if(!high(r)) rowsHi.push_back(r); hi[r]=vt+how; dirty=true; }
  void currents(){                                                                               // every high row lifts the columns it touches; lifted columns push current into every row on them
    for(int b:used) cc[b]=cq[b]=0; for(int g:ctxs) gx[g]=gq[g]=0; for(int r:cand) cur[r]=0; used.clear(); ctxs.clear(); cand.clear(); blanks.clear(); size_t z=0; for(int r:rowsHi) if(high(r)) rowsHi[z++]=r; else hi[r]=-1; rowsHi.resize(z);
    for(int r:rowsHi) for(int i:row[r]) if(sure(i)){ int b=c[i].br; if(!cc[b]) used.push_back(b); cc[b]++; if(r>=A) cq[b]++; }
    for(int b:used){ int g=gOf[b]; if(!gx[g]) ctxs.push_back(g); gx[g]++; if(cq[b]) gq[g]++; }
    for(int b:used){ float load=k.rho>0?1/(1+k.rho*col[b].size()):1; for(int i:col[b]) if(sure(i)){ int r=c[i].r; if(r==lead_) continue; if(cur[r]==0) cand.push_back(r),cur[r]=1e-6; if(!lost()) cur[r]+=load; } }
    if(k.off>0) for(int r:cand) cur[r]+=k.off*used.size();                                       // contacts that are off still pass a little from every lifted column
    for(int r:cand){ for(int i:row[r]) if(sure(i)){ int b=c[i].br; if(!cc[b]&&gx[gOf[b]]&&!lost()) cur[r]-=2; }                 // same context, other pair: pushed down through the context line
      if(r<A&&mq[r]>=0) cur[r]=high(A+mq[r])?8*cur[r]:0; }                                                                        // a cue inside a bundle hears only while its bundle is on
    fired_=0; for(int b:used) if(cc[b]>=2&&!(gq[gOf[b]]&&!cq[b])) fired_++;
    if(fired_>=2&&mq[lead_]<0){ int hq=0; for(int r:rowsHi) hq+=r>=A; if(!hq) for(int q=0;q<NQ;q++) if(mem[q].empty()) blanks.push_back(A+q); for(int r:blanks){ cand.push_back(r); cur[r]=2*fired_; } }
    dirty=false; }
  void wire(){ for(int b:used) if(cc[b]>=2&&!(gq[gOf[b]]&&!cq[b])) for(size_t j=0;j<rowsHi.size();j++){ int r=rowsHi[j]; if(r<A||!high(r)) continue; int i=find(r,b); if(i<0){ bool other=false; for(int e:row[r]) if(sure(e)&&gOf[c[e].br]==gOf[b]) other=true; if(!other){ add(r,b,16); note(4,r-A,b); dirty=true; } } else if(!sure(i)){ c[i].w=16; c[i].line.clear(); dirty=true; } } }
  void fires(int r,bool own){ V[r]=start(r); ep[r]=epoch;
    if(r<A){ note(1,r); for(int x:cand) if(x<A&&x!=r) V[x]=start(x),ep[x]=epoch; raise(r,k.hold); currents(); wire(); return; }
    int q=r-A; bool blank_=mem[q].empty(); note(blank_?2:3,q); for(int x:cand) if(x!=r&&(x>=A||mq[x]<0)) V[x]=start(x),ep[x]=epoch;
    if(own){ for(int j=(int)row[lead_].size()-1;j>=0;j--){ if(j>=(int)row[lead_].size()) continue; int i=row[lead_][j]; if(!sure(i)) continue; int e=find(r,c[i].br); if(e>=0&&sure(e)){ note(6,lead_,c[i].br); drop(i); ev[12]++; } } }            // bundle right behind the cue: the cue's own contact is spare
    vector<int> hs(rowsHi); if(blank_){ currents(); vector<int> B; for(int b:used) if(cc[b]>=2) B.push_back(b); for(int x:hs) if(x<A&&high(x)&&mq[x]<0){ enlist(x,q); ev[11]++; } for(int b:B) add(r,b,16); ev[10]++; }
    else for(int x:hs) if(x<A&&high(x)&&mq[x]<0){ enlist(x,q); ev[11]++; note(5,x,q); }
    if(mq[lead_]==q) tagq=-1,tagn=0; else if(mq[lead_]>=0){ if(tagq==q) tagn++; else tagq=q,tagn=1; if(tagn>=2){ int o=mq[lead_]; hi[A+o]=-1; leave(lead_); enlist(lead_,q); ev[14]++; note(7,lead_,q); tagq=-1; tagn=0; } }      // fired twice running with no answer from the cue's own bundle
    raise(r,k.hold); currents(); wire(); }
  void flow(double until){ while(alive&&vt<until-1e-9){ vt+=k.dt; if(vt-seedt>k.span){ alive=false; break; } if(kick>=0&&vt>=kick){ kick=-1; if(sureM(lead_)){ fires(A+mq[lead_],true); } }
      for(int r:rowsHi) if(!high(r)){ dirty=true; break; } if(dirty){ currents(); wire(); if(dirty) currents(); }
      int w=-1; float best=0; for(int r:cand){ float I=cur[r]; float&v=vm(r); v+=k.dt*(I-v/TAU); if(v<0) v=0; float o=v-brimv[r]; if(o>=0&&!(r<A&&high(r))&&(w<0||o>best)){ w=r; best=o; } }
      if(w>=0) fires(w,false); } }
  void go(){ if(k.volt){ flow(t); return; } while(ph&&pt<=t){ int f=ph; ph=0; int a=pa,T,w,cur;
      if(f==1){ if(mq[a]>=0){ ph=3; pt=t+1; } else if(race(lit(a),a,-1,false,T,w,cur)){ ph=2; pt=t+T+2; px=w; } }
      else if(f==2){ int x=px,q; if(mq[a]>=0||(x<A&&mq[x]>=0)||(x>=A&&mem[x-A].empty())) continue;
        if(x>=A) q=x-A; else { vector<int> S=lit(a),R=lit(x),B; for(int b:S) if(count(R.begin(),R.end(),b)) B.push_back(b); if(B.size()<2) continue;
          vector<int> e; int hi=-1; for(int z=0;z<NQ;z++) if(mem[z].empty()){ int v=rnd(1<<20); if(v>hi){ hi=v; q=z; } } if(hi<0){ ev[9]++; continue; } enlist(x,q); for(int b:B) add(A+q,b,16); ev[10]++; }      // blank cells race on noise alone
        enlist(a,q); ev[11]++; ph=3; pt=t+1; }
      else if(f==3){ if(!sureM(a)) continue; int q=mq[a]; vector<int> S=lit(a),B=lit(A+q),x; for(int b:S) for(int i:col[b]) if(c[i].r<A&&c[i].r!=a&&sure(i)){ if(!I[c[i].r]) x.push_back(c[i].r); I[c[i].r]++; }
        for(int b:S){ bool has=false; for(int z:B) has|=gOf[z]==gOf[b]; if(has) continue; bool two=false; for(int i:col[b]) if(c[i].r<A&&c[i].r!=a&&sure(i)&&I[c[i].r]+(mq[c[i].r]==q)>=2) two=true;
          if(two){ int i=find(A+q,b); if(i>=0){ c[i].w=16; c[i].line.clear(); } else add(A+q,b,16); B.push_back(b); } }
        for(int r:x) I[r]=0; ph=4; pt=t+4; }
      else if(f==4){ if(mq[a]<0) continue; int q=mq[a]; vector<int> B=lit(A+q);
        for(int b:B){ int i=find(a,b); if(i>=0){ drop(i); ev[12]++; } }                                                          // reached twice: the cue's own contact is spare
        if(race(B,a,A+q,true,T,w,cur)){ ph=5; pt=t+T+2; px=w; pq=q; } }
      else if(f==5){ int q=pq,x=px-A; if(mem[x].empty()||mq[a]!=q) continue; auto tm=[&](int z){ return max(1,(int)ceil((brimv[A+z]-start(A+z))/max<int>(1,lit(A+z).size())-1e-4)); }; int tq=tm(q),tx=tm(x); if(tx<tq){ ph=6; pt=t+tx+1; } }
      else if(f==6){ int q=pq,x=px-A; if(mem[x].empty()||mq[a]!=q) continue; leave(a); enlist(a,x); ev[14]++; ph=3; pt=t+1; } } 
    }
  void step(const int*a,int na,const int*g,int ng,const int*b,int nb,const int*y,int ny){
    go(); ends(); writes(); for(int i=0;i<na;i++) for(int j=0;j<ng;j++) visit(a[i],g[j]);
    for(int j=0;j<nb;j++) for(auto&q:cue) for(int d=0;d<2;d++) if(abs(t-q.t-DL[d])<=n) prime.push_back({t,q.a,q.g,d,b[j]});
    for(int j=0;j<ny;j++) for(size_t i=0;i<prime.size();i++) if(prime[i].t==t-9){ Prime p=prime[i]; outcome(p.a,p.g,p.d,p.b,y[j]); }
    while(!cue.empty()&&cue[0].t<t-DL[1]-n) cue.erase(cue.begin()); size_t z=0; while(z<prime.size()&&prime[z].t<t-9) z++; prime.erase(prime.begin(),prime.begin()+z); t++; }
  long beats=0; void rest(int nights){                                                                         // no input. every cue beats at its own slightly uneven pace; a beat runs its course before the next
    int keep=t; quiet=true; ph=0; alive=false; vector<pair<double,int>> h; for(int a=0;a<A;a++) if(!row[a].empty()||(mq[a]>=0&&!k.wake)) h.push_back({u(),a}); auto cmp=greater<pair<double,int>>(); make_heap(h.begin(),h.end(),cmp);
    while(!h.empty()&&h.front().first<nights){ pop_heap(h.begin(),h.end(),cmp); auto x=h.back(); h.pop_back(); int a=x.second; beats++; meet(a); int m=0; if(k.drain) settle(a);
      if(k.volt){ t+=k.span; flow(t); alive=false; }
      if(k.shed>0&&mq[a]<0){ tmp=row[a]; for(int i:tmp) if(c[i].w<=k.born+.1f&&k.rho*col[c[i].br].size()>k.shed&&u()<k.ease){ drop(i); ev[15]++; } }      // it beat, found no one to join, and its branch sags: a contact met only once may let go
      while(ph&&m++<40){ t=max(t,pt); go(); } ph=0; if(k.wake&&row[a].empty()) continue; h.push_back({x.first+.75+.5*u(),a}); push_heap(h.begin(),h.end(),cmp); }
    slept+=t-keep; t=keep; quiet=false; }
};
extern "C"{
 Net* make(int A,int G,int W,int NQ,int n,int seed,float fail,float shake,float spread,float lose,int lead,float tau,int drain,float born,float mstep,int volt,float hold,float rho,float span,float off,float dt,int wake,float shed,float ease,int echo){ return new Net(A,G,W,NQ,n,seed,{fail,shake,spread,lose,lead,tau,drain,born,mstep,volt,hold,rho,span,off,dt,wake,shed,ease,echo}); }
 void kill(Net*m){ delete m; } void step(Net*m,int*a,int na,int*g,int ng,int*b,int nb,int*y,int ny){ m->step(a,na,g,ng,b,nb,y,ny); } void nap(Net*m,int k){ m->rest(k); } int rd(Net*m,int a,int g,int*o){ return m->read(a,g,o); }
 int probe(Net*m,int a,float*o){ m->meet(a); m->currents(); for(int r=0;r<m->A+m->NQ;r++) o[r]=0; for(int r:m->cand) o[r]=m->cur[r]; int h=m->used.size(); m->alive=false; return h; }
 void vlog(Net*m,long*o){ memcpy(o,m->log_,sizeof(m->log_)); } int trace(Net*m,int a,float*o,int cap){ m->trace=true; m->tr.clear(); int k=m->t; m->meet(a); m->t+=m->k.span; m->flow(m->t); m->alive=false; m->t=k; m->trace=false; int n=0; for(auto&x:m->tr) if(n<cap){ o[4*n]=x.t;o[4*n+1]=x.kind;o[4*n+2]=x.who;o[4*n+3]=x.x; n++; } return n; }
 int slow(Net*m,int a,int g){ return m->slow(a,g); } int member(Net*m,int a){ return m->mq[a]; } float memberw(Net*m,int a){ return m->mw[a]; } void events(Net*m,long*o){ memcpy(o,m->ev,sizeof(m->ev)); o[22]=m->same; o[23]=m->differ; o[21]=m->beats; } void replay(Net*m,int on){ m->replay=on; } float warmth(Net*m,int q){ return m->warm(q); }
 int contacts(Net*m,int*o,float*w,int cap){ int k=0; for(auto&x:m->c) if(x.on&&k<cap){ int*v=o+6*k; v[0]=x.r;v[1]=x.br/2;v[2]=x.br&1;v[3]=m->gOf[x.br];v[4]=m->bOf[x.br/2];v[5]=m->yOf[x.br/2]; w[k++]=x.w; } return k; }
}
