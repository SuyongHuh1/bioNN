// Q3-Large. Q3-Crowd, for large crowded circuits and for groups that change with the context.
//   the night's reference is the most sagged of the lit lines, and every lit line is held down to it, so that a light (false) line does not shout over a heavy (true) one.
//   where my bundles disagree my own contact stays as witness, and at night each bundle's hold on me grows or fades with what the witnesses give it.
//   from Q3-Crowd:
//   an outcome someone was waiting for is theirs. once mine has come, the rest of that visit is not mine.
//   the pulse a right bundle sends back returns only through the context it came from. in each context the column with most current fills first.
//   a bundle that is on sends current back to its members. a cue and a bundle that are on together grow a contact, silent at first.
//   the cue x context crosspoint is a contact too: on where a bundle of mine came true, off where it failed. only there may a bundle speak as evidence at night.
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
struct Knob{ float fail,shake,spread,lose; int lead; float tau; int drain; float born,mstep,hold,rho,span,off,dt; int echo,d1,d2,by; float qborn,spare,wborn; float foe; int pw,tag; float hear; int one,copy; int line; int volt,part; float leak; int ref; float offs,back; int stay; float join,grow,early; float tire; int claim,mineok,path,most; int judge; float level,sheet,part_,pure,alone,dawn,rel,least; int meek; int teach; float jstep; int conf; float fade; };
struct Mem{ int q; float w; vector<int> line; int seen=-1; vector<int> ctx; };                                              // ctx: which context each pulse went out with                                              // one contact from a cue to a bundle, with its own delay line
struct Net{
  int A,G,P,NQ,W,n; int DL[2],BY; Knob k; mt19937 rng; int t=0; double slept=0;
  vector<Con> c; vector<int> freec; vector<vector<int>> row,col; vector<int> gOf,bOf,yOf;
  vector<vector<Mem>> mb; vector<vector<int>> mem; vector<float> heat; vector<double> ht; vector<float> brimv,offv; float ref_=1; vector<char> met,conf; vector<int> okAt,sat; vector<float> sheet; int seedg=-1; vector<double> beat;
  struct Miss{int t,kind,id,gen,t0,g=0; float z=1;}; struct L{bool operator()(const Miss&a,const Miss&b)const{return a.t>b.t;}}; priority_queue<Miss,vector<Miss>,L> miss;
  struct Fire{int t,a,g,d,b,y; vector<int> p; int t0=0;}; struct LF{bool operator()(const Fire&a,const Fire&b)const{return a.t>b.t;}}; priority_queue<Fire,vector<Fire>,LF> fire;
  struct Cue{int t,a,g;}; vector<Cue> cue; struct Prime{int t,a,g,d,b;}; vector<Prime> prime;
  long ev[24]={0}; vector<int> tmp,I; long same=0,differ=0; bool replay=false;
  Net(int A_,int G_,int width,int NQ_,int n_,int seed,Knob k_):A(A_),G(G_),P(16*width),NQ(NQ_),W(width),n(n_),k(k_),rng(seed*7919+13){
    DL[0]=k.d1;DL[1]=k.d2;BY=k.by; row.resize(A+NQ); col.resize(2*P); gOf.assign(2*P,-1); bOf.assign(P,-1); yOf.assign(P,-1); mb.resize(A); mem.resize(NQ); heat.assign(NQ,0); ht.assign(NQ,0); met.assign((size_t)A*G,0); conf.assign((size_t)A*G,0); okAt.assign((size_t)A*G,-1); sat.assign((size_t)A*G,-99); sheet.assign((size_t)G*G,k.dawn); peak.assign(G,0); I.assign(A+NQ,0); beat.assign(A,0);
    offv.assign(A+NQ,0); if(k.offs>0) for(auto&x:offv) x=64*k.offs*(2*u()-1);
    brimv.assign(A+NQ,64); for(auto&x:brimv) if(k.spread>0) x=max(17.f,64*(1+k.spread*(2*u()-1))); }
  float u(){ return (rng()>>8)*(1.f/16777216.f);} int rnd(int m){ return rng()%m; }
  // ---- contacts
  float top(int r){ return r<A?8:16; } bool sure(int i){ return c[i].w>top(c[i].r)/2; } bool sureM(int a){ for(auto&m:mb[a]) if(m.w>4) return true; return false; } Mem* of(int a,int q){ for(auto&m:mb[a]) if(m.q==q) return &m; return nullptr; }
  int find(int r,int br){ for(int i:row[r]) if(c[i].br==br) return i; return -1; }
  int add(int r,int br,float w){ int i; if(freec.empty()){ i=c.size(); c.push_back({}); c[i].gen=0; } else { i=freec.back(); freec.pop_back(); } c[i].r=r;c[i].br=br;c[i].w=w;c[i].on=true;c[i].line.clear();c[i].gen++; c[i].ri=row[r].size(); row[r].push_back(i); c[i].ci=col[br].size(); col[br].push_back(i); return i; }
  void drop(int i){ auto&x=c[i]; int j=row[x.r].back(); row[x.r][x.ri]=j; c[j].ri=x.ri; row[x.r].pop_back(); j=col[x.br].back(); col[x.br][x.ci]=j; c[j].ci=x.ci; col[x.br].pop_back(); x.on=false; x.gen++; freec.push_back(i);
    int br=x.br,p=br/2; if(col[br].empty()) gOf[br]=-1; if(col[2*p].empty()&&col[2*p+1].empty()){ bOf[p]=yOf[p]=-1; } }        // a branch or pair nothing holds on to is blank again
  float pulse(float w,float top,bool up,float step=1){ if(k.fail>0&&u()<k.fail) return w; float z=k.shake>0?1+k.shake*(2*u()-1):1; return min(top,max(0.f,w+step*(up?z:-z))); }
  float push(int i){ float T=top(c[i].r)/2,z=k.foe; if(k.pw) z*=min(1.f,(c[i].w-T)/T); return z; }      // how hard a lit contact pushes its own cue down: as much as it conducts
  void up(int i,float z=1){ if(z<=0){ ev[20]++; return; } float T=top(c[i].r); bool two=c[i].r<A&&c[i].w<=T/2; c[i].w=pulse(c[i].w,T,true,z); if(two) c[i].w=pulse(c[i].w,T,true,z); }
  void down(int i,float z=1){ c[i].w=pulse(c[i].w,top(c[i].r),false,z); if(c[i].w<=1e-4) { drop(i); ev[1]++; } }
  static constexpr float TAU=42.7f; static float lag(float w){ return w>.5f+1e-6f?2+1/(w-.5f):1e9f; }
  // ---- wires that sag. rho: driver resistance over one contact's. leak: what an idle contact passes, as a share of a live one.
  // part 1 branch -> cues at night   2 answering   4 writing   8 bundle <-> members
  bool on(int p){ return k.rho>0&&(k.part&p); } float sag(float n){ return 1/(1+k.rho*n); }
  float write(float v){ return v>=1?1:max(0.f,2*v-1); }                                          // a write needs more than half of the voltage
  float fill(float w,float v){ if(!k.volt) return lag(w); float I=(w-.5f)*v*TAU; return w>.5f+1e-6f&&I>1.0001f?2-TAU*log(1-1/I):1e9f; }      // time for a leaky cell to fill
  float vrow(int r,int g){ if(!on(2)) return 1; float n=r<A?mb[r].size():0; for(int i:row[r]) n+=gOf[c[i].br]==g?1:k.leak; return sag(n); }     // one driver, every contact on its line
  float vin(int q){ return k.rho>0&&(k.part&8)?1/(1+k.leak*(max<int>(1,mem[q].size())-1)):1; }                                    // one member drives the bundle's line, the idle ones drain it
  float vback(int q,float live){ return on(8)?sag(live+k.leak*(mem[q].size()-live)):1; }                                                 // the bundle answers its members
  float mlag(int a,int g,const Mem&x,float v){ return fill(x.w/8,v*vin(x.q))-(k.early?k.early*warm(x.q):0); }      // one race for answering, learning and the night: a busy bundle starts ahead
  // ---- the answer: the first branch to fill silences the rest
  void first(int a,int g,float&to,float&tb){ to=tb=1e9; float v=vrow(a,g); for(int i:row[a]) if(gOf[c[i].br]==g) to=min(to,fill(c[i].w/8,v)); for(auto&x:mb[a]) if(x.w>4){ float m=mlag(a,g,x,v),z=vrow(A+x.q,g); for(int i:row[A+x.q]) if(gOf[c[i].br]==g) tb=min(tb,m+fill(c[i].w/16,z)); } if(to>1e8) to=1e9; if(tb>1e8) tb=1e9; }
  int read(int a,int g,int*out){ float to,tb; first(a,g,to,tb); float T=min(to,tb); int m=0; if(T>1e8) return 0; float v=vrow(a,g); auto put=[&](int br){ int v[3]={DL[br&1],bOf[br/2],yOf[br/2]}; for(int j=0;j<m;j++) if(!memcmp(out+3*j,v,12)) return; if(m<16) memcpy(out+3*m++,v,12); };
    if(to<=tb){ for(int i:row[a]) if(gOf[c[i].br]==g&&fill(c[i].w/8,v)<=T+1e-4) put(c[i].br); } else for(auto&x:mb[a]) if(x.w>4){ float q=mlag(a,g,x,v),z=vrow(A+x.q,g); for(int i:row[A+x.q]) if(gOf[c[i].br]==g&&q+fill(c[i].w/16,z)<=T+1e-4) put(c[i].br); } return m; }
  bool trust(int a,int g){ return !k.conf||conf[(size_t)a*G+g]>0; }                               // cue x context: on when a bundle of mine came true here, off when it failed
  // ---- a cue and a context arrive together
  void enter(int i,float z=1){ c[i].line.push_back(t); miss.push({t+DL[c[i].br&1]+BY+n+1,0,i,c[i].gen,t,0,z}); }
  void visit(int a,int g){ met[(size_t)a*G+g]=1; meet(a,g); float to,tb; first(a,g,to,tb);
    for(int i:row[a]) if(gOf[c[i].br]==g) enter(i);
    for(auto&x:mb[a]) if(x.w>4){ bool lit_=false; for(int i:row[A+x.q]) if(gOf[c[i].br]==g){ enter(i,k.meek?(x.w-4)/4:1); lit_|=sure(i); } if(lit_){ x.line.push_back(t); x.ctx.push_back(g); miss.push({t+DL[1]+BY+n+1,1,a,x.q,t,g}); } }      // every bundle that lit up is tried, fast or slow; its silent contacts too
    cue.push_back({t,a,g}); }
  void ends(){ while(!miss.empty()&&miss.top().t<=t){ Miss m=miss.top(); miss.pop();                                           // a pulse left the line without meeting its outcome
      if(m.kind==0){ auto&x=c[m.id]; if(!x.on||x.gen!=m.gen) continue; auto f=find_(x.line,m.t0); if(f<0) continue; x.line.erase(x.line.begin()+f); down(m.id,m.z); }
      else { Mem*x=of(m.id,m.gen); if(!x) continue; int f=-1; for(size_t j=0;j<x->line.size();j++) if(x->line[j]==m.t0&&x->ctx[j]==m.g) f=j; if(f<0) continue; x->line.erase(x->line.begin()+f); x->ctx.erase(x->ctx.begin()+f); { size_t z=(size_t)m.id*G+m.g; if(okAt[z]<m.t0) conf[z]=max(k.conf>1?0:-1,conf[z]-1-(k.conf==1)); } x->w=pulse(x->w,8,false,k.mstep); if(x->w<=4){ leave(m.id,m.gen); ev[2]++; } } } }
  static int find_(vector<int>&v,int x){ for(size_t i=0;i<v.size();i++) if(v[i]==x) return i; return -1; }
  // ---- an outcome: context, B and Y meet on a branch at the right moment
  bool waiting(int a,int g,int d,int b,int y){ int D=DL[d]+BY; auto live=[&](int r){ for(int i:row[r]) if(gOf[c[i].br]==g&&(c[i].br&1)==d&&bOf[c[i].br/2]==b&&yOf[c[i].br/2]==y&&sure(i)) for(int z:c[i].line) if(abs(t-z-D)<=n) return true; return false; };
    if(live(a)) return true; for(auto&m:mb[a]) if(m.w>4&&live(A+m.q)) return true; return false; }
  bool alike(int x,int y){ return (x&1)==(y&1)&&bOf[x/2]==bOf[y/2]&&yOf[x/2]==yOf[y/2]; }
  bool split(int a,int g){ if(!k.judge) return false; int one=-1; for(auto&m:mb[a]) if(m.w>4) for(int e:row[A+m.q]) if(gOf[c[e].br]==g&&sure(e)){ if(one<0) one=c[e].br; else if(!alike(one,c[e].br)) return true; } return false; }      // my bundles say different things about this context
  void outcome(int a,int g,int d,int b,int y,bool taken=false){ bool torn=split(a,g); int D=DL[d]+BY; bool held=false; bool expected=k.mineok&&waiting(a,g,d,b,y); vector<pair<float,int>> right; vector<pair<int,int>> mine; vector<float> mv; vector<int> said; 
    for(int s=-1;s<=1;s++){ int q0=((b+s+16)%16)*W; for(int p=q0;p<q0+W;p++) if(bOf[p]==b&&yOf[p]==y&&gOf[2*p+d]==g){ int br=2*p+d; tmp=col[br]; float live=0; if(on(4)) for(int i:tmp) for(int z:c[i].line) if(abs(t-z-D)<=n){ live++; break; } float wv=on(4)?write(sag(live+k.leak*(tmp.size()-live))):1;
        for(int i:tmp){ auto&x=c[i]; int hit=-1; for(size_t j=0;j<x.line.size();j++) if(abs(t-x.line[j]-D)<=n) hit=j; if(x.r==a) held=true;
          if(hit>=0){ x.line.erase(x.line.begin()+hit); if(x.r<A) mine.push_back({i,c[i].gen}),mv.push_back(wv); else { up(i,wv); if(sure(i)){ said.push_back(x.r-A); if(k.one) for(auto&m:mb[a]) if(m.q==x.r-A&&m.w>4) right.push_back({mlag(a,g,m,vrow(a,g))+fill(x.w/16,vrow(x.r,g))-(k.early?0:warm(m.q)),m.q}); } } }
          if(x.r>=A&&sure(i)){ int q=x.r-A;                                                                                      // the pulse runs back to the bundle and on to the lines still carrying one
            float bl=0; if(on(8)) for(int m:mem[q]) bl+=!of(m,q)->line.empty(); float bv=write(vback(q,bl));
            for(int m:mem[q]){ Mem*z=of(m,q); for(size_t j=0;j<z->line.size();j++){ int age=t-z->line[j]; if(k.path&&z->ctx[j]!=g) continue; if(k.path==2?abs(age-D)<=n:abs(age-DL[0]-BY)<=n||abs(age-DL[1]-BY)<=n){ z->line.erase(z->line.begin()+j); z->ctx.erase(z->ctx.begin()+j); if(bv>0) z->w=pulse(z->w,8,true,k.mstep*bv); else ev[20]++; break; } } }
            Mem*z=of(a,q); if(z&&z->w>4&&!torn) held=true; } } } }
    for(auto&m:mb[a]) if(m.w>4&&count(said.begin(),said.end(),m.q)){ size_t z=(size_t)a*G+g; conf[z]=min(k.conf,max<int>(conf[z],0)+1); okAt[z]=t; }      // my bundle was right about this context: the crosspoint turns on
    for(size_t z=0;z<mine.size();z++){ int i=mine[z].first; if(!c[i].on||c[i].gen!=mine[z].second) continue; int r=c[i].r; bool told=false; for(auto&m:mb[r]) told|=m.w>4&&count(said.begin(),said.end(),m.q);
      if(told&&!torn){ down(i); ev[12]++; continue; }                                                     // the bundle's pulse came back at the same moment: my own contact was not needed
      up(i,mv[z]); }
    if(k.one&&right.size()>1){ sort(right.begin(),right.end()); for(size_t z=1;z<right.size();z++){ Mem*m=of(a,right[z].second); if(!m||right[z].second==right[0].second) continue; m->w=pulse(m->w,8,false,2*k.mstep); if(m->w<=4) leave(a,right[z].second); } }
    if(expected) sat[(size_t)a*G+g]=t;
    if(held){ ev[3]++; return; }
    if(taken){ ev[17]++; return; }                                                                       // someone else was waiting for exactly this: it is theirs
    // nothing of this cue reached it: pairs race to take it. charge = B line + own Y contact + own context contact
    int best=-1; vector<int> w; for(int s=0;s<3;s++){ int gr=(b+(s==0?0:s==1?15:1))%16; for(int p=gr*W;p<gr*W+W;p++){ int lev; int cg=gOf[2*p+d];
        if(bOf[p]<0) lev=s==0?2:1; else if(bOf[p]==b&&yOf[p]==y&&cg==g) lev=4; else if(bOf[p]==b&&yOf[p]==y&&cg<0) lev=3; else continue;
        int v=lev*16+rnd(16); if(v>best){ best=v; w.clear(); } if(v==best) w.push_back(p); } }
    if(w.empty()){ ev[4]++; return; } int T=80-best;
    for(int r=0;r<2&&w.size()>1;r++){ int lo=99; vector<int> z; for(int p:w){ int v=1+rnd(16); if(v<lo){ lo=v; z.clear(); } if(v==lo) z.push_back(p); } w=z; T+=1+lo; }
    fire.push({t+T,a,g,d,b,y,w,t-D}); }
  void writes(){ while(!fire.empty()&&fire.top().t<=t){ Fire f=fire.top(); fire.pop(); if(k.mineok&&sat[(size_t)f.a*G+f.g]>=f.t0){ ev[18]++; continue; }      // what I was waiting for came in the same visit: the rest was not mine
      for(int p:f.p){ int br=2*p+f.d; if(!((bOf[p]<0||(bOf[p]==f.b&&yOf[p]==f.y))&&(gOf[br]<0||gOf[br]==f.g))){ ev[5]++; continue; }      // taken meanwhile: it no longer fits
        if(find(f.a,br)>=0) continue;
        bOf[p]=f.b; yOf[p]=f.y; gOf[br]=f.g; add(f.a,br,k.born); ev[6]++; } } }
  // ---- a cue fires: who else is wired like me?
  double now(){ return t+slept; } float warm(int q){ return heat[q]*exp((ht[q]-now())/k.tau); }
  float start(int x){ float z=rnd(16); if(x>=A&&k.lead) z+=k.lead*int(3*warm(x-A)+.5f)/3; return min(z,brimv[x]-1); }
  bool lost(){ return k.lose>0&&u()<k.lose; }
  void meet(int a,int g=-1){ for(auto&m:mb[a]) if(m.w>4){ int q=m.q; heat[q]=warm(q); heat[q]+=.125f*(1-heat[q]); ht[q]=now(); } ignite(a,g); }
  vector<int> lit(int r){ vector<int> v; for(int i:row[r]) if(sure(i)) v.push_back(c[i].br); return v; }
  void blank(int q){ if(mem[q].empty()){ if(!hi.empty()) hi[A+q]=-1; while(!row[A+q].empty()) drop(row[A+q].back()); heat[q]=0; } }                         // a bundle nothing drives is blank again
  void leave(int a,int q){ auto&v=mem[q]; v.erase(std::find(v.begin(),v.end(),a)); auto&z=mb[a]; for(size_t j=0;j<z.size();j++) if(z[j].q==q){ z.erase(z.begin()+j); break; } blank(q); }
  void enlist(int a,int q,float w=8){ mb[a].push_back({q,w,{},epoch}); mem[q].push_back(a); }
  bool belongs(int r){ for(auto&m:mb[r]) if(high(A+m.q)) return true; return false; }
  float loud(int r){ if(!on(8)) return 1; float v=0; for(auto&m:mb[r]) if(high(A+m.q)) v=max(v,sag(mem[m.q].size())); return v; }      // a bundle that is on drives all its members at once
  bool told(int r,int b){ for(auto&m:mb[r]) if(m.w>4){ int e=find(A+m.q,b); if(e>=0&&sure(e)) return true; } return false; }                // one of my bundles already lights this branch
  int share(int r,int q){ int s=0; for(int i:row[r]) if(sure(i)&&!told(r,c[i].br)){ int e=find(A+q,c[i].br); s+=e>=0&&sure(e); } return s; }
  void settle(int a){                                                                            // at rest: signal came, another branch of the same context was faster. a loser falls silent, a silent loser lets go
    tmp=row[a]; for(int i:tmp){ int g=gOf[c[i].br]; float to,tb; first(a,g,to,tb); bool doubt=!trust(a,g)&&!split(a,g)&&met[(size_t)a*G+g]&&tb<1e8&&tb<fill(c[i].w/8,vrow(a,g)); if(!met[(size_t)a*G+g]||!trust(a,g)||split(a,g)) tb=1e9; float w=min(to,tb); if(w>1e8||fill(c[i].w/8,vrow(a,g))<=w+1e-4){ if(doubt&&k.fade>0&&sure(i)) c[i].w=pulse(c[i].w,8,false,k.fade); else if(doubt&&k.fade>0){ drop(i); ev[13]++; } continue; }      // against a bundle not yet trusted here: it only fades
       if(sure(i)) c[i].w=4; else { drop(i); ev[13]++; } } }

