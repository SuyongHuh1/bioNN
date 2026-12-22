#include "common.h"
const int lengths[]={3,6,12,24,48};
static Trial base,z;
struct Input{int bits[57][N];} seqs[2];
void clampRun(G& net,int r,int l,bool release){
 int E=6+l,hold=release?3+l:E;
 for(int t=0;t<3;t++)fill(net.x[t],net.x[t]+N,0);
 float f[N]={};
 for(int t=0;t<E;t++)for(int i=0;i<N;i++){
  int v=0;
  for(int k=0;k<K;k++)v+=net.w[i][k]*net.x[t+3-net.del[i][k]][net.src[i][k]];
  float th=net.th[i]+f[i];
  int pat=X[r][t<3?0:t<3+l?1:2];
  int bit=sen[i]>=0&&t<hold?P[pat][sen[i]]:v>=th;
  net.x[t+3][i]=bit;
  if(sen[i]<0)f[i]=f[i]*DEC+INC*bit;
 }
}
void train(int r,int l){
 auto& u=seqs[r].bits;
 for(int i=0;i<64;i+=2){
  float up[K]={},dn[K]={};
  for(int t=l+8;t>=6;t--){
   int v=0;
   for(int k=0;k<K;k++)v+=z.w[i][k]*u[t-z.del[i][k]][z.src[i][k]];
   float th=z.th[i];int y=v>=th;
   if(y==u[t][i])continue;
   int want=y?-1:1;float m=max(0.f,y?v-th:th-v-1);
   float p=((v+want>=th)!=y)?1.f:.25f/((1+m)*(1+m));
   for(int k=0;k<K;k++){
    int j=z.src[i][k];if(!u[t-z.del[i][k]][j])continue;
    int val=abs(z.w[i][k])+want*sgn[j];
    if(val<0||val>6)continue;
    float& q=want*sgn[j]>0?up[k]:dn[k];q+=(1.f-q)*p;
   }
  }
  for(int k=0;k<K;k++){
   float h=max(up[k],dn[k]);
   if(h>0&&double(z.g())/4294967296.<-expm1(-rt*h)){
    z.w[i][k]+=sgn[z.src[i][k]]*(up[k]>=dn[k]?1:-1);z.W++;
   }
  }
 }
}
pair<int,string> evaluate(int r,int l){
 clampRun(z,r,l,true);
 string out;
 for(int t=l+6;t<l+9;t++)for(int j=0;j<SN;j++)out+=char('0'+z.x[t][2*j]);
 int idx=-1,high=0;
 for(int j=0;j<12;j++){
  int sc=0;for(int b=0;b<96;b++)sc+=(out[b]-'0')*P[j][b%32];
  if(sc>high){high=sc;idx=j;}else if(sc==high)idx=-1;
 }
 return {idx,out};
}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);D=3;LV=6;rt=.0625;
 init(base,seed);calibrate(base,X,seed);
 ofstream ref("replay/"+to_string(seed)+".csv");
 for(int l:lengths){
  z=base;
  for(int j:{0,1}){
   clampRun(z,j,l,false);
   memcpy(seqs[j].bits,z.x,(l+9)*sizeof(z.x[0]));
  }
  z.g.seed(seed+6666);Engine g(seed+1111);
  for(int e=0;e<=512;e++){
   if(e){
    int o[]={0,1};shuffle(o,o+2,g);
    for(int r:o)train(r,l);
   }
   if(l==3&&(e==0||e==64||e==512)){
    auto m=measure(z,X);
    ref<<seed<<",W,X,"<<e<<",X,"<<m.item<<','<<m.strict<<','<<m.ends<<','<<m.tp<<','<<m.fp<<','<<m.fn<<','<<z.W<<",0,0,"<<m.item<<','<<m.ends<<endl;
   }
   if(e==0||e==512)for(int d:lengths){
    auto a=evaluate(0,d),b=evaluate(1,d);
    cout<<seed<<','<<l<<','<<d<<','<<e<<','<<z.W<<','<<a.first<<','<<b.first<<','<<a.second<<','<<b.second<<endl;
   }
  }
 }
}
