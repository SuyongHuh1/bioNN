#include "learner.h"
int main(int argc,char**argv){
 int id=atoi(argv[1]),start=argc>2?19000:19200;
 ofstream f(string(argc>2?"ref":"main")+to_string(id)+".csv");f<<setprecision(12)<<"seed,type,home,end,rev,mode,lambda,init,final,errors,edits,zero,multi,changed,noise,blank,mass,eff,depthSum\n";
 double rates[]={.0625,.0625,0.25,0.015625,0.0625};
 for(int seed=start+id;seed<start+(argc>2?8:128);seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);if(!ports(n,seed,4)){cerr<<"skip "<<seed<<" "<<type<<endl;continue;}setup(n);
 Sim base(n);
 for(int home:{1}){
 if(start==18800&&!home)continue;
 if(home)base.tune(n,seed);
 for(int end:{22})for(int rev:{0,1})for(method=0;method<(argc>2?2:8);method++){
 if(start==18800&&(end!=22||method<2))continue;
 if(start==18700&&method>1)continue;
 for(int j=0;j<(start==18800?7:1);j++){
 rate=start==18800?ldexp(1.,2*j-8):0.0625;
 if(argc>2&&method==1)method=5; Learner z(n,base,end,method<5?D:F,seed);mt19937 ord(seed+2222);
 int init=z.check(rev),errors=0;
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o)if(z.run(a)!=(rev^(a/2)^(a%2))){errors++;z.change(b*4);}}
 int final=z.check(rev),count=0,noise=0;
 for(int q:valid)count+=z.weight(q)!=base.w[q/8][q%8];
 if(start!=18800)for(int a=0;a<4;a++)for(int k=0;k<8;k++)if(n.pat[0][0][k]^(a%2)){
 n.pat[0][0][k]^=1;noise+=z.run(a)==(rev^(a/2)^(a%2));n.pat[0][0][k]^=1;}
 f<<seed<<','<<type<<','<<home<<','<<end<<','<<rev<<','<<method<<','<<rate<<','<<init<<','<<final<<','<<errors<<','<<z.proposals<<','<<z.zero<<','<<z.multi<<','<<count<<','<<noise<<','<<z.blank<<','<<z.mass<<','<<z.eff<<','<<z.depthSum<<'\n';
 }}}}}
