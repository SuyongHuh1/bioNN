#include "aux.h"
void train(Learner& z,int label,int seed){
 z.g.seed(seed+6666);mt19937 ord(seed+2222);
 z.proposals=z.errors=0;fill(z.touched,z.touched+M,0);
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o){bool correct=z.run(a)==(label^(a/2)^(a%2));z.change(-1);z.propose(correct,method);}}
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);method=0;rate=.0625;
 ofstream f("aux"+to_string(id)+".csv");
 f<<"seed,type,rev,reader,mode,A0,A1,A2,AB0,AB1,AB2,B0,B1,B2,edA,edB,overlap,split,ties\n";
 for(int seed=21000+id;seed<21064;seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 Learner ini(n,base,22,F,seed),b=ini;
 int overlap=0,split=0,ties=0;auto read5=[&](Learner& z,int label){
 array<int,5> m={};
 for(int r=0;r<4;r++){z.run(r);int v=z.views>>2&7;overlap+=v!=0&&v!=7;split+=z.split;ties+=z.ties;for(int j=0;j<3;j++)m[j]|=(((z.views>>(j==2?5:j))&1)==(label^(r/2)^(r%2)))<<r;}
 return m;};
 for(int rev:{0,1})for(int reader:{0,2,3}){
 method=0; Learner a=ini;a.readMode=reader;train(a,rev,seed);auto A=read5(a,rev);
 for(method=0;method<2;method++){
 overlap=split=ties=0;if(!reader&&method)continue;Learner z=a;fill(z.used,z.used+M,0);z.diffuse=z.observed=0;
 swapB();train(z,seed%2,seed+100000);auto B=read5(z,seed%2);swapB();auto AB=read5(z,rev);
 f<<seed<<','<<type<<','<<rev<<','<<reader<<','<<method;
 for(auto m:{A,AB,B})for(int j=0;j<3;j++)f<<','<<m[j];
 f<<','<<a.proposals<<','<<z.proposals<<','<<overlap<<','<<split<<','<<ties<<'\n';
 }
 }}}
