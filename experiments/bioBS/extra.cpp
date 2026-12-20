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
 int part=atoi(argv[1]);string fn=to_string(part)+".csv";
 ofstream c("extra"+fn);
 c<<"seed,target,k,mode,attempts,used,accepted,initial,train,late\n";
 for(int seed=9600+part;seed<9720;seed+=8)for(int t=1;t<=14;t++)for(int k:{4})for(int mode=0;mode<7;mode++){
 init(seed);mt19937 g(seed*100+t);V p;iota(p.begin(),p.end(),0);
 int y=run(),start=score(y,t),used=0,accepted=0;
 for(int i=1;i<=256;i++){
 if(y!=t){
 used++;for(int j=0;j<k;j++){swap(p[j],p[j+g()%(144-j)]);flip(p[j]);}
 int z=run(),bit=1<<(g()%4),d=score(z,t)-score(y,t);
 if((mode==4&&(d>0||z==y))||(mode==5&&(!((z^t)&bit)||((y^t)&bit)))||(mode==6&&(((z^t)&~(y^t))==0))||mode==3||(mode==0&&d>0)||(mode==1&&d>=0)||(mode==2&&((y^t)&bit)&&!((z^t)&bit))){y=z;accepted++;}
 else for(int j=0;j<k;j++)flip(p[j]);}
 if(i==256/k||i==256)c<<seed<<','<<t<<','<<k<<','<<mode<<','<<i<<','<<used<<','<<accepted<<','<<start<<','<<score(y,t)<<','<<late(t)<<'\n';
 }
 }
}
