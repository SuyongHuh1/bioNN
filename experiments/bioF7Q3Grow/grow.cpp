// A memory that starts as one cell. A cell holds one word per context line. A cue holds its own contacts, and a hold on the cells that spoke for it.
#include <bits/stdc++.h>
using namespace std;
struct Knob{ int start,both,echo,wakes; float up,dn,born,leak,say,grip,trust; };
struct Word{ int e=-1; float w=0; int by=-1; };
struct Cell{ vector<Word> line; set<int> mem; bool on=false; int age=0; };
struct Own{ int g,e; float w; };
struct Net{ int A,G; Knob k; mt19937 rng; vector<Cell> q; vector<vector<Own>> own; vector<map<int,float>> hold; long woke=0,slept=0;
  Net(int A_,int G_,int seed,Knob k_):A(A_),G(G_),k(k_),rng(seed*7919+5),own(A_),hold(A_){ for(int i=0;i<k.start;i++) wake(); woke=0; }
  int wake(){ int i=0; while(i<(int)q.size()&&q[i].on) i++; if(i==(int)q.size()) q.push_back({}); q[i].line.assign(G,{}); q[i].mem.clear(); q[i].on=true; q[i].age=0; woke++; return i; }
  void sleep(int i){ for(int a:q[i].mem) hold[a].erase(i); q[i].mem.clear(); q[i].on=false; slept++; }
  void beat(int a){ vector<Own*> O; for(int g=0;g<G;g++){ Own*b=nullptr; for(auto&o:own[a]) if(o.g==g&&(!b||o.w>=b->w)) b=&o; if(b) O.push_back(b); } if(O.empty()) return;      // one word per line here too: the strongest contact speaks for the line
    int n=O.size(); vector<char> left(n,1),tried(n,0),won(q.size(),0);
    while(true){ int best=-1; float top=0; for(size_t i=0;i<q.size();i++) if(q[i].on&&!won[i]){ float I=0; for(int j=0;j<n;j++) if(left[j]&&q[i].line[O[j]->g].e==O[j]->e) I+=q[i].line[O[j]->g].w; if(I>top){ top=I; best=i; } }      // every cell listens at once. the one with most current fills first and silences the lines it spoke for
      if(best<0) break; won[best]=1; Cell&c=q[best]; int same=0; for(int j=0;j<n;j++) same+=c.line[O[j]->g].e==O[j]->e&&(k.echo<2||c.line[O[j]->g].by!=a);
      for(int j=0;j<n;j++){ auto&l=c.line[O[j]->g]; if(l.e==O[j]->e){ left[j]=0; if(same>=k.both&&(k.echo==1||l.by!=a)) l.w=min(1.f,l.w+k.up); l.by=a; } else if(l.e<0){ if(left[j]){ l={O[j]->e,k.born,a}; tried[j]=1; } } else { l.w-=k.dn; if(l.w<=0) l={}; } }      // agree: grow, if two lines came together. differ: shrink. an emptied line takes the next word offered
      float&h=hold[a][best]; h=min(1.f,h+k.grip); c.mem.insert(a); }
    for(auto it=hold[a].begin();it!=hold[a].end();){ int i=it->first; if(!won[i]&&(it->second-=k.grip)<=0){ q[i].mem.erase(a); it=hold[a].erase(it); if(q[i].mem.empty()) q[i].on=false,slept++; } else ++it; }
    vector<int> rest; for(int j=0;j<n;j++) if(left[j]&&!tried[j]) rest.push_back(j); if((int)rest.size()<k.wakes) return;      // nobody speaks for these: together they wake a sleeping neighbour
    int i=wake(); for(int j:rest) q[i].line[O[j]->g]={O[j]->e,k.born,a}; hold[a][i]=k.grip; q[i].mem.insert(a); }
  void live(int a,int g,int e){ bool f=false; for(auto&o:own[a]) if(o.g==g){ if(o.e==e){ o.w=min(1.f,o.w+.25f); f=true; } else o.w*=.7f; } if(!f) own[a].push_back({g,e,.5f}); auto&O=own[a]; O.erase(remove_if(O.begin(),O.end(),[](const Own&o){return o.w<.1f;}),O.end()); beat(a); }
  void night(){ vector<int> o(A); iota(o.begin(),o.end(),0); shuffle(o.begin(),o.end(),rng); for(int a:o) beat(a); for(size_t i=0;i<q.size();i++) if(q[i].on){ q[i].age++; bool any=false; for(auto&l:q[i].line) if(l.e>=0){ l.w-=k.leak; if(l.w<=0) l={}; else any=true; } if(!any) sleep(i); } }
  int read(int a,int g){ map<int,float> s; for(auto&o:own[a]) if(o.g==g) s[o.e]+=k.trust*o.w; for(auto&h:hold[a]){ auto&l=q[h.first].line[g]; if(l.e>=0&&l.w>=k.say) s[l.e]=max(s[l.e],0.f)+l.w*h.second; } int e=-1; float top=0; for(auto&x:s) if(x.second>top) top=x.second,e=x.first; return e; }
};
extern "C"{ Net* make(int A,int G,int seed,int start,int both,int echo,int wakes,float up,float dn,float born,float leak,float say,float grip,float trust){ return new Net(A,G,seed,{start,both,echo,wakes,up,dn,born,leak,say,grip,trust}); } void gone(Net*m){ delete m; }
 void live(Net*m,int a,int g,int e){ m->live(a,g,e); } void night(Net*m){ m->night(); } int rd(Net*m,int a,int g){ return m->read(a,g); }
 int hand(Net*m){ int n=0; for(int a=0;a<m->A;a++){ auto&O=m->own[a]; auto e=remove_if(O.begin(),O.end(),[&](const Own&x){ for(auto&h:m->hold[a]){ auto&l=m->q[h.first].line[x.g]; if(l.e==x.e&&l.w>=m->k.say) return true; } return false; }); n+=O.end()-e; O.erase(e,O.end()); } return n; }      // give away every contact a firm cell already speaks for
 void count(Net*m,int*o){ int on=0,firm=0,words=0,sure=0,own=0,hold=0,spare=0; for(auto&c:m->q) if(c.on){ on++; int z=0; for(auto&l:c.line) if(l.e>=0) words++,z+=l.w>=m->k.say; sure+=z; firm+=z>0; } for(int a=0;a<m->A;a++){ own+=m->own[a].size(); hold+=m->hold[a].size(); for(auto&x:m->own[a]) for(auto&h:m->hold[a]) if(m->q[h.first].line[x.g].e==x.e&&m->q[h.first].line[x.g].w>=m->k.say){ spare++; break; } } int v[]={on,firm,words,sure,own,hold,spare,(int)m->woke,(int)m->slept}; memcpy(o,v,sizeof v); }
}
