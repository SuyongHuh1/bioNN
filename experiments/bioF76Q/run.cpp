#include "../bioE0/learner.h"
int train(Learner& z,int label,int seed){
 z.g.seed(seed+6666);mt19937 ord(seed+2222);
 z.proposals=z.errors=0;fill(z.touched,z.touched+M,0);
 int missed=0;
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o)if(z.run(a)!=(label^(a/2)^(a%2))){missed|=1<<a;z.change(0);}}
 return missed;
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);method=0;rate=.0625;
 assert(argc==3);
 int end=atoi(argv[2]);
 for(int seed=id;seed<end;seed++)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 Learner ini(n,base,22,F,seed),b=ini;
 swapB();train(b,seed%2,seed+100000);int bc=b.check(seed%2);swapB();
 auto checkB=[&](Learner& z){swapB();int m=z.check(seed%2);swapB();return m;};
 Learner hist[2]={ini,ini};
 int post[2],missed[2],ae[2],an[2],after[2],bm[2];
 for(int v=0;v<2;v++){
  auto& z=hist[v];
  missed[v]=train(z,v,seed);post[v]=z.check(v);ae[v]=z.errors;an[v]=z.proposals;
  swapB();train(z,seed%2,seed+100000);bm[v]=z.check(seed%2);swapB();after[v]=z.check(v);
 }
 for(int rev:{0,1}){
  int initial=ini.check(rev),f=b.check(rev),other=1-rev;
  int cues=15&~(initial|after[rev]|f);
  cout<<"S,"<<seed<<','<<type<<','<<rev<<','<<initial<<','<<post[rev]<<','<<post[other]<<','<<missed[rev]<<','<<missed[other]<<','<<cues<<'\n';
  for(int arm=0;arm<3;arm++){
   int v=rev^(arm==1);
   Learner& source=arm==2?b:hist[v];
   int m=source.check(rev),mb=checkB(source);
   assert(m==(arm==2?f:(after[v]^(arm==1?15:0)))&&mb==(arm==2?bc:bm[v]));
   cout<<"Z,"<<arm<<','<<m<<','<<mb<<','<<(arm==2?0:ae[v])<<','<<(arm==2?0:an[v])<<','<<source.errors<<','<<source.proposals;
   for(int j=0;j<4;j++){
    source.run(j);int score=0;
    for(int t=17;t<25;t++)for(int k=0;k<8;k++)score+=(2*source.s.x[t][n.idx[k]]-1)*(1-2*n.pat[0][1][k]);
    cout<<','<<score;
   }
   cout<<'\n';
   for(int i=0;i<4;i++)if(cues>>i&1)for(int r=0;r<4;r++){
   Learner z=source;z.g.seed(10000000+seed*16+i*4+r);z.proposals=0;
   int target=rev^(i/2)^(i%2),steps=0;
   while(steps<16&&z.run(i)!=target){z.change(0);steps++;}
   int final=z.check(rev);if(!(final>>i&1))steps=17;
   cout<<"T,"<<arm<<','<<i<<','<<r<<','<<steps<<','<<z.proposals<<','<<final<<','<<checkB(z)<<'\n';
  }
 }
 }}}
