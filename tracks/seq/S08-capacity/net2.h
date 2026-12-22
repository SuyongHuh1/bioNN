#include<bits/stdc++.h>
using namespace std;
struct E{int j,d;};
struct Net{
 int n,r,sign[4096],th[4096],in[4096],out[4096],idx[8],pat[2][2][8],dist[4096];
 E e[4096][8];
 Net(int s,int N,int R):n(N),r(R){
 mt19937 g(77890+s),h(93200+s),gen(180000+s),dl(851000+s),u(71923+s);
 int p[4096];iota(p,p+n,0);
 for(int i=0;i<n;i+=16){
 shuffle(p+i,p+i+16,g);fill(th+i,th+i+8,2);fill(th+i+8,th+i+16,4);shuffle(th+i,th+i+16,h);}
 for(int i=0;i<n;i++){
 sign[p[i]]=i%16<2?-1:1;in[i]=(i<16*MUL&&!(i%2))?(i/2)%8:-1;dist[i]=in[i]>=0?0:999;
 int a[1024],c=0;for(int j=0;j<n;j++)if(i!=j&&min(abs(i-j),n-abs(i-j))<=r)a[c++]=j;
 for(int k=0;k<8;k++){swap(a[k],a[k+gen()%(c-k)]);e[i][k]={a[k],1+int(dl()%3)};}
 }
 for(int k=0;k<2;k++)for(int t=0;t<2;t++){
 int *a=pat[t][k];for(int i=0;i<8;i++)a[i]=i%2;
 do{shuffle(a,a+8,u);}while(t&&inner_product(a,a+8,pat[0][k],0)!=2);
 }
 bool change=true;while(change){change=false;for(int i=0;i<n;i++)for(auto a:e[i])if(dist[i]>1+dist[a.j]){dist[i]=1+dist[a.j];change=true;}}
 }
 int pick(int s,int depth){
 vector<int> v;fill(out,out+n,-1);
 for(int i=0;i<n;i++)if(dist[i]==depth)v.push_back(i);
 mt19937 gen(900000+s+depth*20000);shuffle(v.begin(),v.end(),gen);
 if(v.size()>=8)for(int j=0;j<8;j++){idx[j]=v[j];out[idx[j]]=j;assert(in[idx[j]]<0);}
 return v.size();}
};
