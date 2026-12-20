#include "base.h"
int main(){
 long count=0;
 for(int seed=13000;seed<13032;seed++)for(int d:{0,1,2,4,8,16})for(int gap:{0,8})for(int h:{0,1})for(int b:{0,1})for(int rev:{0,1}){
 Net n(seed,0);State s;prime(s,n,h,gap,true);int y=b^h^rev;
 for(int t=0;t<28;t++){
 bool c=t<6,r=t>=d&&t<d+6;
 State free=s;free.step(n,3,0,b,y,false,true);
 s.step(n,3,0,b,r?y:-1,c||r,true,-2,!c&&r);
 for(int i=0;i<128;i++){
 int a=free.x[(free.t-1)%4][i];
 if(i<16){if(i%2&&r)a=n.pat[0][1][i/2]^y;if(i%2==0&&c)a=n.pat[0][0][i/2]^b;}
 assert(s.x[(s.t-1)%4][i]==a);count++;
 }
 }}
 cout<<count<<" state checks passed\n";}
