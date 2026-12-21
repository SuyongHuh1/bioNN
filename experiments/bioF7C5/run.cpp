#include "../bioE0/learner.h"
int main(int argc,char**argv){
 assert(argc==3);method=0;rate=.0625;
 for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++)for(int type:{0,5}){
  Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
  Sim base(n);base.tune(n,seed);
  for(int rev:{0,1}){
   int id=16*seed+type*2+rev;
   vector<int> history[256];
   const string arms="NXABCDEFRH";
   int hit[]={0,100,50,75,75,75,75,75};
   int fp[]={0,0,0,0,10,25,50,75};
   for(char arm:arms){
    int a=arms.find(arm);
    bool control=arm=='R'||arm=='H';
    mt19937 ord(seed+2222),noise(15000000+id),perm((arm=='R'?18000000:21000000)+id);
    vector<int> ref=history[arm=='R'?'X':'C'];
    if(control)shuffle(ref.begin(),ref.end(),perm);
    int den=ref.size(),num=accumulate(ref.begin(),ref.end(),0);
    Learner z(n,base,22,F,seed);
    int m=z.check(rev);
    cout<<"S,"<<seed<<','<<type<<','<<rev<<','<<arm<<','<<m<<'\n';
    for(int epoch=0;epoch<32;epoch++){
     int o[]={0,1,2,3};shuffle(o,o+4,ord);
     for(int j:o){
      unsigned u=noise();
      bool good=z.run(j)==(rev^(j/2)^(j%2));assert(good==bool(m&(1<<j)));
      if(good){cout<<"C,"<<j<<'\n';continue;}
      z.change(-1);
      vector<int> edits;
      for(int q:valid)if(z.probe[q]>0&&z.g()<-expm1(-rate*z.probe[q])*4294967296.)edits.push_back(q);
      if(edits.empty()){cout<<"Z,"<<j<<'\n';continue;}
      for(int q:edits)z.flip(q);
      int p=z.check(rev),k=history[int(arm)].size();
      int draw=-1;
      bool veto;
      if(control){
       if(k<den)veto=ref[k];
       else{draw=perm()>>1;veto=double(draw)*den < num*2147483648.;}
      }else{
       draw=u>>1;
       veto=double(draw)*100 < ((m&~p)?hit[a]:fp[a])*2147483648.;
      }
      history[int(arm)].push_back(veto);
      if(veto){for(int q:edits)z.flip(q);}else m=p;
      cout<<"E,"<<j<<','<<p<<','<<veto<<','<<draw;
      for(int q:edits)cout<<','<<q;
      cout<<'\n';
     }
    }
    assert(m==z.check(rev));
   }
  }
 }
}
