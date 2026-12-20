#include "learner.h"
int main(int argc,char**argv){
 int id=atoi(argv[1]);bool dev=argc==2;
 ofstream f((dev?"dev":"main")+to_string(id)+".csv");
 f<<"seed,type,rev,mode,factor,initial,A,B0,afterA,afterB,errors,edits,zero,multi,errB,editB,zeroB\n";
 double factors[]={1,1.5,2,3,4,6,8,12,16,1,1,1};
 if(!dev){ifstream r("rates.txt");for(int i=4;i<7;i++)r>>factors[i];}
 int start=dev?19560:19600;
 for(int seed=start+id;seed<start+(dev?16:128);seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){
 auto a=n.pat[t][0];copy(a,a+8,alt[t]);
 do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 for(int rev:{0,1})for(int m=0;m<(dev?12:7);m++){
 method=dev?(m>=9?m-8:0):m;
 double factor=(!dev&&m<4)?1:factors[m];rate=factor/16;
 Learner z(n,base,22,F,seed);z.prepare(seed);mt19937 ord(seed+2222);
 int step=0;
 auto train=[&](int label){
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o){step++;if(z.run(a)!=(label^(a/2)^(a%2)))z.change(step);}}};
 int init=z.check(rev);train(rev);
 int A=z.check(rev),ed=z.proposals,zero=z.zero,mu=z.multi;
 int err=z.errors;
 int B0=-1,A1=-1,B1=-1;
 if(!dev){swapB();int label=rev^(seed%2);B0=z.check(label);train(label);B1=z.check(label);swapB();A1=z.check(rev);}
 f<<seed<<','<<type<<','<<rev<<','<<m<<','<<factor<<','<<init<<','<<A<<','<<B0<<','<<A1<<','<<B1<<','<<err<<','<<ed<<','<<zero<<','<<mu<<','<<z.errors-err<<','<<z.proposals-ed<<','<<z.zero-zero<<'\n';
 }}}
