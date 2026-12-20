#define main main_simulation
#include "experiment.cpp"
#undef main
namespace prev{
#include "previous.h"
}
int main(){
 int count=0;
 for(int seed=17000;seed<17008;seed++){
 Net n(seed,128,16);prev::Net old(seed,0);
 for(int i=0;i<128;i++){
 assert(n.th[i]==old.th[i]&&n.sign[i]==old.sign[i]);
 for(int k=0;k<8;k++)assert(n.e[i][k].j==old.e[i][k].j&&n.e[i][k].d==old.e[i][k].d);}
 for(int dep:{1,2,4}){
 if(n.pick(seed,dep)<8)continue;
 iota(old.idx,old.idx+128,0);
 for(int i=0;i<8;i++){int j=n.idx[i];swap(old.idx[2*i+1],*find(old.idx,old.idx+128,j));}
 for(int i=0;i<128;i++)old.port[old.idx[i]]=i;
 for(int m:{0,3})for(int task:{0,1})for(int rev:{0,1}){
 S z;prev::S v;int ord[16][4];mt19937 gen(seed+4182);
 for(auto& row:ord){iota(row,row+4,0);shuffle(row,row+4,gen);for(int a:row)prev::train(v,old,m,0,rev,task,0,a);}
 if(m==0)train<0>(z,n,ord,task,rev);else train<3>(z,n,ord,task,rev);
 assert(!memcmp(z.s,v.s,sizeof v.s));ostringstream out;out<<setprecision(12);test(out,z,n,task,rev);
 istringstream in(out.str());string t;for(int i=0;i<8;i++)getline(in,t,',');
 assert(stod(t)==prev::test(v,old,m,0,rev,task,0,64).early);count++;
 }}}cout<<count<<" trained states and scores matched\n";}
