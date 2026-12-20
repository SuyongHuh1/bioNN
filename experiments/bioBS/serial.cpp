#include "common.h"
int score(int y,int target){return 4-__builtin_popcount(y^target);}
int signum(int x){return (x>0)-(x<0);}
void flip(int j){sgn[j/3]^=1<<(j%3);}
int run(){
 Net n;n.until(49);int h[6];for(auto &v:h){v=n.now()[readout];n.step();}return vote(h);}
int late(int target){
 Net n;n.until(145);Reader r;int m=0;
 for(int i=0;i<28;i++){int y=r.push(n.now()[readout]);if(i>=8)m|=y^target;n.step();}return 4-__builtin_popcount(m);}
using V=array<int,144>;
int main(int argc,char**argv){
 int part=atoi(argv[1]);ofstream f("serial"+to_string(part)+".csv");
 f<<"seed,target,n,attempts,ever,final,late,loss,accepted\n";
 for(int seed=9900+part;seed<10020;seed+=8)for(int t=1;t<=14;t++)for(int n:{1,2,4}){
 init(seed);mt19937 g(seed*10000+t);V p;iota(p.begin(),p.end(),0);
 int y=run(),accepted=0,loss=0;bool ever=y==t;
 for(int i=1;i<=1024/n;i++){
 for(int j=0;j<4;j++){swap(p[j],p[j+g()%(144-j)]);flip(p[j]);}
 int z=run(),q[]={1,2,4,8};shuffle(q,q+4,g);
 bool veto=false;
 for(int j=0;j<n;j++)veto|=!(q[j]&(y^t))&&bool(q[j]&(z^t));
 if(!veto){loss+=__builtin_popcount((z^t)&~(y^t));accepted++;y=z;}
 else for(int j=0;j<4;j++)flip(p[j]);
 ever|=y==t;
 if(i==256||i==1024/n)f<<seed<<','<<t<<','<<n<<','<<i<<','<<ever<<','<<score(y,t)<<','<<late(t)<<','<<loss<<','<<accepted<<'\n';
 }
 }}
