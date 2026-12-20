#include "base.h"
using A=array<int,4>;
int parity(int a){return (a/2)^(a%2);}
void train(State &z,const Net &n,int gap,int a,int rev){
 prime(z,n,a/2,gap,true);
 for(int l=0;l<12;l++)z.step(n,3,0,a%2,parity(a)^rev,l<6,true);
}
A check(State z,const Net&n,int gap,int rev){
 z.rest(64);A r={};
 for(int a=0;a<4;a++){
 State u=z;prime(u,n,a/2,gap,false);
 for(int l=0;l<10;l++){
 u.step(n,3,0,a%2,-1,l<6,false,-2);
 if(l>=2)for(int j=0;j<8;j++)r[a]+=u.x[(u.t-1)%4][2*j+1]==(n.pat[0][1][j]^rev^parity(a));
 }}return r;
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("seq"+to_string(id)+".csv");
 f<<"seed,gap,rev,step,a,v0,v1,v2,v3,c0,c1,c2,c3,win\n";
 for(int start:{12000,13000})for(int seed=start+id;seed<start+512;seed+=8){
 Net n(seed,0);State blank;V t=response(blank,n,0,0,true);
 mt19937 g(seed+4182);int order[16][4];
 for(auto &a:order){iota(a,a+4,0);shuffle(a,a+4,g);}
 for(int gap:{0,8})for(int rev:{0,1}){
 State z,c;
 for(int k=-1;k<64;k++){
 int a=k<0?-1:order[k/4][k%4];
 if(k>=0){if(k%4==0)c=z;train(z,n,gap,a,rev);train(c,n,gap,a,rev^(k%4==0));}
 auto v=check(z,n,gap,rev),w=check(c,n,gap,rev);
 f<<seed<<','<<gap<<','<<rev<<','<<k<<','<<a;
 for(auto x:v)f<<','<<x;for(auto x:w)f<<','<<x;
 double win=0;
 if(k==63)for(int h:{0,1}){
 auto p=probe(z,n,t,rev^h,h,gap);assert(p.acc==(v[2*h]+v[2*h+1])/128.);win+=p.win/2;}
 f<<','<<win<<'\n';
 }
 }}}
