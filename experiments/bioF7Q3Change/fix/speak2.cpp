// The memory speaks for itself. A question lights the cue and one context. Whatever contact is lit lets its charge go onto the line of its answer; the lines leak; as long as a line stands above a threshold it holds its wire up. The length of that pulse is the message.
// Nothing here writes: it only reads the state that work.cpp has grown.
#include "work2.cpp"
struct Say{ float own,mark,mem,rate,quantum,tau,theta,win,read,thr,leak,fresh,most,held; };
static float still(unsigned x){ x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; x^=x>>16; float a=(x&0xffff)/65536.f,b=(x>>16)/65536.f; return sqrt(-2*log(a+1e-6f))*cos(6.2831853f*b); }      // a part is a little off, and stays so
extern "C" int speak(Net*m,int a,int g,const float*f,int seed,int*ev,float*len,double*stat,int most){
  Say p; memcpy(&p,f,sizeof p); mt19937 rng(seed*2654435761u+a*7919u+g); normal_distribution<float> N(0,1); unsigned chip=seed*40503u+17;
  auto noisy=[&](float x){ return p.read>0?max(0.f,x*(1+p.read*N(rng))):x; }; auto thr=[&](unsigned id){ return max(.2f,1+p.thr*still(chip^id*2654435761u)); }; auto age=[&](float l){ return p.fresh>0?l:1.f; };
  map<int,float> Q; map<int,int> up; struct Cell_{ int i; float tie,v=0,th; }; vector<Cell_> C; for(auto&h:m->hold[a]) C.push_back({h.first,h.second,0,thr(1000003u+h.first)}); map<int,float> vb; long pulses=0;
  auto mine=[&](int e,float x){ Q[e]+=noisy(x); };
  float mineLit=0; for(auto&x:m->own[a]) if(x.s/2==g&&x.w>=.3f) mineLit=max(mineLit,x.lit); auto aged=[&](const Own&x){ return x.w>=.3f&&mineLit>0?x.lit/mineLit*pow(mineLit,FADE):x.lit; };      // among my own the newest still counts most; against the others a contact I lived does not fade
  auto lets=[&](int b,float gain,bool self){ for(auto&x:m->own[b]) if(x.s/2==g) mine(x.e,gain*(self?p.own:1)*(self?x.w:min(x.w,p.held))*age(self?aged(x):x.lit)); for(int s=2*g;s<2*g+2;s++) if(m->been[b][s]){ float v=0; int e=m->voice(b,s,nullptr,&v); if(e>=0) mine(e,gain*(self?p.mark*p.held:min(v,p.held))*age(m->when[b][s])); } };
  int W=p.win,t=0; float keep=exp(-1/p.tau);
  for(;t<p.most;t++){ if(t<W){ lets(a,1.f/W,true); for(auto&c:C){ c.v+=c.tie*p.rate/W; if(c.v>=c.th){ c.v-=c.th; pulses++; for(int b:m->q[c.i].mem) if(b!=a){ float&v=vb[b]; v+=m->hold[b][c.i]; float th=p.quantum*thr(b); while(v>=th){ v-=th; pulses++; lets(b,p.mem*p.quantum/p.rate,false); } } } } }
    bool any=false; for(auto&q:Q){ float th=p.theta*thr(2000003u+q.first*64u+g); q.second*=p.leak>0?exp(-1/(p.tau*max(.5f,1+p.leak*still(chip^(3000017u+q.first*64u+g))))):keep; if(q.second>th) up[q.first]++,any=true; } if(t>=W&&!any) break; }
  int n=0; for(auto&u:up) if(n<most) ev[n]=u.first,len[n++]=u.second; stat[0]+=t; stat[1]+=pulses; stat[2]+=vb.size(); stat[3]++; return n; }
