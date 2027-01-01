#include "../selfselect/common.inc"
#include "binding.hpp"
struct MemoryBlock{
 Run run;Key start;Mark tail;int writes=0;
 MemoryBlock(Analog &a,int seed):run(a,seed){}
};
#include "../selfselect/init.inc"
 int A=p.at(0),D=p.at(1),B=p.at(2),C=p.at(5);
 Path paths[3]={p,{0,0,{A,B,D,A,B,C}},{0,0,{A,C,B,A,C,D}}};
 for(int n=1;n<=3;n++)for(char arm:string("GFOXT")){
  if(n!=2&&(arm=='X'||arm=='T'))continue;
  vector<MemoryBlock> pool;pool.reserve(4);
  auto add=[&](){
   int s=seed+7919*pool.size();Analog init(s,settings(),3);
   pool.emplace_back(init,s);
  };
  add();
  if(arm=='O')while(int(pool.size())<n)add();
  U frozen=pool[0].run.m.base.u;
  auto source=[&]()->const U&{return arm=='F'?frozen:pool[0].run.m.base.u;};
  int sat=0,phase=0,write[3][4]={};
  auto choose=[&](int task,bool learning,int offset,int duration){
   if(arm=='O')return task;
   if(arm=='X')return 0;
   State z=encode(pastPath(paths[task],offset),source());
   int best=0;float low=1.e9f;
   for(int j=0;j<int(pool.size());j++){
    auto &b=pool[j];float dist=min(b.start.dist(z),b.tail.dist(z,duration));
    if(dist<low){best=j;low=dist;}
   }
   if(learning&&pool[0].start.on&&(arm=='T'?pool.size()<2:low>.03f)){
    if(pool.size()<4){best=pool.size();add();}else sat++;
   }
   if(learning)pool[best].start.learn(z);
   return best;
  };
  mt19937 mix(seed+341);
  for(int e=0;e<=40;e++){
   vector<int> order;
   for(int i=0;i<n;i++)order.insert(order.end(),e?32:96,i);
   shuffle(order.begin(),order.end(),mix);
   for(int i:order){
    int j=choose(i,true,0,0);
    auto &b=pool[j];b.writes++;write[i][j]++;
    auto &q=paths[i];State z{},tail=encode(pastPath(q,0),source());
    for(int t=0;t<12;t++){
     if(t<5){tail=advanceZ(tail,q.at(t),source());b.tail.k[t].learn(tail);}
     if(!e)b.run.m.base.see(q.at(t),0,q.at(t+1));
     else b.run.teach(q.at(t),0,q.at(t+1),z);
    }
   }
   if(!e)phase=pool.size();
   for(auto&b:pool)if(!e)b.run.rest();else if(e%10==0)b.run.prune(0,0);
  }
  int nz=0,used=0;set<int> dominant;
  for(auto &b:pool){
   auto&m=b.run.m;used+=b.writes>0;
   for(auto x:m.base.u)nz+=x!=0;
   for(auto x:m.base.W)nz+=x!=0;
   for(auto &h:m.h)for(auto &v:h.R)for(auto x:v)nz+=x!=0;
  }
  for(int duration:{0,5}){
   for(int i=0;i<n;i++){
    auto&q=paths[i];int main=max_element(write[i],write[i]+4)-write[i];
    int a=choose(i,false,0,duration),b=choose(i,false,2,duration),c=choose(i,false,5,duration);
    auto &run=pool[a].run;
    int ev=0;State z{};
    for(int k=0;k<6;k++)ev+=run.m.step(q.at(k),0,z)==q.at(k+1);
    auto warm=[&](int slot,int j){
     auto &u=pool[slot].run.m;
     State st=encode(pastPath(q,j),u.base.u);int x=q.at(j);
     for(int k=j;k<j+3;k++)if((x=u.step(x,0,st))!=q.at(k+1))return false;
     return true;
    };
    int rel=pool[b].run.walk(q,2,3)&&pool[c].run.walk(q,5,3);
    int x=A;z={};for(int k=0;k<3;k++)x=run.m.step(x,0,z);
    cout<<seed<<','<<n<<','<<arm<<','<<duration<<','<<i<<','<<phase<<','<<pool.size()<<','<<used<<','<<nz<<','<<sat<<','<<main<<','<<a<<','<<b<<','<<c<<','<<ev<<','<<rel<<','<<(x==A)<<','<<run.walk(q,0,120)<<','<<(warm(b,2)&&warm(c,5));
    for(int w:write[i])cout<<','<<w;
    cout<<'\n';
   }
  }
 }
 }
}
