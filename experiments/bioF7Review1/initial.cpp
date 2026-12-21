#include "learner.h"
void region(Net& n,int L){
 valid.clear();
 for(int i=0;i<N;i++){
 int d=distOut[i];
 okcell[i]=n.in[i]<0&&d<999&&(L==0?d>=3:L==1?d==1||d==2:L==2?d>=1:true);
 if(okcell[i])for(int k=0;k<8;k++)valid.push_back(8*i+k);
 }}
int main(int argc,char**argv){
 cout<<setprecision(15);

 for(int seed=58000;seed<58128;seed++){method=0;rate=.0625;
 for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 Learner z(n,base,22,F,seed);
 for(int rev:{0,1})cout<<seed<<','<<type<<','<<rev<<','<<z.check(rev)<<'\n';
 }}}
