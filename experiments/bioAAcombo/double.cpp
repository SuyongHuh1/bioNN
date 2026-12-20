#include<bits/stdc++.h>
using namespace std;
int y[65536],unst[65536],piv[65536][16];
int main(){
 ofstream f("double.csv");f<<"table,solutions,veto,strict,level\n";
 set<int>tasks;
 for(int s=0;s<65536;s++){
 int a[5]={},b[5]={};
 for(int k=1;k<=14;k++){
 int p=k<=4?0xaaaa:k<=8?0xf0f0:0,q=k<=4?0xcccc:k<=8?0xff00:0;
 for(int i=0;i<4;i++){
 int x[4]={p,q,a[i?i-1:4],a[i]};
 for(int j=0;j<4;j++)if(s>>(4*i+j)&1)x[j]^=65535;
 auto cell=[&](){return (x[0]&x[1])|(x[2]&x[3])|((x[0]|x[1])&(x[2]|x[3]));};
 b[i]=cell();
 for(int j=0;j<4;j++){x[j]^=65535;piv[s][4*i+j]|=cell()^b[i];x[j]^=65535;}
 }
 copy_n(b,4,a);if(k==9)y[s]=a[3];if(k>9)unst[s]|=y[s]^a[3];}
 if(!unst[s]){
 bool all=true;for(int j=0;j<4;j++){bool ok=false;for(int i=0;i<16;i++)ok|=((y[s]>>i)^(y[s]>>(i^(1<<j))))&1;all&=ok;}
 if(all)tasks.insert(y[s]);}
 }
 assert(tasks.size()==245);

 for(int t:tasks){
 static int bad[65536],dist[65536],q[65536],cost[65536];
 int n=0;for(int i=0;i<65536;i++){
 bad[i]=(y[i]^t)|unst[i];cost[i]=__builtin_popcount(bad[i]);
 if(!bad[i])q[n++]=i;}
 f<<t<<','<<n;
 for(int m=0;m<3;m++){
 int head=0,tail=n;
 fill_n(dist,65536,0);for(int i=0;i<n;i++)dist[q[i]]=1;
 while(head<tail){
 int b=q[head++];
 for(int j=0;j<16;j++)for(int k=-1;k<j;k++){
 int a=b^(1<<j)^(k<0?0:1<<k);if(dist[a])continue;
 bool ok=m==0?!(bad[b]&~bad[a]):m==1?cost[a]>cost[b]:cost[b]<=cost[a]+m-2;
 if(ok){dist[a]=1;q[tail++]=a;}
 }}
 f<<','<<tail;}
 f<<'\n';
 }}
