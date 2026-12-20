#include<bits/stdc++.h>
using namespace std;
enum Mode{SHORT,MID,LONG,GLOBAL,LOCAL,SHUFFLE,INSTANT,GI,COUNT};
struct Life{
 int q,z;
};
template<class RNG>bool expire(int mode,Life& b,bool ok,bool eligible,RNG& rng){
 if(mode==SHORT)b.z=0;
 else if(mode==MID)b.z=6;
 else if(mode==LONG)b.z=12;
 else if(mode==INSTANT||mode==GI)b.z=ok&&(eligible||mode==GI)?12:0;
 else if(mode==GLOBAL||eligible)b.z=clamp(b.z+(ok?1:-1),0,12);
 return (rng()&((1u<<(b.z+2))-1))==0;
}
double survive(int z,int ticks){return pow(1.-ldexp(1.,-2-z),ticks);}
