// Q3-Broad untouched, and one more thing done to it from outside: devices die.
#include "../bioF7Q3Broad/broad.cpp"
extern "C" void hurt(Net*m,float p,int seed){ mt19937 r(seed); auto die=[&]{ return (r()>>8)/16777216.f<p; };
  for(int a=0;a<m->A;a++){ auto&O=m->own[a]; O.erase(remove_if(O.begin(),O.end(),[&](const Own&){return die();}),O.end()); for(auto&b:m->been[a]) if(b&&die()) b=0; for(auto it=m->hold[a].begin();it!=m->hold[a].end();) if(die()){ m->q[it->first].mem.erase(a); it=m->hold[a].erase(it); } else ++it; }
  for(auto&c:m->q) if(c.on){ for(auto&x:c.line) if(x.e>=0&&die()) x={}; } }
