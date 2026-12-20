#include "head.h"
void prime(State &s,const Net&n,int h,int gap,bool learn){
 for(int i=0;i<4+gap;i++)s.step(n,3,1,h,-1,i<4,learn);
}
struct Result{double sim,win,acc;};
Result probe(State z,const Net &n,const V&t,int rev,int h=-1,int gap=0){
 z.rest(64);if(h>=0)prime(z,n,h,gap,false);V x={};int good=0;
 for(int b=0;b<2;b++){
 State y=z;for(int l=0;l<10;l++){
 y.step(n,3,0,b,-1,l<6,false,-2);
 if(l<2)continue;
 auto a=y.x[(y.t-1)%4];for(int i=16;i<128;i++)x[(l-2)*112+i-16]+=(1-2*b)*a[i];
 for(int j=0;j<8;j++)good+=a[2*j+1]==(n.pat[0][1][j]^rev^b);
 }}
 double c=(1-2*rev)*cosi(x,t);return {c,c>0?1.:c==0?.5:0,good/128.};
}
void cut(State&z,const Net&n,int mode,int seed){
 mt19937 g(seed);
 for(int i=1;i<16;i+=2){int cnt=0,a[8];iota(a,a+8,0);
 for(int k=0;k<8;k++)if(n.e[i][k].j<16&&!(n.e[i][k].j%2)){cnt++;if(mode==1)z.s[i][k]=0;}
 shuffle(a,a+8,g);if(mode==2)for(int j=0;j<cnt;j++)z.s[i][a[j]]=0;
 }}
