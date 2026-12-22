#define MUL (N_/512)
#include "net2.h"
const int N=N_,T=28;
void wire(Net&n,int seed,int type){
 mt19937 g(1500000+seed);if(!type)return;
 for(int i=0;i<N;i++)for(int k=0;k<8;k++){
 int j;bool ok;
 do{
 auto local=[&](int r){return (int(g()%(2*r+1))-r+i+N)%N;};
 if(type==1)j=g()%N;
 else if(type==2)j=k==7?local(32):i/32*32+g()%32;
 else if((type==4||type==5)&&k==7){do{j=g()%N;}while(min(abs(i-j),N-abs(i-j))<=16);}
 else if(type==4)j=local(16);
 else j=(N+(i/16-(k>=4))*16+int(g()%32))%N;
 ok=j!=i;for(int l=0;l<k;l++)if(n.e[i][l].j==j)ok=false;
 }while(!ok);n.e[i][k].j=j;}
 for(int i=0;i<N;i++)n.dist[i]=n.in[i]<0?999:0;
 bool change=true;while(change){change=false;for(int i=0;i<N;i++)for(auto a:n.e[i])if(n.dist[i]>1+n.dist[a.j]){n.dist[i]=1+n.dist[a.j];change=true;}}
}
bool ports(Net&n,int seed,int d){
 if(d)return n.pick(seed,d)>=8;
 fill(n.out,n.out+N,-1);for(int j=0;j<8;j++)n.out[n.idx[j]=65+2*j]=j;return true;}
struct Sim{
 int x[T+3][N]={},v[T+3][N],w[N][8];float th[N];
 Sim(Net&n){for(int i=0;i<N;i++){th[i]=n.th[i]-.5;for(int k=0;k<8;k++)w[i][k]=n.sign[n.e[i][k].j];}}
 const int (*templ)[N]=nullptr; int limit=0;int rankN[N]={},perm[N];
 int run(const Net&n,int a,int end=T){
 int score=0;
 for(int t=0;t<end;t++){
 for(int i=0;i<N;i++){
 int y=0;for(int k=0;k<8;k++){auto e=n.e[i][k];y+=w[i][k]*x[t+3-e.d][e.j];}
 v[t+3][i]=y;
 x[t+3][i]=n.in[i]>=0&&t<10?(n.pat[t<4][0][n.in[i]]^(t<4?a/2:a%2)):n.out[i]>=0&&t<4?0:y>=th[i];
 }
 if(templ&&t>=10&&t<14)for(int i=0;i<N;i++)if(rankN[i]<limit)x[t+3][i]=templ[t+3][perm[i]];
 if(t>=6&&t<14)for(int j=0;j<8;j++)score+=(2*x[t+3][n.idx[j]]-1)*(1-2*n.pat[0][1][j]);
 }return score>0;}
 void tune(Net&n,int seed){
 mt19937 g(seed+88800);int o[]={0,1,2,3};
 for(int b=0;b<8;b++){shuffle(o,o+4,g);for(int a:o){
 run(n,a);for(int i=0;i<N;i++){
 int c=0;for(int t=4;t<T;t++)c+=x[t+3][i];
 if(n.in[i]<0)th[i]=clamp(th[i]+.5f*(c/24.f-.15f),1.f,6.f);
 }}}}
};
