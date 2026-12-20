#include<bits/stdc++.h>
using namespace std;
using B=bitset<256>;using Row=array<B,12>;using S=array<unsigned char,240>;
struct Net{
 int d; int src[240][8];int inv[240];Row base{};S init{};
 Net(int D,mt19937&g):d(D){
 for(int j=0;j<8;j++)for(int i=0;i<256;i++)base[j][i]=(i>>j)&1;
 for(int i=0;i<12*d;i++){
 vector<int>a(i<12?8:12);iota(a.begin(),a.end(),0);shuffle(a.begin(),a.end(),g);
 copy_n(a.begin(),8,src[i]);inv[i]=g()%256;
 do init[i]=g()%256;while(__builtin_popcount(init[i])!=4);
 }}
 B cell(int i,const Row&x,int enabled){
 B once,twice;
 while(enabled){int j=__builtin_ctz(enabled);enabled&=enabled-1;
 B w=x[src[i][j]];if(inv[i]>>j&1)w.flip();twice|=once&w;once|=w;}
 return twice;
 }
 Row run(const S&s,vector<Row>&history){
 history[0]=base;for(int l=0;l<d;l++)for(int j=0;j<12;j++)history[l+1][j]=cell(12*l+j,history[l],s[12*l+j]);
 return history[d];}
 Row test(const S&s,const vector<Row>&hist,int a,int b){
 if(a>b)swap(a,b);int layer=a/12;
 Row x=hist[layer+1];x[a%12]=cell(a,hist[layer],s[a]);
 if(b/12==layer)x[b%12]=cell(b,hist[layer],s[b]);
 for(int l=layer+1;l<d;l++){
 Row y;for(int j=0;j<12;j++)y[j]=cell(l*12+j,x,s[l*12+j]);x=y;}
 return x;}
};
B err(const Row&x,const Row&y){B b;for(int j=0;j<4;j++)b|=x[j]^y[j];return b;}
void toggle(S&s,int a){s[a/8]^=1<<(a%8);}
