// Pulses in, a sheet of sleeping cells, one awake. Nothing looks for a maximum: cells fill, the first answer runs back down the lines and switches them off.
#include <bits/stdc++.h>
using namespace std;
struct Knob{ int n,d1,d2,by,side,reach,alone; float up,dn,born,leak,say,grip,trust,blank,span,back,spread,shake,fail,ebb,part,miss; };
struct Word{ int e=-1; float w=0; int by=-1; };
struct Cell{ vector<Word> line; set<int> mem; bool on=false; float brim=1; };
struct Own{ int g,e; float w; };
struct Visit{ int t,a,g; vector<int> got; vector<array<int,3>> half; };
struct Net{ int A,G,S,DL[2]; Knob k; mt19937 rng; vector<Cell> q; vector<vector<Own>> own; vector<map<int,float>> hold; int t=0; deque<Visit> open_; map<array<int,3>,int> id; vector<array<int,3>> name; long woke=0,slept=0,twin=0,beats=0;
  Net(int A_,int G_,int seed,Knob k_):A(A_),G(G_),S(k_.side),k(k_),rng(seed*7919+5),q(k_.side*k_.side),own(A_),hold(A_){ DL[0]=k.d1;DL[1]=k.d2; for(auto&c:q){ c.line.assign(G,{}); c.brim=max(.3f,1+k.spread*(2*u()-1)); } q[S/2*S+S/2].on=true; }
  float u(){ return (rng()>>8)/16777216.f; } float jolt(float x){ return k.fail>0&&u()<k.fail?0:k.shake>0?x*max(0.f,1+k.shake*(2*u()-1)*1.7f):x; }
  bool near_on(int i){ int x=i%S,y=i/S; for(int dy=-k.reach;dy<=k.reach;dy++) for(int dx=-k.reach;dx<=k.reach;dx++){ int X=x+dx,Y=y+dy; if((dx||dy)&&X>=0&&Y>=0&&X<S&&Y<S&&q[Y*S+X].on) return true; } return i==S/2*S+S/2; }      // a sleeping cell can fill only beside one that is awake
  void sleep(int i){ for(int a:q[i].mem) hold[a].erase(i); q[i].mem.clear(); q[i].on=false; slept++; }
  struct Lit{ int g; vector<int> e; vector<float> w; bool live=true; float has(int x)const{ if(x>=0) for(size_t i=0;i<e.size();i++) if(e[i]==x) return w[i]; return 0; } };
  void beat(int a){ beats++; vector<Lit> O; for(int g=0;g<G;g++){ float m=0; for(auto&o:own[a]) if(o.g==g) m=max(m,o.w); if(m<=0) continue; vector<pair<float,int>> v; for(auto&o:own[a]) if(o.g==g&&o.w>=.5f*m) v.push_back({-o.w-.01f*u(),o.e}); sort(v.begin(),v.end()); Lit l; l.g=g; for(auto&x:v) l.e.push_back(x.second),l.w.push_back(min(1.f,-x.first/m)); O.push_back(l); } if(O.empty()) return;
    vector<int> C; for(int i=0;i<(int)q.size();i++){ if(q[i].on){ bool z=false; for(auto&l:O) z|=l.has(q[i].line[l.g].e)>0; if(z) C.push_back(i); } else if(near_on(i)) C.push_back(i); }
    vector<float> V(C.size(),0); vector<char> done(C.size(),0); vector<int> fired; float now=0; priority_queue<pair<float,int>,vector<pair<float,int>>,greater<>> echo; auto cur=[&](int i){ float I=0; for(auto&l:O) if(l.live){ if(!q[i].on) I+=k.blank; else I+=l.has(q[i].line[l.g].e)*q[i].line[l.g].w; } return I; };
    vector<float> I(C.size()); for(size_t z=0;z<C.size();z++) I[z]=cur(C[z]);
    while(now<k.span){ float dt=k.span-now; int w=-1; for(size_t z=0;z<C.size();z++) if(!done[z]&&I[z]>0){ float d=(q[C[z]].brim-V[z])/I[z]; if(d<dt) dt=max(0.f,d),w=z; } bool ret=false; if(!echo.empty()&&echo.top().first-now<=dt){ dt=max(0.f,echo.top().first-now); ret=true; }
      for(size_t z=0;z<C.size();z++) if(!done[z]) V[z]+=I[z]*dt; now+=dt;
      if(ret){ int i=echo.top().second; echo.pop(); vector<Lit*> mine; for(auto&l:O) if(l.live&&(!q[i].on||l.has(q[i].line[l.g].e)>0)) mine.push_back(&l); if(mine.empty()||(!q[i].on&&mine.size()<(k.alone?1:2))) continue; fire(a,i,O); fired.push_back(i); for(auto*l:mine) l->live=false; for(size_t z=0;z<C.size();z++) I[z]=cur(C[z]); continue; }      // the answer has run back: the lines it spoke for go quiet, and only then does it learn. an answer that finds them quiet already was a stray
      if(w<0) break; done[w]=1; echo.push({now+k.back,C[w]}); }
    if(fired.size()>1) twin++;
    // hold: a cell that had the same to say but was beaten to it loses a whole step. one that says otherwise loses a small pulse for each such line. silence is no evidence
    for(auto it=hold[a].begin();it!=hold[a].end();){ int i=it->first; float no=0; bool yes=false; for(auto&l:O) if(q[i].line[l.g].e>=0){ if(l.has(q[i].line[l.g].e)>0) yes=true; else no++; } if(find(fired.begin(),fired.end(),i)==fired.end()&&(it->second-=yes?k.grip:k.part*no)<=0){ q[i].mem.erase(a); it=hold[a].erase(it); if(q[i].mem.empty()) q[i].on=false,slept++; } else ++it; } }
  void fire(int a,int i,vector<Lit>&O){ Cell&c=q[i];
    if(!c.on){ c.on=true; woke++; c.line.assign(G,{}); for(auto&l:O) if(l.live) c.line[l.g]={l.e[0],k.born,a}; }      // a blank cell takes the lines nobody has answered
    else { int fresh=0; for(auto&l:O) fresh+=l.has(c.line[l.g].e)>0&&(k.alone||c.line[l.g].by!=a);      // lines that somebody else left here. two of them together count, my own echo does not
      for(auto&l:O){ auto&x=c.line[l.g]; if(l.has(x.e)>0){ if(k.alone||(fresh>=2&&x.by!=a)) x.w=min(1.f,x.w+jolt(k.up)); x.by=a; } else if(x.e<0){ if(l.live) x={l.e[0],k.born,a}; } else { x.w-=jolt(k.dn); if(x.w<=0) x={}; } } }
    float&h=hold[a][i]; h=min(1.f,h+k.grip); c.mem.insert(a); }
  void close(Visit&v){ auto&O=own[v.a]; for(auto&o:O) if(o.g==v.g){ if(find(v.got.begin(),v.got.end(),o.e)==v.got.end()) o.w*=1-k.miss; else o.w=min(1.f,o.w+jolt(.25f)); } for(int e:v.got){ bool f=false; for(auto&o:O) f|=o.g==v.g&&o.e==e; if(!f) O.push_back({v.g,e,.5f}); } O.erase(remove_if(O.begin(),O.end(),[](const Own&o){return o.w<.1f;}),O.end());
    beat(v.a); }
  void step(const int*a,int na,const int*g,int ng,const int*b,int nb,const int*y,int ny){ while(!open_.empty()&&open_[0].t+DL[1]+k.by+k.n<t){ Visit v=open_[0]; open_.pop_front(); close(v); }
    for(int i=0;i<na;i++) for(int j=0;j<ng;j++) open_.push_back({t,a[i],g[j],{},{}});
    for(auto&v:open_){ for(int j=0;j<nb;j++) for(int d=0;d<2;d++) if(abs(t-v.t-DL[d])<=k.n) v.half.push_back({t,d,b[j]}); for(int j=0;j<ny;j++) for(auto&h:v.half) if(h[0]==t-k.by){ array<int,3> e={h[1],h[2],y[j]}; auto it=id.find(e); if(it==id.end()){ it=id.insert({e,(int)name.size()}).first; name.push_back(e); } if(find(v.got.begin(),v.got.end(),it->second)==v.got.end()) v.got.push_back(it->second); } } t++; }
  void night(){ vector<int> o; for(int a=0;a<A;a++) if(!own[a].empty()) o.push_back(a); shuffle(o.begin(),o.end(),rng); for(int a:o) beat(a); if(k.ebb>0) for(auto&O:own){ for(auto&x:O) x.w-=k.ebb*(1-x.w); O.erase(remove_if(O.begin(),O.end(),[](const Own&o){return o.w<.1f;}),O.end()); }      // a contact made once ebbs night by night, one that has come back until it is full stays
    for(size_t i=0;i<q.size();i++) if(q[i].on){ bool any=false; for(auto&l:q[i].line) if(l.e>=0){ l.w-=k.leak; if(l.w<=0) l={}; else any=true; } if(!any) sleep(i); } }
  int read(int a,int g){ map<int,float> s; for(auto&o:own[a]) if(o.g==g) s[o.e]+=k.trust*o.w; for(auto&h:hold[a]){ auto&l=q[h.first].line[g]; if(l.e>=0&&l.w>=k.say) s[l.e]+=l.w*h.second; } int e=-1; float top=0; for(auto&x:s) if(x.second>top) top=x.second,e=x.first; return e; }
};
extern "C"{ Net* make(int A,int G,int seed,int n,int d1,int d2,int by,int side,int reach,int alone,float up,float dn,float born,float leak,float say,float grip,float trust,float blank,float span,float back,float spread,float shake,float fail,float ebb,float part,float miss){ return new Net(A,G,seed,{n,d1,d2,by,side,reach,alone,up,dn,born,leak,say,grip,trust,blank,span,back,spread,shake,fail,ebb,part,miss}); } void gone(Net*m){ delete m; }
 void step(Net*m,int*a,int na,int*g,int ng,int*b,int nb,int*y,int ny){ m->step(a,na,g,ng,b,nb,y,ny); } void night(Net*m){ m->night(); } int rd(Net*m,int a,int g,int*o){ int e=m->read(a,g); if(e<0) return 0; o[0]=m->DL[m->name[e][0]]; o[1]=m->name[e][1]; o[2]=m->name[e][2]; return 1; }
 void count(Net*m,int*o){ int on=0,firm=0,sure=0,own=0,hold=0; for(auto&c:m->q) if(c.on){ on++; int z=0; for(auto&l:c.line) z+=l.e>=0&&l.w>=m->k.say; sure+=z; firm+=z>0; } for(int a=0;a<m->A;a++){ own+=m->own[a].size(); hold+=m->hold[a].size(); } int v[]={on,firm,sure,own,hold,(int)m->woke,(int)m->slept}; memcpy(o,v,sizeof v); }
 void map_(Net*m,int*o){ for(size_t i=0;i<m->q.size();i++){ int z=0; for(auto&l:m->q[i].line) z+=l.e>=0&&l.w>=m->k.say; o[i]=m->q[i].on?1+z:0; } }
}
