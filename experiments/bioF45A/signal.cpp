#include "base.h"
// Snapshot immediately before the first target clamp. No learning, no target.
int main(){
 ofstream f("signal.csv");f<<"seed,gap,d,x_joint,xp_joint,x_cue,xp_cue\n";
 for(int seed=15000;seed<15512;seed++)for(int gap:{0,8}){
 Net n(seed,0);State z[4];double p[4][64]={};
 for(int t=-gap-4;t<=16;t++){
 double v[4]={};
 for(int j=0;j<64;j++){
 auto e=n.e[2*(j/8)+1][j%8];double contrast[4]={};
 for(int a=0;a<4;a++){
 int x=z[a].x[(z[a].t+4-e.d)%4][e.j];
 int cue=1-2*(a%2),joint=cue*(1-2*(a/2));
 contrast[0]+=joint*x;contrast[1]+=joint*x*p[a][j];
 contrast[2]+=cue*x;contrast[3]+=cue*x*p[a][j];
 p[a][j]+=.25*(x-p[a][j]);
 }
 for(int k=0;k<4;k++)v[k]+=abs(contrast[k])/256.;
 }
 if(t>=0&&(t&(t-1))==0){
 f<<seed<<','<<gap<<','<<t;for(double r:v)f<<','<<r;f<<'\n';}
 for(int a=0;a<4;a++){
 if(t<0)z[a].step(n,3,1,a/2,-1,t<-gap,false);
 else z[a].step(n,3,0,a%2,-1,t<6,false,-2);}
 }
 }}
