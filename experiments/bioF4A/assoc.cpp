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
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream c("context"+to_string(id)+".csv"),r("reuse"+to_string(id)+".csv");
 c<<"seed,gap,mode,rev,h,sim,win,acc\n";r<<"seed,mode,cut,rev,cue,sim,win,acc\n";
 for(int seed=12000+id;seed<12512;seed+=8){
 Net n(seed,0);State blank;V t=response(blank,n,0,0,true);
 mt19937 g(seed+4182);int order[16][4];
 for(auto &a:order){iota(a,a+4,0);shuffle(a,a+4,g);}
 for(int rev=0;rev<2;rev++){
 for(int gap:{0,8})for(int mode:{0,1,2,3}){
 State z;
 if(mode)for(int j=0;j<16;j++)for(int a:order[j]){
 int h=a/2,b=a%2;
 prime(z,n,mode==1?0:mode==2?h^(j%2):h,gap,true);
 for(int l=0;l<12;l++)z.step(n,3,0,b,b^h^rev,l<6,true);
 }
 for(int h:{0,1}){
 auto v=probe(z,n,t,rev^h,h,gap);
 c<<seed<<','<<gap<<','<<mode<<','<<rev<<','<<h<<','<<v.sim<<','<<v.win<<','<<v.acc<<'\n';}
 }
 Net cues[6]={n,n,n,n,n,n};int a[2],b[2],i=0,j=0;
 for(int k=0;k<8;k++){
 int v=n.pat[0][0][k],w=n.pat[1][0][k];cues[1].pat[0][0][k]=w;
 if(v&&!w)a[i++]=k;if(!v&&w)b[j++]=k;}
 assert(i==2&&j==2);
 for(int k=2;k<6;k++){cues[k].pat[0][0][a[(k-2)/2]]=0;cues[k].pat[0][0][b[k%2]]=1;}
 for(int mode=0;mode<4;mode++){
 State z;
 for(int k=0;k<16;k++)for(int m:order[k]){
 int h=m/2,v=m%2;auto &net=cues[mode<2?mode:h];
 for(int l=0;l<12;l++)z.step(net,3,0,v,v^rev^(mode==3?k%2:0),l<6,true);
 }
 for(int d=0;d<=(mode==2?2:0);d++){
 State u=z;cut(u,n,d,seed);
 for(int k=0;k<6;k++){
 auto v=probe(u,cues[k],t,rev);
 r<<seed<<','<<mode<<','<<d<<','<<rev<<','<<k<<','<<v.sim<<','<<v.win<<','<<v.acc<<'\n';}
 }
 }
 }
 }
}
