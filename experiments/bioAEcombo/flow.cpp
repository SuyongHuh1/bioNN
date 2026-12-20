#include "cell.h"
int main(int argc,char**argv){
 int shard=atoi(argv[1]);ofstream f("flow"+to_string(shard)+".csv");f<<"W,r,mode,layer,codes,bits,active,constant\n";
 for(int W:{4,8,16,32})for(int r=shard;r<1024;r+=8)for(int mode=0;mode<6;mode++){
 mt19937 g(50000+r+W*10000),h(5000000+r+W*10000);array<U,32>x={0xaaaa,0xcccc,0xf0f0,0xff00},y{};
 for(int l=1;l<=32;l++){
 int n=l==1?4:W;int common[32];iota(common,common+n,0);shuffle(common,common+n,h);
 double rate=0;int con=0;
 for(int i=0;i<W;i++){
 int idx[32];iota(idx,idx+n,0);U a[4];int v=g();
 for(int j=0;j<4;j++){
 int k=j+g()%(n-j);swap(idx[j],idx[k]);int src=mode==1?common[j]:idx[j];
 int sign=mode==4?src%2:((v>>j)&1);a[j]=x[src]^-sign;
 }
 U t2=cell(a[0],a[1],a[2],a[3]),t3=~cell(~a[0],~a[1],~a[2],~a[3]);
 y[i]=mode==3?cell(a[0],a[1],a[2],0):((mode==2&&i%2)||(mode==5&&__builtin_popcount(t2)+__builtin_popcount(t3)>16)?t3:t2);
 rate+=__builtin_popcount(y[i])/16.;con+=y[i]==0||y[i]==65535;
 }
 x=y;
 if((l&(l-1))==0){
 unsigned row[16]={};for(int i=0;i<W;i++)for(int j=0;j<16;j++)row[j]|=unsigned((x[i]>>j)&1)<<i;
 sort(row,row+16);int cnt=0;double entropy=0;
 for(int i=0;i<16;){int j=i+1;while(j<16&&row[j]==row[i])j++;double p=(j-i)/16.;entropy-=p*log2(p);cnt++;i=j;}
 f<<W<<','<<r<<','<<mode<<','<<l<<','<<cnt<<','<<entropy<<','<<rate/W<<','<<1.*con/W<<'\n';
 }
 }
 }
}
