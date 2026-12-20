#include<bits/stdc++.h>
using namespace std;
using U=uint16_t;
using S=__uint128_t;
struct Result{U value,unst;};
inline U cell(U a,U b,U c,U d){return (a&b)|(c&d)|((a|b)&(c|d));}
int dim;
inline int bad(Result r,int t){return (r.value^t)|r.unst;}
inline bool depends(int f){
 for(int j=0;j<4;j++){bool d=false;for(int i=0;i<16;i++)d|=((f>>i)^(f>>(i^(1<<j))))&1;if(!d)return false;}return true;}
struct Trace{U v[43][32];};
inline Result simulate(S s,Trace* tr=nullptr){
 U x[33]={},z=0,d=0;U pol[32][4];
 for(int i=0;i<dim;i++)for(int j=0;j<4;j++)pol[i][j]=-int((s>>(4*i+j))&1);
 for(int k=1;k<=dim+10;k++){
 U p=k<=4?0xaaaa:k<=8?0xf0f0:0,q=k<=4?0xcccc:k<=8?0xff00:0;
 for(int i=dim-1;i>=0;i--)x[i]=cell(p^pol[i][0],q^pol[i][1],(i?x[i-1]:0)^pol[i][2],x[i]^pol[i][3]);
 if(tr)copy_n(x,dim,tr->v[k]);
 if(k==dim+5)z=x[dim-1];if(k>dim+5)d|=z^x[dim-1];
 }
 return {z,d};}
inline S toggle(S s,int j){return s^(S(1)<<j);}
