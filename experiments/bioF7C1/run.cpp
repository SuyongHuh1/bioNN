#include "observed.h"
int main(int argc,char**argv){
 assert(argc==3);method=0;rate=.0625;
 for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++)for(int type:{0,5}){
  Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
  Sim base(n);base.tune(n,seed);
  for(int rev:{0,1})for(char arm:string("NOGD")){
   Learner z(n,base,22,F,seed);
   mt19937 ord(seed+2222),extra(seed+3000000);
   int m=z.check(rev);
   cout<<"S,"<<seed<<','<<type<<','<<rev<<','<<arm<<','<<m<<'\n';
   for(int epoch=0;epoch<32;epoch++){
    int o[]={0,1,2,3};shuffle(o,o+4,ord);
    for(int j:o){
     bool good=z.run(j)==(rev^(j/2)^(j%2));assert(good==bool(m&(1<<j)));
     if(good){cout<<"C,"<<j<<'\n';continue;}
     z.reach=false;z.change(-1);
     vector<int> edits;
     double total=0;int cnt=0;
     for(int q:valid)if(z.probe[q]>0){
      cnt++;double h=rate*z.probe[q];total+=h;
      if(double(z.g())/4294967296.<-expm1(-h))edits.push_back(q);
     }
     int natural=edits.size();assert(!cnt||z.reach);
     if(arm!='N'&&cnt&&!natural){
      double u=generate_canonical<double,53>(extra);
      double threshold=-log1p(-u*(-expm1(-total))),cumulative=0;
      for(int q:valid)if(z.probe[q]>0){
       double h=rate*z.probe[q];cumulative+=h;
       if(edits.empty()){
        if(cumulative>threshold)edits.push_back(q);
       }else if(double(extra())/4294967296.<-expm1(-h))edits.push_back(q);
      }
      assert(!edits.empty());
     }
     for(int q:edits)z.flip(q);
     int proposal=edits.empty()?m:z.check(rev);
     bool reject=(arm=='G'&&(m&~proposal))||(arm=='D'&&__builtin_popcount(proposal)<__builtin_popcount(m));
     if(reject){for(int q:edits)z.flip(q);}
     else m=proposal;
     cout<<"E,"<<j<<','<<z.reach<<','<<cnt<<','<<natural<<','<<proposal<<','<<m;
     for(int q:edits)cout<<','<<q;
     cout<<'\n';
    }
   }
   assert(z.check(rev)==m);
  }
 }
}
