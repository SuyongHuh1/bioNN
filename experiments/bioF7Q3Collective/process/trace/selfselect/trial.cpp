#include "common.inc"
struct Router{
 State x{},y{};
 int n=0,changes=0;
 bool live=false;
 char mode;
 static float dist(const State&u,const State&v){
  float s=0;for(int d=0;d<DIM;d++)s+=abs(u[d]-v[d]);return s/DIM;
 }
 static void update(State&w,const State&z,float k){
  for(int d=0;d<DIM;d++)w[d]+=k*(z[d]-w[d]);
 }
 int select(const State&z,bool learn){
  if(mode=='W'){
   if(learn&&n<2){int j=n++;(j?y:x)=z;return j;}
   int j=dist(y,z)<dist(x,z);
   if(learn){update(j?y:x,z,1.f/16);changes++;}
   return j;
  }
  if(learn){
   if(n&&dist(x,z)<=.015f){
    if(live)update(y,z,.25f);else y=z;
    live=true;changes++;
   }
   n++;x=z;
  }
  return live&&dist(y,z)<=.03f;
 }
};
struct Trial{Hist h;int v;}; // -1 path, otherwise number. v is hidden from the router.
#include "init.inc"
 for(int order=0;order<3;order++)for(char mode:string("OWRFLV")){
  Analog a(seed,settings(),3),b(seed+7919,settings(),3);
  Run banks[2]={Run(a,seed),Run(b,seed+7919)};
  Router rt;rt.mode=mode;
  auto charge=[&](Hist h){
   State z{};
   for(int j=mode=='L'?5:0;j<6;j++)for(int d=0;d<DIM;d++)
    z[d]=.5f*z[d]+banks[0].m.base.u[h[j]*DIM+d];
   return z;
  };
  mt19937 prior(seed+811),mix(seed+888),num(seed+332),phase(seed+61);
  int writes[2][2]={};
  auto training=[&](bool base){
   vector<Trial> batch;
   auto nums=train;
   int rounds=base?3:40;
   for(int e=1;e<=rounds;e++){
    shuffle(nums.begin(),nums.end(),num);
    for(int i:nums){
     int x=train[prior()%96],y=train[prior()%96];
     Hist h=pastNum(x,y);h[5]=p.at(5);batch.push_back({h,i});
    }
    for(int i=0;i<32;i++)batch.push_back({pastPath(p,mode=='V'?phase()%6:0),-1});
    if(!base||e==rounds){
     if(order==2)shuffle(batch.begin(),batch.end(),mix);
     else stable_sort(batch.begin(),batch.end(),[&](auto &u,auto &v){
       return order==0?(u.v>=0&&v.v<0):(u.v<0&&v.v>=0);
     });
     for(auto &trial:batch){
      int slot=rt.select(charge(trial.h),true);
      bool path=trial.v<0;
      if(mode=='O'||mode=='F')slot=path;
      writes[path][slot]++;
      auto &run=banks[slot];State z{};
      for(int j=0;j<(path?12:4);j++){
       int a=path?p.at(j):dig(trial.v,j);
       int y=path?p.at(j+1):dig(2*trial.v,j);
       if(base)run.m.base.see(a,0,y);else run.teach(a,0,y,z);
      }
     }
     batch.clear();
     for(auto &run:banks)if(base)run.rest();else if(e%10==0)run.prune(0,0);
    }
   }
  };
  training(true);training(false);
  int scores[2]={banks[0].score(test),banks[1].score(test)};
  for(char arm:mode=='R'?string("RSZ"):string(1,mode)){
   mt19937 noise(seed+13383),r(seed+23317);
   auto read=[&](Hist h,bool ispath){
    if(arm=='O')return int(ispath);
    if(arm=='S')shuffle(h.begin(),h.end()-1,noise);
    return rt.select(arm=='Z'?State{}:charge(h),false);
   };
   int mask=0,ones=0,eq=0,eq1=0;
   for(int j=0;j<24;j++){
    int x=r()%128,y=r()%128;auto h=pastNum(x,y);h[5]=p.at(5);
    int slot=read(h,false);ones+=slot;mask|=scores[slot]&(1<<j);
    if(dig(test[j],0)==p.at(0)){eq++;eq1+=slot;}
   }
   int pa=read(pastPath(p,0),true),pb=read(pastPath(p,2),true),pc=read(pastPath(p,5),true);
   auto &t=banks[pa];State z{};int ev=0;
   for(int j=0;j<6;j++)ev+=t.m.step(p.at(j),0,z)==p.at(j+1);
   int rel=banks[pb].walk(p,2,3)&&banks[pc].walk(p,5,3);
   int x=p.at(0);z={};for(int j=0;j<3;j++)x=t.m.step(x,0,z);
   cout<<seed<<','<<order<<','<<arm<<','<<writes[0][1]<<','<<writes[1][1]<<','<<rt.changes<<','<<mask<<','<<ev<<','<<rel<<','<<(x==p.at(3))<<','<<t.walk(p,0,120)<<','<<ones<<','<<eq<<','<<eq1<<','<<pa<<','<<pb<<','<<pc<<'\n';
  }
 }
 }
}
