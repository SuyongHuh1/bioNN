#include "learner.h"
int main(int argc,char**argv){
 int id=atoi(argv[1]),start=argc>2?19200:19400;
 ofstream wt(string(argc>2?"oldtime":"time")+to_string(id)+".csv");wt<<"seed,type,rev,mode,wait,scaled\n";ofstream f(string(argc>2?"ref":"main")+to_string(id)+".csv");f<<setprecision(12)<<"seed,type,home,end,rev,mode,lambda,init,final,errors,edits,zero,multi,changed,noise,blank,mass,eff,depthSum\n";
 for(int seed=start+id;seed<start+(argc>2?8:128);seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);if(!ports(n,seed,4)){cerr<<"skip "<<seed<<" "<<type<<endl;continue;}setup(n);
 Sim base(n);
 int home=1,end=22;base.tune(n,seed);
 for(int rev:{0,1})for(method=0;method<12;method++){
 if(argc>2&&method%6!=0&&method%6!=2)continue;
 rate=.0625;
 Learner z(n,base,end,method%6==0?D:F,seed);mt19937 ord(seed+2222);
 int init=z.check(rev),errors=0;
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o)if(z.run(a)!=(rev^(a/2)^(a%2))){errors++;z.change(b*4);}}
 int final=z.check(rev),count=0,noise=0;
 for(int q:valid)count+=z.weight(q)!=base.w[q/8][q%8];
 for(int a=0;a<4;a++)for(int k=0;k<8;k++)if(n.pat[0][0][k]^(a%2)){
 n.pat[0][0][k]^=1;noise+=z.run(a)==(rev^(a/2)^(a%2));n.pat[0][0][k]^=1;}
 f<<seed<<','<<type<<','<<home<<','<<end<<','<<rev<<','<<method<<','<<rate<<','<<init<<','<<final<<','<<errors<<','<<z.proposals<<','<<z.zero<<','<<z.multi<<','<<count<<','<<noise<<','<<z.blank<<','<<z.mass<<','<<z.eff<<','<<z.depthSum<<'\n';
 for(size_t j=0;j<z.waits.size();j++)wt<<seed<<','<<type<<','<<rev<<','<<method<<','<<z.waits[j]<<','<<z.scaled[j]<<'\n';
 }}}