  // ---- grouping as voltages. theta 64, leak tau 42.7: one unit of current never fills a cell, two do.
  vector<float> V,hi; vector<int> ep; int epoch=0,lead_=-1,tagq=-1,tagn=0; double vt=0; bool alive=false,dirty=true; double kick=-1; float seedt=0;
  vector<int> cc,cq,gx,gq,used,ctxs,cand; vector<float> cur; vector<int> rowsHi; vector<int> blanks; int fired_=0; long log_[8]={0}; bool trace=false; struct Tr{double t;int kind,who,x;}; vector<Tr> tr;
  void note(int k_,int w,int x=0){ log_[k_]++; if(trace) tr.push_back({vt-seedt,k_,w,x}); }
  float& vm(int r){ if(ep[r]!=epoch){ ep[r]=epoch; V[r]=start(r); } return V[r]; }
  bool high(int r){ return hi[r]>vt; }
  void ignite(int a,int g=-1){ seedg=g; if(k.sheet>0&&g<0){ int n_=0; for(int h=0;h<G;h++) if(met[(size_t)a*G+h]&&rnd(++n_)<1) seedg=h; }  if(V.empty()){ V.assign(A+NQ,0); hi.assign(A+NQ,-1); ep.assign(A+NQ,-1); cc.assign(2*P,0); cq.assign(2*P,0); gx.assign(G,0); gq.assign(G,0); cur.assign(A+NQ,0); }
    if(alive) ev[7]++; for(int r:rowsHi) hi[r]=-1; rowsHi.clear(); epoch++; alive=true; dirty=true; lead_=a; tagq=-1; tagn=0; vt=t; seedt=t; raise(a,k.span); kick=sureM(a)?vt+1:-1; touch(); }
  void raise(int r,float how){ if(!high(r)) rowsHi.push_back(r); hi[r]=vt+how; dirty=true; }
  bool odd(int b){ return cc[b]>=2&&!cq[b]; }                                                  // two cues meet where no bundle has spoken
  // ---- context x context: a sheet of crosspoints. two cues meet on line g; if they meet on line h too the crosspoint grows, if they part there it shrinks
  vector<float> peak; bool bound(int g,int h){ float w=sheet[(size_t)g*G+h]; return k.rel>0?w>=k.least&&w>=k.rel*peak[g]:w>=.5f; }      // a crosspoint holds when it is strong for its own line
  bool tied(int g){ return k.sheet<=0||seedg<0||g==seedg||bound(seedg,g); }
  void words(int a,vector<vector<int>>&o){ o.assign(G,{}); for(int i:row[a]) if(sure(i)) o[gOf[c[i].br]].push_back(c[i].br); if(!k.teach) return; static vector<int> say; say.assign(G,-1); for(auto&m:mb[a]) if(m.w>4) for(int e:row[A+m.q]) if(sure(e)){ int g=gOf[c[e].br]; if(o[g].empty()&&trust(a,g)) say[g]=say[g]==-1||(say[g]>=0&&alike(say[g],c[e].br))?c[e].br:-2; }
    for(int g=0;g<G;g++) if(say[g]>=0) o[g].push_back(say[g]); }      // what this cue knows on each line: its own contact, or else the one thing its bundles say where they have come true for it. bundles that differ teach nothing
  void compare(int x,int y){ static vector<vector<int>> p,q; words(x,p); words(y,q); static vector<int> at; at.assign(G,0); for(int g=0;g<G;g++) if(p[g].size()&&q[g].size()){ at[g]=-1; for(int u_:p[g]) for(int v_:q[g]) if(alike(u_,v_)) at[g]=1; }
    for(int g=0;g<G;g++) if(at[g]>0) for(int h=0;h<G;h++) if(h!=g&&at[h]){ for(float*w:{&sheet[(size_t)g*G+h],&sheet[(size_t)h*G+g]}) *w=k.rel>0?*w+k.sheet*((at[h]>0)-*w):min(1.f,max(0.f,*w+(at[h]>0?k.sheet:-k.sheet*k.part_))); }
    if(k.rel>0) for(int g=0;g<G;g++) if(at[g]) peak[g]=*max_element(sheet.begin()+(size_t)g*G,sheet.begin()+(size_t)(g+1)*G); }
  void touch(){ if(k.sheet<=0||seedg<0) return; static vector<vector<int>> p; words(lead_,p); if(p[seedg].empty()) return; int o=-1,n_=0; for(int b:p[seedg]) for(int j:col[b]) if(sure(j)){ int r=c[j].r; if(r<A){ if(r!=lead_&&rnd(++n_)<1) o=r; } else if(k.teach) for(int x:mem[r-A]) if(x!=lead_&&rnd(++n_)<1) o=x; } if(o>=0) compare(lead_,o); }      // a neighbour on a branch the beat began with, whether or not it ever fills
  bool wireup(int b){ return (!k.line||lead_<0||met[(size_t)lead_*G+gOf[b]]); }                          // a cue raises only the context lines it has met
  void currents(){                                                                               // every high row lifts the columns it touches; lifted columns push current into every row on them
    for(int b:used) cc[b]=cq[b]=0; for(int g:ctxs) gx[g]=gq[g]=0; for(int r:cand) cur[r]=0; used.clear(); ctxs.clear(); cand.clear(); blanks.clear(); size_t z=0; for(int r:rowsHi) if(high(r)) rowsHi[z++]=r; else hi[r]=-1; rowsHi.resize(z);
    for(int r:rowsHi) for(int i:row[r]) if(sure(i)&&wireup(c[i].br)&&(r<A||trust(lead_,gOf[c[i].br]))){ int b=c[i].br; if(!cc[b]) used.push_back(b); cc[b]++; if(r>=A) cq[b]++; }
    for(int b:used){ int g=gOf[b]; if(!gx[g]) ctxs.push_back(g); gx[g]++; if(cq[b]) gq[g]++; }
    ref_=1; float&ref=ref_; if(k.ref&&on(1)&&!used.empty()){ ref=0; if(k.ref==3) ref=k.level; else if(k.ref==2){ ref=1; for(int b:used) ref=min(ref,sag(col[b].size())); } else { for(int b:used) ref+=sag(col[b].size()); ref/=used.size(); } }                     // the threshold is taken off the lit branches themselves, so it sags with them. written as current over reference
    for(int b:used){ float load=(on(1)?k.ref==3?min(k.level,sag(col[b].size())):k.ref==2?ref:sag(col[b].size()):1)/ref; bool lone=k.alone>0&&k.sheet>0&&lead_>=0&&!cq[b]; if(lone){ bool mine_=false; for(int i:row[lead_]) mine_|=c[i].br==b&&sure(i); lone=mine_; for(int h:ctxs) if(gq[h]&&(h==gOf[b]||bound(gOf[b],h))) lone=false; }      // no bundle speaks on any line tied to this one: my own contact there pushes harder
      for(int i:col[b]) if(sure(i)){ int r=c[i].r; if(r==lead_) continue; if(cur[r]==0) cand.push_back(r),cur[r]=1e-6; if(!lost()) cur[r]+=load*(lone&&r>=A?1+k.alone:1); } }
    if(k.off>0) for(int r:cand) cur[r]+=k.off*used.size()/ref;                                       // contacts that are off still pass a little from every lifted column
    for(int r:cand){ for(int i:row[r]) if(sure(i)){ int b=c[i].br; if(!cc[b]&&gx[gOf[b]]&&!lost()) cur[r]-=push(i); }      // same context, other pair: pushed down, k.foe per line
      if(r<A&&cur[r]>0&&belongs(r)) cur[r]*=1+(k.hear-1)*loud(r); if(k.back>0&&r<A&&belongs(r)) cur[r]+=k.back*loud(r); }                                                                       // a cue hears better while a bundle of its own is on
    fired_=0; for(int b:used) if(odd(b)) fired_++;                                 // two cues meet where no bundle has spoken yet
    if(fired_>=2){ for(int q=0;q<NQ;q++) if(mem[q].empty()) blanks.push_back(A+q); for(int r:blanks){ cand.push_back(r); cur[r]=2*fired_; } }
    dirty=false; }
  bool fullest(int b){ if(!k.most) return true; for(int x:used) if(x!=b&&gOf[x]==gOf[b]&&(cc[x]>cc[b]||(k.most==2&&cc[x]==cc[b]))) return false; return true; }      // in each context the column with most current fills first
  bool kin(int r,int g){ if(k.sheet<=0||k.pure<=0) return true; float z=0; for(int e:row[r]) if(gOf[c[e].br]!=g) z+=bound(gOf[c[e].br],g)?1:-1; return z>=0; }      // the lines this bundle already holds pull on line g through the sheet
  void wire(){ for(int b:used) if((k.copy==2?cc[b]>=2:cc[b]>=2&&!cq[b]||k.copy&&cq[b])&&fullest(b)) for(size_t j=0;j<rowsHi.size();j++){ int r=rowsHi[j]; if(r<A||!high(r)||find(r,b)>=0||!kin(r,gOf[b])) continue; bool other=false; for(int e:row[r]) other|=sure(e)&&gOf[c[e].br]==gOf[b]; if(other) continue; add(r,b,k.wborn); note(4,r-A,b); } }      // starts silent: outcomes met by its members decide
  void fires(int r,bool own){ V[r]=start(r); ep[r]=epoch;
    if(r<A){ note(1,r); for(int x:cand) if(x<A&&x!=r) V[x]=start(x),ep[x]=epoch; raise(r,k.hold); currents(); wire(); return; }
    int q=r-A; bool blank_=mem[q].empty(); if(k.tire>0&&!own&&!blank_&&!of(lead_,q)){ heat[q]=warm(q)-k.tire*warm(q); ht[q]=now(); }                       // it filled for a stranger: it tires
    note(blank_?2:3,q); for(int x:cand) if(x!=r&&(x>=A||!of(x,q))) V[x]=start(x),ep[x]=epoch;
    if(own){ for(int j=(int)row[lead_].size()-1;j>=0;j--){ if(j>=(int)row[lead_].size()) continue; int i=row[lead_][j]; if(!sure(i)) continue; int e=find(r,c[i].br); if(e>=0&&sure(e)&&!split(lead_,gOf[c[i].br])){ note(6,lead_,c[i].br); { char&z=conf[(size_t)lead_*G+gOf[c[i].br]]; z=max<char>(z,1); } drop(i); ev[12]++; } } }            // bundle right behind the cue: the cue's own contact is spare
    vector<int> hs(rowsHi); if(blank_){ currents(); vector<int> B,X; for(int b:used) if(odd(b)&&fullest(b)) B.push_back(b); if(k.pure>0&&k.sheet>0){ vector<int> N_; for(int b:B) if(tied(gOf[b])) N_.push_back(b); if(N_.size()<2) return; B=N_; } for(int x:hs) if(x<A&&high(x)){ int s=0; for(int i:row[x]) if(sure(i)) s+=count(B.begin(),B.end(),c[i].br); if(s>=2) X.push_back(x); }
      if(X.size()<2) return; for(int x:X){ enlist(x,q); ev[11]++; } for(int b:B) add(r,b,k.qborn); ev[10]++; }
    else for(int x:hs) if(x<A&&high(x)&&(!of(x,q)||of(x,q)->w<=4)&&share(x,q)){ if(Mem*z=of(x,q)) z->w=8; else enlist(x,q); ev[11]++; note(5,x,q); }                         // both on, and they meet on a branch of the cue's own
    if(k.join>0){ Mem*z=of(lead_,q); if(!z){ if(sureM(lead_)){ enlist(lead_,q,k.join); ev[11]++; } } else if(z->w<=4&&z->seen!=epoch){ z->w=pulse(z->w,8,true,k.grow); z->seen=epoch; } }      // the cue and the bundle are on together: a contact grows between them, silent at first
    else if(of(lead_,q)) tagq=-1,tagn=0; else if(sureM(lead_)){ if(tagq==q) tagn++; else tagq=q,tagn=1; if(k.tag){ int o=-1,best=1; vector<int> S=lit(r); for(auto&m:mb[lead_]) if(m.w>4){ int s=0; for(int b:lit(A+m.q)) if(wireup(b)){ bool in=count(S.begin(),S.end(),b),ctx=false; for(int z:S) ctx|=gOf[z]==gOf[b]; s+=in?1:ctx?-2:0; } if(s>best){ best=s; o=m.q; } }
        if(o>=0){ ev[mem[q].size()>mem[o].size()?17:mem[q].size()<mem[o].size()?18:19]++; hi[A+o]=-1; float w=of(lead_,o)->w; leave(lead_,o); enlist(lead_,q,w); ev[14]++; note(7,lead_,q); } tagq=-1; tagn=0; } }                          // fired while the cue's own were quiet: it takes the place of the one most like it
    raise(r,own&&k.stay?max(k.hold,float(k.span-(vt-seedt))):k.hold); currents(); wire(); }
  // where my bundles differ my own contact is the witness. each bundle draws what the witnesses and the undisputed contexts give it, and its hold on me grows or fades with that
  void judge(){ int a=lead_; if(mb[a].size()<2) return; vector<pair<int,float>> D; for(auto&m:mb[a]) if(m.w>4){ float I=0; bool against=false; for(int e:row[A+m.q]) if(sure(e)&&wireup(c[e].br)){ int g=gOf[c[e].br]; int w=0; float str=0; for(int i:row[a]) if(gOf[c[i].br]==g&&sure(i)){ if(alike(c[i].br,c[e].br)) w=1; else if(!w){ w=-1; str=1; } }
        if(w>0) I+=1; else if(w<0){ I-=k.foe*str; against=true; } else if(trust(a,g)&&!split(a,g)) I+=1; }
      if(I>=1.5f) D.push_back({m.q,1}); else if(against) D.push_back({m.q,-1}); }
    for(auto&x:D){ Mem*m=of(a,x.first); m->w=pulse(m->w,8,x.second>0,k.jstep); if(m->w<=4){ leave(a,x.first); ev[16]++; } } dirty=true; }
  void kicks(){ vector<pair<float,int>> v; for(auto&m:mb[lead_]) if(m.w>4) v.push_back({-warm(m.q),m.q}); sort(v.begin(),v.end());                      // busier ones first
    for(size_t j=0;j<v.size();j++){ int q=v[j].second; if(!of(lead_,q)) continue; if(j){ currents(); bool fresh=false; for(int b:lit(A+q)) if(wireup(b)) fresh|=!cq[b]; if(!fresh&&k.spare>0){ Mem*m=of(lead_,q); m->w=pulse(m->w,8,false,k.spare); ev[15]++; if(m->w<=4){ leave(lead_,q); continue; } } }      // it lit nothing that was not lit already: spare
      fires(A+q,true); }
    if(k.judge) judge(); }
  void part(){ if(k.join>0&&k.join<=4&&lead_>=0) for(size_t j=0;j<mb[lead_].size();) if(mb[lead_][j].w<=4&&mb[lead_][j].seen!=epoch) leave(lead_,mb[lead_][j].q); else j++; }
  void flow(double until){ while(alive&&vt<until-1e-9){ vt+=k.dt; if(vt-seedt>k.span){ alive=false; part(); break; } if(kick>=0&&vt>=kick){ kick=-1; kicks(); }
      for(int r:rowsHi) if(!high(r)){ dirty=true; break; } if(dirty){ currents(); wire(); if(dirty) currents(); }
      int w=-1; float best=0; for(int r:cand){ float I=cur[r]; float&v=vm(r); v+=k.dt*(I-v/TAU); if(v<0) v=0; float o=v-brimv[r]-offv[r]/ref_; if(o>=0&&!(r<A&&high(r))&&(w<0||o>best)){ w=r; best=o; } }
      if(w>=0) fires(w,false); } }
  void go(){ flow(t); }
  void step(const int*a,int na,const int*g,int ng,const int*b,int nb,const int*y,int ny){
    go(); ends(); writes(); for(int i=0;i<na;i++) for(int j=0;j<ng;j++) visit(a[i],g[j]);
    for(int j=0;j<nb;j++) for(auto&q:cue) for(int d=0;d<2;d++) if(abs(t-q.t-DL[d])<=n) prime.push_back({t,q.a,q.g,d,b[j]});
    for(int j=0;j<ny;j++) { bool taken=false; if(k.claim) for(auto&p:prime) if(p.t==t-BY) taken|=waiting(p.a,p.g,p.d,p.b,y[j]); for(size_t i=0;i<prime.size();i++) if(prime[i].t==t-BY){ Prime p=prime[i]; outcome(p.a,p.g,p.d,p.b,y[j],taken); } }
    while(!cue.empty()&&cue[0].t<t-DL[1]-n) cue.erase(cue.begin()); size_t z=0; while(z<prime.size()&&prime[z].t<t-BY) z++; prime.erase(prime.begin(),prime.begin()+z); t++; }
  long beats=0; void rest(int nights){                                                                         // no input. every cue beats at its own slightly uneven pace; a beat runs its course before the next
    int keep=t; alive=false; vector<pair<double,int>> h; for(int a=0;a<A;a++) if(!row[a].empty()||!mb[a].empty()) h.push_back({u(),a}); auto cmp=greater<pair<double,int>>(); make_heap(h.begin(),h.end(),cmp);
    while(!h.empty()&&h.front().first<nights){ pop_heap(h.begin(),h.end(),cmp); auto x=h.back(); h.pop_back(); int a=x.second; beats++; meet(a); if(k.drain==2) settle(a);
      t+=k.span; flow(t); if(alive) part(); alive=false; if(k.drain==1) settle(a);                                    // first it looks for company, then it lets go of what lost
      h.push_back({x.first+.75+.5*u(),a}); push_heap(h.begin(),h.end(),cmp); }
    slept+=t-keep; t=keep; }
};
extern "C"{
 Net* make(int A,int G,int W,int NQ,int n,int seed,float fail,float shake,float spread,float lose,int lead,float tau,int drain,float born,float mstep,float hold,float rho,float span,float off,float dt,int echo,int d1,int d2,int by,float qborn,float spare,float wborn,float foe,int pw,int tag,float hear,int one,int copy,int line,int volt,int part,float leak,int ref,float offs,float back,int stay,float join,float grow,float early,float tire,int claim,int mineok,int path,int most,int judge,float level,float sheet,float part_,float pure,float alone,float dawn,float rel,float least,int meek,int teach,float jstep,int conf,float fade){ return new Net(A,G,W,NQ,n,seed,{fail,shake,spread,lose,lead,tau,drain,born,mstep,hold,rho,span,off,dt,echo,d1,d2,by,qborn,spare,wborn,foe,pw,tag,hear,one,copy,line,volt,part,leak,ref,offs,back,stay,join,grow,early,tire,claim,mineok,path,most,judge,level,sheet,part_,pure,alone,dawn,rel,least,meek,teach,jstep,conf,fade}); }
 float when(Net*m,int a,int g){ float x,y; m->first(a,g,x,y); return min(x,y); } int widest(Net*m,int what){ size_t z=0; if(what) for(auto&v:m->mem) z=max(z,v.size()); else for(auto&v:m->col) z=max(z,v.size()); return z; }
 void sheet(Net*m,float*o){ for(size_t i=0;i<m->sheet.size();i++) o[i]=m->sheet[i]; }
 int crossing(Net*m,int a,int g){ return m->conf[(size_t)a*m->G+g]; }
 void brims(Net*m,float*o){ for(size_t i=0;i<m->brimv.size();i++) o[i]=m->brimv[i]+m->offv[i]; }
 void kill(Net*m){ delete m; } void step(Net*m,int*a,int na,int*g,int ng,int*b,int nb,int*y,int ny){ m->step(a,na,g,ng,b,nb,y,ny); } void nap(Net*m,int k){ m->rest(k); } int rd(Net*m,int a,int g,int*o){ return m->read(a,g,o); }
 int probe(Net*m,int a,float*o){ m->meet(a); m->currents(); for(int r=0;r<m->A+m->NQ;r++) o[r]=0; for(int r:m->cand) o[r]=m->cur[r]; int h=m->used.size(); m->alive=false; return h; }
 void vlog(Net*m,long*o){ memcpy(o,m->log_,sizeof(m->log_)); } int trace(Net*m,int a,float*o,int cap){ m->trace=true; m->tr.clear(); int k=m->t; m->meet(a); m->t+=m->k.span; m->flow(m->t); m->alive=false; m->t=k; m->trace=false; int n=0; for(auto&x:m->tr) if(n<cap){ o[4*n]=x.t;o[4*n+1]=x.kind;o[4*n+2]=x.who;o[4*n+3]=x.x; n++; } return n; }
 int members(Net*m,int a,int*q,float*w){ int k=0; for(auto&x:m->mb[a]) if(k<64){ q[k]=x.q; w[k++]=x.w; } return k; } void events(Net*m,long*o){ memcpy(o,m->ev,sizeof(m->ev)); o[22]=m->same; o[23]=m->differ; o[21]=m->beats; } void replay(Net*m,int on){ m->replay=on; } float warmth(Net*m,int q){ return m->warm(q); }
 int contacts(Net*m,int*o,float*w,int cap){ int k=0; for(auto&x:m->c) if(x.on&&k<cap){ int*v=o+6*k; v[0]=x.r;v[1]=x.br/2;v[2]=x.br&1;v[3]=m->gOf[x.br];v[4]=m->bOf[x.br/2];v[5]=m->yOf[x.br/2]; w[k++]=x.w; } return k; }
}
