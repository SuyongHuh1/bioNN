#include "../bioE3/learner.h"
int main(){
 int hits=0;
 for(int seed=22000;seed<=22031;seed++)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 for(int rev:{0,1}){
 string id="confirm/"+to_string(seed)+"_"+to_string(type)+"_"+to_string(rev);
 cout<<seed<<","<<type<<","<<rev;
 for(string ext:{"A","L0","L1","D"}){
 Learner z(n,base,22,F,seed);
 ifstream f(id+"."+ext);assert(f);int q,last=-1;
 while(f>>q){assert(q>last&&q<M&&okcell[q/8]);z.flip(q);last=q;}
 int a=z.check(rev);swapB();int b=z.check(seed%2);swapB();
 cout<<","<<a<<","<<b;if(ext=="D"&&a==15&&b==15)hits++;
 }cout<<endl;
 }}
 assert(hits==65);
}
