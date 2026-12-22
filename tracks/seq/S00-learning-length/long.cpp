
#include "observed.h"
// arm N: repo rule. arm W: same number of edits as N's draw would make, but positions uniform among valid lines (no backward signal for WHERE)
// arm X: N + reject any loss of already-correct rows (global diagnostic)
int main(int argc,char**argv){
 method=0;rate=.0625;int EP=atoi(argv[3]);
 for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++)for(int type:{0,5}){
  Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
  Sim base(n);base.tune(n,seed);
  for(int rev:{0,1})for(char arm:string("NWX")){
   Learner z(n,base,22,F,seed);
   mt19937 ord(seed+2222),ex(seed+3000000);
   int m=z.check(rev);long w=0;int ever=0;
   cout<<seed<<','<<type<<','<<rev<<','<<arm<<','<<m;
   for(int ep=1;ep<=EP;ep++){
    int o[]={0,1,2,3};shuffle(o,o+4,ord);
    for(int j:o){
     if(m>>j&1)continue;
     bool good=z.run(j)==(rev^(j/2)^(j%2));assert(!good);
     z.change(-1);vector<int> e;
     for(int q:valid)if(z.probe[q]>0&&double(z.g())/4294967296.<-expm1(-rate*z.probe[q]))e.push_back(q);
     if(arm=='W'){int k=e.size();set<int>s;while((int)s.size()<k)s.insert(valid[ex()%valid.size()]);e.assign(s.begin(),s.end());}
     for(int q:e)z.flip(q);
     int p=e.empty()?m:z.check(rev);
     if(arm=='X'&&(m&~p)){for(int q:e)z.flip(q);}else{m=p;w+=e.size();}
    }
    if((ep&(ep-1))==0)cout<<','<<m;
   }
   cout<<','<<w<<'\n';
  }
 }
}
