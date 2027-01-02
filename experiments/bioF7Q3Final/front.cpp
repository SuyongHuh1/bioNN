// The front end alone: real charges of the 48 cells for paths visited at random, many situations mixed in one stream.
// Prints the fast potential of every visit; what it means is decided by the memory (final.py), not here.
#include "red.hpp"
namespace front { using namespace ge;
void go(int s,Mix mix,int G,int frames,int extra){
    Task t(s,0);auto init=t;init.out[1]=t.out[0];auto run=initial(init);auto&m=run.m;auto L=ge::layers[4];
    World env(t,mix,tests[L.which],L.gap);mt19937 dl(s+633423),gp(s+75437),vis(s+991177);for(auto&x:env.env.gaps)x.pre=dl()&1?8:4;
    warmJ.clear();Physical d(run,t,mix,env.env);State z=afterG(m,d.past.back());bool ok=d.ctrl;
    printf("W");for(auto&j:warmJ)printf(" %.9g",j[0]);puts("");
    int n=G*3*frames+extra;printf("V");for(int i=0;i<n;i++){int x=vis()%3;auto v=arrive3(m,t,kinds[mix][x],z,Lag{gp()&1?8:4,0},ok);z=afterG(m,v);printf(" %d %.9g",x,v.j[0]);}printf("\nK %d\n",ok);
}}
int main(int c,char**v){setup();arm='L';mixedLeak=true;front::go(atoi(v[1]),Mix(atoi(v[2])),atoi(v[3]),atoi(v[4]),atoi(v[5]));}
