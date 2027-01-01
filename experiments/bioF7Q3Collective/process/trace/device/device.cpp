#include "../selfselect/common.inc"
#include "../link/binding.hpp"
struct Noise{
 int code; double t; mt19937 rng; normal_distribution<double> G{0,1};
 Noise(int mode,int seed):code(mode),t(mode==6?1:mode==7?86400:10),rng(seed+872231){}
 float transfer(float x,float scale,bool bipolar){
  if(!code)return x;
  double lo=bipolar?-scale:0,span=scale-lo;
  double g=8+82*(x-lo)/span;
  assert(g>=7.999&&g<=90.001);
  double p=G(rng),d=G(rng),r=G(rng);
  if(code!=2&&code!=3)g+=(code==5?.00106879*g+.00081107:.01129027418*g+.0112185391)*p;
  g=clamp(g,8.,90.);
  if(code==3||code>=4)g+=-.08900206*log(t)+(.04201137*log(t)+.41183342)*d;
  if(code==2||code>=4)g+=.0277316483*log10(g)*sqrt(log((t+1e-6)/2e-6))*r;
  return lo+(clamp(g,8.,90.)-8)*span/82;
 }
};
struct Block{
 Run run;array<State,6> key;
 Block(Analog&a,int s):run(a,s){}
 void train(Path q,const U&f){
  for(int j=0;j<1152;j++)run.m.base.see(q.at(j),0,q.at(j+1));
  run.rest();
  for(int e=1;e<=40;e++){
   for(int i=0;i<32;i++){State z{};for(int j=0;j<12;j++)run.teach(q.at(j),0,q.at(j+1),z);}
   if(e%10==0)run.prune(0,0);
  }
  key[0]=encode(pastPath(q,0),f);
  for(int j=1;j<6;j++)key[j]=advanceZ(key[j-1],q.at(j-1),f);
 }
 void perturb(Noise&noise,bool core,float range){
  for(auto&v:key)for(float &x:v)x=noise.transfer(x,range*2,false);
  if(!core)return;
  auto apply=[&](float* ptr,int len,bool signedWeight){
   float peak=1e-6;
   for(int i=0;i<len;i++)peak=max(peak,abs(ptr[i]));
   for(int i=0;i<len;i++)ptr[i]=noise.transfer(ptr[i],peak,signedWeight);
  };
  auto &m=run.m;
  apply(m.base.u.data(),192,false);apply(m.base.W.data(),192,true);
  float peak=1e-6;
  for(auto&v:m.h[0].R)for(float x:v)peak=max(peak,abs(x));
  for(auto&v:m.h[0].R)for(float&x:v)x=noise.transfer(x,peak,true);
 }
};
float dist(const State&x,const State&y,int d){
 float s=0;for(int j=0;j<d;j++)s+=abs(x[j]-y[j]);return s/d;
}
void evaluate(int seed,int stage,int hard,int code,int core,int d,int n,vector<Path>&paths,vector<Block>&pool,U&f){
 for(int i=0;i<n;i++){
  auto q=paths[i];float own=0,other=99;
  auto choose=[&](int pos){
   State z=encode(pastPath(q,pos),f);float low=1e9;int id=-1;
   for(int j=0;j<n;j++)for(int k=0;k<6;k++){
    float v=dist(z,pool[j].key[k],d);
    if(!k&&!pos){if(i==j)own=v;else other=min(other,v);}
    if(v<low){low=v;id=j;}
   }
   return id;
  };
  int a=choose(0),b=choose(2),c=choose(5);
  auto &run=pool[a].run;int ev=0;State z{};
  for(int j=0;j<6;j++)ev+=run.m.step(q.at(j),0,z)==q.at(j+1);
  auto warm=[&](int slot,int j){
   auto &m=pool[slot].run.m;
   State st=encode(pastPath(q,j),m.base.u);int x=q.at(j);
   for(int k=j;k<j+3;k++)if((x=m.step(x,0,st))!=q.at(k+1))return false;
   return true;
  };
  int rel=pool[b].run.walk(q,2,3)&&pool[c].run.walk(q,5,3);
  int x=q.at(0);z={};for(int j=0;j<3;j++)x=run.m.step(x,0,z);
  cout<<seed<<','<<stage<<','<<hard<<','<<code<<','<<core<<','<<d<<','<<n<<','<<i<<','<<a<<','<<b<<','<<c<<','<<ev<<','<<rel<<','<<(x==q.at(3))<<','<<run.walk(q,0,120)<<','<<(warm(b,2)&&warm(c,5))<<','<<own<<','<<other<<'\n';
 }
}
int main(int argc,char**argv){
 gate='K';setMode(-2);int q;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);int stage=atoi(argv[3]);cout<<setprecision(9);
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
  #include "../split/paths.inc"
  Path p=*find_if(tasks.begin(),tasks.end(),[](auto p){return p.c==0&&p.g==0;});
  int A=p.at(0),D=p.at(1),B=p.at(2),C=p.at(5);
  for(int hard=0;hard<=(stage==1);hard++){
   vector<Path> paths={p,{0,0,{A,B,D,A,hard?D:B,C}},{0,0,{A,C,B,A,C,D}}};
   if(stage==1)paths.resize(2);
   if(stage==3){
    paths.clear();
    for(auto t:perm)if(t[1]<t[2])paths.push_back({0,0,{t[0],t[3],t[1],t[0],t[3],t[2]}});
    assert(paths.size()==12);
   }
   Analog first(seed,settings(),3);U f=first.u;float range=*max_element(f.begin(),f.begin()+192);
   vector<Block> original;original.reserve(paths.size());
   for(int i=0;i<int(paths.size());i++){
    int s=seed+i*7919;Analog a(s,settings(),3);original.emplace_back(a,s);original.back().train(paths[i],f);
   }
   for(int mode=0;mode<8;mode++){
    if(stage>1&&mode!=0&&mode!=4&&mode!=7)continue;
    for(int core=0;core<=1;core++){
     if(!core&&mode!=4&&mode!=7)continue;
     U input=f;Noise noise(mode,seed);for(int i=0;i<192;i++)input[i]=noise.transfer(input[i],range,false);
     auto pool=original;
     for(int i=0;i<int(pool.size());i++){
      Noise dev(mode,seed+100000*(i+1));pool[i].perturb(dev,core,range);
     }
     vector<int> ds=stage==1?vector<int>{48}:stage==2?vector<int>{48,24,12,8,4}:vector<int>{48,atoi(argv[4])};
     for(int d:ds)for(int n:{1,2,3,4,6,8,12})
      if(stage==3||n==int(paths.size()))evaluate(seed,stage,hard,mode,core,d,n,paths,pool,input);
    }
   }
  }
 }
}
