#include<bits/stdc++.h>
using namespace std;
int y[65536],unst[65536],piv[65536][16];
int main(){
 ofstream f("replay.csv");f<<"table,rep,mode,batch,all,correct,changes\n";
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

 for(int t:tasks)for(int r=0;r<32;r++)for(int batch:{1,2,4,8,16})for(int m=0;m<3;m++){
 mt19937 g(23000000+t*32+r);int s=g()%65536,ed=0;
 int perm[16];iota(perm,perm+16,0);
 for(int k=0;k<2048/batch;k++){
 int mask=0;
 for(int i=0;i<batch;i++){swap(perm[i],perm[i+g()%(16-i)]);mask|=1<<perm[i];}
 int j=g()%16,v=s^(1<<j);
 int old=((y[s]^t)|unst[s])&mask,b=((y[v]^t)|unst[v])&mask;
 if(!old)continue;
 bool ok=m==0?!(b&~old):m==1?__builtin_popcount(b)<__builtin_popcount(old):__builtin_popcount(b)<=__builtin_popcount(old);
 if(ok){s=v;ed++;}
 }
 int bad=__builtin_popcount((y[s]^t)|unst[s]);
 f<<t<<','<<r<<','<<m<<','<<batch<<','<<!bad<<','<<16-bad<<','<<ed<<'\n';
 }}
