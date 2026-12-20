#include<bits/stdc++.h>
using namespace std;
using V=array<float,112*8>;
struct Edge{int j,d;};
struct Net{Edge e[128][8];int sign[128],th[128],idx[128],port[128],pat[2][2][8];
Net(int s,int sc){
 mt19937 g(77890+s),h(93200+s),gen(180000+s),dl(851000+s),u(71923+s);
 iota(idx,idx+128,0);
 int p[128];iota(p,p+128,0);
 for(int i=0;i<128;i+=16){
 shuffle(p+i,p+i+16,g);fill(th+i,th+i+8,2);fill(th+i+8,th+i+16,4);shuffle(th+i,th+i+16,h);}
 for(int i=0;i<128;i++){
 sign[p[i]]=i%16<2?-1:1;
 int a[32],n=0;for(int j=0;j<128;j++){int d=abs(i-j);if(i!=j&&min(d,128-d)<=16)a[n++]=j;}
 for(int k=0;k<8;k++){swap(a[k],a[k+gen()%(32-k)]);e[i][k]={a[k],1+int(dl()%3)};}
 }
 if(sc)shuffle(idx,idx+128,u);
 for(int i=0;i<128;i++)port[idx[i]]=i;
 for(int k=0;k<2;k++)for(int t=0;t<2;t++){
 int *a=pat[t][k];for(int i=0;i<8;i++)a[i]=i%2;
 do{shuffle(a,a+8,u);}while(t&&inner_product(a,a+8,pat[0][k],0)!=2);
 }
}};
