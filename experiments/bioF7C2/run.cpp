#include "../bioE0/learner.h"
int main(int argc,char**argv){
 assert(argc==3);method=0;rate=.0625;
 for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++)for(int type:{0,5}){
  Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
  Sim base(n);base.tune(n,seed);
  for(int rev:{0,1})for(char arm:string("NPLH")){
   Learner z(n,base,22,F,seed);
   mt19937 ord(seed+2222),diag(6000000+16*seed+type*2+rev);
   int m=z.check(rev),trace[M]={};
   cout<<"S,"<<seed<<','<<type<<','<<rev<<','<<arm<<','<<m<<'\n';
   for(int epoch=0;epoch<32;epoch++){
    int o[]={0,1,2,3};shuffle(o,o+4,ord);
    for(int j:o){
     bool good=z.run(j)==(rev^(j/2)^(j%2));assert(good==bool(m&(1<<j)));
     if(good){
      for(int q:valid)if(trace[q]<3){
       int i=q/8;auto e=n.e[i][q%8];int delta=(3-2*abs(z.weight(q)))*n.sign[e.j];
       for(int t=3+e.d;t<25;t++)if(z.s.x[t-e.d][e.j]&&
        (z.s.v[t][i]+delta>=z.th[i])!=bool(z.s.x[t][i])){trace[q]++;break;}
      }
      cout<<"C,"<<j<<'\n';continue;
     }
     z.change(-1);
     vector<pair<int,double>> prob;vector<int> edits,alt;
     for(int q:valid)if(z.probe[q]>0){
      double p=-expm1(-rate*z.probe[q])*4294967296.;
      if(arm=='N')prob.emplace_back(q,p);
      if(z.g()<p)edits.push_back(q);
     }
     int am=-1,tries=0;
     if(arm=='N'&&edits.size()>=2){
      while(tries<32){
       tries++;alt.clear();
       for(auto [q,p]:prob)if(diag()<p)alt.push_back(q);
       if(alt.size()==edits.size()){
        for(int q:alt)z.flip(q);
        am=z.check(rev);
        for(int q:alt)z.flip(q);
        break;
       }
      }
      if(am<0)alt.clear();
     }
     bitset<N> stop;int marked=0;
     for(int q:edits)if(trace[q]){stop.set(q/8);marked++;}
     int used=0;
     for(int q:edits){
      bool reject=(arm=='P'&&trace[q])||(arm=='L'&&stop[q/8])||(arm=='H'&&2*marked>=int(edits.size()));
      if(!reject){z.flip(q);used++;}
     }
     if(used)m=z.check(rev);
     cout<<"E,"<<j<<','<<m<<','<<used<<','<<tries<<','<<am<<','<<edits.size();
     for(int q:edits)cout<<','<<(4*q+trace[q]);
     for(int q:alt)cout<<','<<(4*q+trace[q]);
     cout<<'\n';
     for(int q:edits)if(trace[q])trace[q]--;
    }
   }
   assert(m==z.check(rev));
  }
 }
}
