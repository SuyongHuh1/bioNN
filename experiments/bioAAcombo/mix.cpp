#include<bits/stdc++.h>
using namespace std;
int y[65536],unst[65536],piv[65536][16];
int main(){
 ofstream f("mix.csv");f<<"table,rep,mode,step,all,correct,changes\n";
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
 for(int t:tasks)for(int r=0;r<32;r++)for(int m=0;m<3;m++){
 mt19937 g(23000000+t*32+r);mt19937 gen(7111+t*32+r);int s=g()%65536,ed=0;
 for(int k=1;k<=4096;k++){
 int row=g()%16,j=g()%16;
 int err=(y[s]^t)|unst[s];
 int b=gen()%15;b+=b>=j;
 bool pair=m==2||(m==1&&(gen()&1));
 if(err>>row&1){ed+=1+pair;s^=1<<j;if(pair)s^=1<<b;}
 if(k==128||k==512||k==4096){
 int bad=__builtin_popcount((y[s]^t)|unst[s]);
 f<<t<<','<<r<<','<<m<<','<<k<<','<<!bad<<','<<16-bad<<','<<ed<<'\n';}
 }
 }
}
