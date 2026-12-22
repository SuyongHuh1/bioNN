#include "common.h"
struct Stats{
 long proposed=0,direct=0,queued=0,accepted=0,rejected=0,expired=0,errors=0;
};
struct Slow:Trial{
 int mark[64][K]={},age[64][K]={};
 Stats c;
 int count(){
  int n=0;
  for(int i=0;i<64;i+=2)for(int k=0;k<K;k++)n+=mark[i][k]!=0;
  return n;
 }
 void applyTemp(int sign){
  for(int i=0;i<64;i+=2)for(int k=0;k<K;k++)w[i][k]+=sign*mark[i][k];
 }
 void learn(const vector<It>& S,string a){
  bool active=a!="Q";
  if(active)applyTemp(1);
  run(S,9,9);
  if(active)applyTemp(-1);
  auto mg=[](float x,float y){return x+(1.f-x)*y;};
  for(int i=0;i<64;i+=2){
   float up[K]={},dn[K]={};int votes[K]={};
   for(int t=11;t>=6;t--){
    int y=pr[t][i],goal=x[t][i],V=v[t][i],want=y?-1:1;
    c.errors+=y!=goal;
    float T=te[t][i],m=max(0.f,y?V-T:T-V-1);
    for(int k=0;k<K;k++){
     int j=src[i][k];if(!x[t-del[i][k]][j])continue;
     int amount=mark[i][k];
     if(amount){
      int before=V-(active?amount:0);
      votes[k]+=int(((before+amount>=T)==goal))-int(((before>=T)==goal));
     }else if(y!=goal){
      int val=abs(w[i][k])+want*sgn[j];if(val<0||val>6)continue;
      float u=((V+want>=T)!=y)?1.f:.25f/((1+m)*(1+m));
      auto &q=want*sgn[j]>0?up[k]:dn[k];q=mg(q,u);
     }
    }
   }
   for(int k=0;k<K;k++){
    int &delta=mark[i][k],&ttl=age[i][k];
    if(delta){
     assert(ttl>0);--ttl;
     if(votes[k]>0){w[i][k]+=delta;c.accepted++;}
     else if(votes[k]<0)c.rejected++;
     else if(!ttl)c.expired++;
     else continue;
     delta=ttl=0;
    }else{
     float h=max(up[k],dn[k]);
     if(h>0&&double(g())/4294967296.<-expm1(-rt*h)){
      c.proposed++;int dw=sgn[src[i][k]]*(up[k]>=dn[k]?1:-1);
      if(a=="W"||a=="L"||(a=="M"&&(kind()&1))){w[i][k]+=dw;c.direct++;}
      else{delta=dw;ttl=8;c.queued++;}
     }
    }
    int ss=sgn[src[i][k]];
    assert(w[i][k]*ss>=0&&w[i][k]*ss<=6&&(w[i][k]+delta)*ss>=0&&(w[i][k]+delta)*ss<=6);
   }
  }
 }
};
static Slow base,z;
int main(int argc,char**argv){
 int seed=atoi(argv[1]);bool dev=argc>2;D=3;LV=6;
 init(base,seed);calibrate(base,A,seed);
 for(string a:{"W","L","T","M","Q"}){
  if(dev&&a!="W")continue;
  z=base;rt=a=="L"?.03125:.0625;z.kind.seed(seed+1700000);
  for(int stage=0;stage<2;stage++){
   int key=seed+100000*stage;
   Engine order(key+1111);z.g.seed(key+6666);
   auto record=[&](int n){
    auto ma=measure(z,A),mb=measure(z,B);
    int left=z.count();
    if(a!="Q")z.applyTemp(1);
    auto va=measure(z,A),vb=measure(z,B);
    if(a!="Q")z.applyTemp(-1);
    auto c=z.c;
    assert(c.proposed==c.direct+c.queued&&c.queued==c.accepted+c.rejected+c.expired+left);
    if(dev){
     if(n==0||n==128||n==1024){
      for(int j=0;j<=stage;j++){
       auto m=j?mb:ma;
       cout<<seed<<",W,"<<(stage?"B":"A")<<','<<n/2<<','<<(j?"B":"A")<<','<<m.item<<','<<m.strict<<','<<m.ends<<','<<m.tp<<','<<m.fp<<','<<m.fn<<','<<c.direct<<",0,0,"<<m.item<<','<<m.ends<<endl;
      }
     }
     return;
    }
    cout<<seed<<','<<a<<','<<stage<<','<<n<<','<<ma.strict<<','<<mb.strict<<','<<va.strict<<','<<vb.strict<<','<<left<<','<<c.proposed<<','<<c.direct<<','<<c.queued<<','<<c.accepted<<','<<c.rejected<<','<<c.expired<<','<<c.errors<<endl;
   };
   if(dev)z.c=Stats{};
   record(0);
   for(int e=1;e<=512;e++){
    int o[]={0,1};shuffle(o,o+2,order);
    for(int r:o)z.learn(stim((stage?B:A)[r]),a);
    if(e==8||e==32||e==64||e==128||e==256||e==512)record(2*e);
   }
  }
 }
}
