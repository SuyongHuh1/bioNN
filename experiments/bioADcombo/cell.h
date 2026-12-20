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
