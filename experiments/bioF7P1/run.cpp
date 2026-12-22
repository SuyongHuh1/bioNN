#include "model.h"
using Task=vector<vector<int>>;
Task A={{0,1,2},{3,4,5}},B={{6,7,8},{9,10,11}},X={{0,1,2},{3,1,5}};
vector<It> stim(const vector<int>& v){return {P[v[0]],P[v[1]],P[v[2]]};}
using Engine=mt19937;
struct Trial:G{
 Engine kind,dir,perm;
 long changes=0,moved=0;
 void step(const vector<It>& S,string mode){
  if(mode=="H"){HID=1;learn1(S);return;}
  run(S,9,9);
  auto mg=[](float a,float b){return a+(1.f-a)*b;};
  for(int i=0;i<64;i+=2){
   int alt[K]={},edit[K]={};
   float up[K]={},dn[K]={};
   for(int k=0;k<K;k++)if(mode=="D"||((mode=="C"||mode=="CR")&&(kind()&1)))
    alt[k]=del[i][k]==2?1+2*(dir()&1):2;
   for(int t=11;t>=6;t--){
    int y=pr[t][i],v0=v[t][i],want=y?-1:1;
    if(y==x[t][i])continue;
    float T=te[t][i],m=max(0.f,y?v0-T:T-v0-1);
    for(int k=0;k<K;k++){
     int j=src[i][k],b=x[t-del[i][k]][j],ww=w[i][k],d=want;
     if(alt[k]){
      d=ww*(x[t-alt[k]][j]-b);
      if(d*want<=0)continue;
     }else if(!b||abs(ww)+want*sgn[j]<0||abs(ww)+want*sgn[j]>6)continue;
     float u=((v0+d>=T)!=y)?1.f:.25f/((1+m)*(1+m));
     float &q=(alt[k]||want*sgn[j]>0)?up[k]:dn[k];q=mg(q,u);
    }
   }
   bool any=false;
   for(int k=0;k<K;k++){
    float h=max(up[k],dn[k]);
    if(h>0&&double(g())/4294967296.<-expm1(-rt*h)){
     edit[k]=alt[k]?alt[k]-del[i][k]:(up[k]>=dn[k]?1:-1);any=true;
    }
   }
   if(!any)continue;
   if(mode=="WR"||mode=="CR"){
    int copy0[K];copy(edit,edit+K,copy0);
    int groups[7][K],counts[7]={};
    for(int k=0;k<K;k++)if(mode=="WR"||alt[k]){
     int c=alt[k]?del[i][k]:abs(w[i][k]);groups[c][counts[c]++]=k;
    }
    for(int c=0;c<7;c++)for(int j=counts[c]-1;j>0;j--)
     swap(edit[groups[c][j]],edit[groups[c][uniform_int_distribution<int>(0,j)(perm)]]);
    for(int k=0;k<K;k++)moved+=edit[k]&&edit[k]!=copy0[k];
   }
   for(int k=0;k<K;k++)if(edit[k]){
    if(alt[k]){
     del[i][k]+=edit[k];changes++;assert(del[i][k]>=1&&del[i][k]<=3);
    }else{
     int val=abs(w[i][k])+edit[k];assert(val>=0&&val<=6);
     w[i][k]=sgn[src[i][k]]*val;W++;
    }
   }
  }
 }
};
void calibrate(G& a,const Task& task,int seed){
 Engine g(seed+90111);
 for(int b=0;b<30;b++){
  int order[]={0,1};shuffle(order,order+2,g);
  for(int r:order){
   a.run(stim(task[r]),9,9);
   for(int i=0;i<N;i++){
    int count=0;for(int t=2;t<9;t++)count+=a.pr[t+3][i];
    a.th[i]=clamp(a.th[i]+(count/7.f-(sen[i]>=0?.25f:.15f)),1.f,12.f);
   }
  }
 }
}
struct Measure{int item=0,strict=0,ends=0,tp=0,fp=0,fn=0;};
Measure measure(G& z,const Task& task){
 Measure a;
 for(auto& r:task)for(int clamp:{3,6}){
  z.run(stim(r),clamp,9);
  for(int q=clamp/3;q<3;q++){
   double c[SN]={};
   for(int t=q*3+3;t<q*3+6;t++)for(int j=0;j<SN;j++){
    int bit=z.x[t][2*j],tar=P[r[q]][j];c[j]+=bit;
    if(clamp==3){a.tp+=bit&&tar;a.fp+=bit&&!tar;a.fn+=!bit&&tar;}
   }
   int best=dec(c),top=0,ties=0;
   for(auto& pat:P){
    int dot=inner_product(pat.begin(),pat.end(),c,0);
    if(dot>top){top=dot;ties=1;}else if(dot==top)ties++;
   }
   bool hit=best==r[q];
   if(clamp==3){a.item+=hit;a.strict+=hit&&ties==1;}
   else a.ends+=hit&&ties==1;
  }
 }
 assert(a.tp+a.fn==96);return a;
}
static Trial base,z,tmp;
int main(int argc,char** argv){
 int seed=atoi(argv[1]);rt=.0625;D=3;LV=6;
 init(base,seed);
 for(int context:{0,1}){
  auto& task=context?X:A;
  static Trial start;start=base;calibrate(start,task,seed);
  for(string mode:{"W","WR","H","D","C","CR"}){
   z=start;
   for(int b=0;b<=(1-context);b++){
    int key=seed+b*100000;
    Engine order(key+1111);z.g.seed(key+6666);z.kind.seed(key+1700000);z.dir.seed(key+1800000);z.perm.seed(key+1900000);
    z.W=z.changes=z.moved=0;
    for(int ep=0;ep<=512;ep++){
     if(ep){
      int o[]={0,1};shuffle(o,o+2,order);
      for(int i:o)z.step(stim((b?B:task)[i]),mode);
     }
     if(ep!=0&&ep!=64&&ep!=512)continue;
     tmp=z;memcpy(tmp.del,start.del,sizeof(tmp.del));
     for(int test=0;test<=b;test++){
      auto& eval=test?B:task;
      Measure m=measure(z,eval),reset=measure(tmp,eval);
      cout<<seed<<','<<mode<<','<<(context?"X":b?"B":"A")<<','<<ep<<','<<(context?"X":test?"B":"A")<<','<<m.item<<','<<m.strict<<','<<m.ends<<','<<m.tp<<','<<m.fp<<','<<m.fn<<','<<z.W<<','<<z.changes<<','<<z.moved<<','<<reset.item<<','<<reset.ends<<endl;
     }
    }
   }
  }
 }
}
