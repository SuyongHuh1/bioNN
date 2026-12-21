#include "../bioE0/learner.h"
int main(int argc,char**argv){
 assert(argc==3);method=0;rate=.0625;
 for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++)for(int type:{0,5}){
  Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
  Sim base(n);base.tune(n,seed);
  for(int rev:{0,1})for(char arm:string("NRLO")){
   Learner z(n,base,22,F,seed);
   mt19937 ord(seed+2222),diag(6000000+16*seed+type*2+rev),coin(9000000+16*seed+type*2+rev);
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
      prob.emplace_back(q,p);
      if(z.g()<p)edits.push_back(q);
     }
     int am=-1,tries=0;
     if(edits.size()>=2){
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
     int first=0,second=0;
     for(int q:edits)first+=trace[q]>0;
     for(int q:alt)second+=trace[q]>0;
     bool different=am>=0&&first!=second;
     int toss=different?int(coin()>>31):-1;
     bool useAlt=different&&((arm=='R'&&toss==1)||(arm=='L'&&second<first));
     for(int q:edits)z.flip(q);
     int orig=edits.empty()?m:z.check(rev);
     if(arm=='O'&&different){
      int o=__builtin_popcount(m&~orig),b=__builtin_popcount(m&~am);
      useAlt=b<o||(b==o&&toss==1);
     }
     if(useAlt){
      for(int q:edits)z.flip(q);
      for(int q:alt)z.flip(q);
     }
     m=useAlt?am:orig;
     cout<<"E,"<<j<<','<<orig<<','<<am<<','<<tries<<','<<toss<<','<<useAlt<<','<<edits.size();
     for(int q:edits)cout<<','<<(4*q+trace[q]);
     for(int q:alt)cout<<','<<(4*q+trace[q]);
     cout<<'\n';
     for(int q:(useAlt?alt:edits))if(trace[q])trace[q]--;
    }
   }
   assert(m==z.check(rev));
  }
 }
}
