#include "../bioE3/learner.h"
int main(){
ifstream cases("cases.csv");string line;
while(getline(cases,line)){
replace(line.begin(),line.end(),',',' ');istringstream c(line);int seed,type,rev;c>>seed>>type>>rev;
string id=to_string(seed)+"_"+to_string(type)+"_"+to_string(rev);
Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);Sim base(n);base.tune(n,seed);
int alt[2][8];mt19937 gen(seed+578654);
for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
Learner z(n,base,22,F,seed);ifstream f("../bioF60/confirm/"+id+".A");assert(f);int q;while(f>>q)z.flip(q);
auto run=[&](){int a=z.check(rev);swapB();int b=z.check(seed%2);swapB();return a+16*b;};
if(seed==22002){
 for(int mask=0;mask<4;mask++){
 for(int i=0;i<2;i++)if(mask>>i&1)z.flip(29+i);
 int m=run();cout<<"pair "<<mask<<" "<<z.weight(29)<<" "<<z.weight(30)<<" "<<m%16<<" "<<m/16<<endl;
 for(int i=0;i<2;i++)if(mask>>i&1)z.flip(29+i);}}
 ifstream path("trim/"+id+".txt");char k;int len,count,num,m;if(!(path>>k>>len>>count>>num>>m))continue;
 assert(m==run());cout<<id<<" "<<num<<" "<<__builtin_popcount(m/16);
 for(int j=0;j<num;j++){assert(path>>q>>m);assert(okcell[q/8]);z.flip(q);assert(run()==m&&m%16==15);cout<<" "<<__builtin_popcount(m/16);}assert(m==255);cout<<endl;
}}
