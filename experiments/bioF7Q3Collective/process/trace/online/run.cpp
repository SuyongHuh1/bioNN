#include "prior.inc"
#include "device.hpp"
using Keys=array<State,6>;
struct Slot{
 Block b;
 Keys gain;
 float threshold;
 int generation=0;
 Slot(int seed,const Config&cfg,float th):b(makeBlock(seed)){
  Rand r(seed+810000);
  for(auto &row:gain)for(float &v:row)v=max(.1f,1+cfg.gain*r());
  threshold=th*max(.1f,1+cfg.theta*r());
 }
 static Block makeBlock(int s){
  Analog a(s,settings(),3);Block b(a,s);b.key={};return b;
 }
};
struct Record{
 array<int,12> cnt{},gen{};
 int shadow=-1;
 bool unique=false;
};
struct ScoresOut{
 int a,b,c,ev=0,aut=0,full=1,rel=1,end=0,legacy,reset,damage=0,late=0,ok=1;
};
struct Circuit{
 int seed,cap,d,active=0,fifo=0;
 char arm;
 float th;
 U f;
 Device hw;
 vector<Slot> slots;
 long long calls=0,miss=0,recycle=0,reject=0,keyChanges=0,comparisons=0,writes=0;
 mt19937 pick;
 Circuit(int s,int cap,int d,char arm,float th,Config cfg):seed(s),cap(cap),d(d),arm(arm),th(th),
  f(Analog(s,settings(),3).u),hw(cfg,s,d,2 * *max_element(f.begin(),f.begin()+4*DIM)),pick(s+29000){
  slots.reserve(cap);
  for(int i=0;i<cap;i++)slots.emplace_back(seed+i*7919,cfg,th);
  if(arm=='K'||arm=='B'||arm=='O')active=cap;
  if(arm=='K'){
   mt19937 rg(seed+391003);
   for(auto &t:slots)for(auto &k:t.b.key){
    Hist h;for(int &a:h)a=rg()%4;k=hw.encodeCue(h,6,f);
   }
  }
 }
 int nearest(const State&z,int count,float &low){
  low=1e9;int best=-1;
  for(int j=0;j<active;j++)for(int k=0;k<count;k++){
   auto &w=slots[j].b.key[k];float sum=0;
   for(int l=0;l<d;l++)sum+=abs(z[l]-hw.sense(w[l]));
   float dist=sum/d;
   if(dist<low){low=dist;best=j;}
  }
  return best;
 }
 // No task, answer, write log or path index passed to automatic selection.
 int select(const State&z,bool train,bool&fresh){
  fresh=false;
  if(arm=='B'||(!train&&arm=='R'))return uniform_int_distribution<int>(0,active-1)(pick);
  float low;
  if(train)comparisons+=active*d;
  int j=nearest(z,train?1:6,low);
  if(train&&(j<0||low>slots[j].threshold)){
   if(active<cap){fresh=true;return active++;}
   miss++;
   if(arm=='H') {reject++;return -1;}
   if(arm=='F'){
    j=fifo++%cap;recycle++;slots[j].generation++;
    slots[j].b=Slot::makeBlock(seed+j*7919);fresh=true;
   }
  }
  return j;
 }
 void present(Hist h,const Path&q,int e,int forced,Record&log){
  calls++;
  State z=hw.encodeCue(h,6,f);
  bool fresh=false;
  int j=arm=='O'?forced:select(z,true,fresh);
  if(j<0)return;
  auto &slot=slots[j];auto &b=slot.b;
  writes++;
  log.cnt[j]++;log.gen[j]=slot.generation;
  if(arm!='O'&&arm!='K'&&arm!='B'){
   for(int k=0;k<6;k++){
    auto &row=b.key[k];
    for(int l=0;l<d;l++)row[l]=hw.update(row[l],z[l],slot.gain[k][l],fresh,keyChanges);
    if(k<5)z=hw.advance(z,q.at(k),f);
   }
  }
  State charge{};
  for(int k=0;k<12;k++){
   if(!e)b.run.m.base.see(q.at(k),0,q.at(k+1));
   else b.run.teach(q.at(k),0,q.at(k+1),charge);
  }
 }
 void train(const vector<Path>&p,int first,int stop,vector<Record>&logs){
  mt19937 mix(seed+341+first);
  auto before=writes;
  for(int e=0;e<=40;e++){
   vector<int> order;
   for(int i=first;i<stop;i++)order.insert(order.end(),e?32:96,i);
   if(stop-first>1)shuffle(order.begin(),order.end(),mix);
   for(int i:order)present(pastPath(p[i],0),p[i],e,arm=='O'?i:-1,logs[i]);
   // Only the written bank(s) receive the local training and rest phases.
   for(int j=0;j<active;j++){
    bool touched=false;
    for(int i=first;i<stop;i++)touched|=logs[i].cnt[j]>0;
    if(!touched)continue;
    if(!e)slots[j].b.run.rest();
    else if(e%10==0&&arm!='N')slots[j].b.run.prune(0,0);
   }
  }
  assert(writes>=before);
 }
 void retain(){
  // Apply once to a separate read-only snapshot. Evaluation never advances training noise.
  hw.rd=Rand(seed+991023);pick.seed(seed+991024);
  for(int j=0;j<active;j++){
   auto &b=slots[j].b;
   Rand r(seed+822001+j*10000);
   for(auto&key:b.key)for(int k=0;k<d;k++)key[k]=hw.age(key[k],r);
   if(hw.c.core){
    Noise n(4,seed+100000*(j+1));
    auto save=b.key;
    b.perturb(n,true,hw.span*.5f);
    b.key=save;
   }
  }
 }
 int read(Hist h,int L,int oracle){
  if(arm=='O')return oracle;
  State z=hw.encodeCue(h,L,f);bool unused;
  return select(z,false,unused);
 }
 ScoresOut score(Path q,int L,int oracle){
  ScoresOut y{};
  y.a=read(pastPath(q,0),L,oracle);
  y.b=read(pastPath(q,2),L,oracle);
  y.c=read(pastPath(q,5),L,oracle);
  auto &m=slots[y.a].b.run.m;
  State z{};
  for(int i=0;i<6;i++)y.ev+=m.step(q.at(i),0,z)==q.at(i+1);
  int x=q.at(0);z={};
  for(int i=0;i<120;i++){
   x=m.step(x,0,z);bool right=x==q.at(i+1);
   if(i<6)y.aut+=right;
   if(i==2)y.legacy=right;
   if(i<12)y.ok&=right;
   y.full&=right;
  }
  y.reset=slots[y.b].b.run.walk(q,2,3)&&slots[y.c].b.run.walk(q,5,3);
  for(int j:{2,5}){
   auto &u=slots[j==2?y.b:y.c].b.run.m;
   z={};x=q.at(j);
   for(int t=6-L;t<6;t++)z=advanceZ(z,q.at(j+t),u.base.u);
   for(int t=j;t<j+3;t++){
    x=u.step(x,0,z);
    y.rel&=x==q.at(t+1);
   }
   y.end+=x==q.at(j+3);
  }
  for(int offset=1;offset<=3;offset++){
   z={};x=q.at(0);bool recovered=y.ok,wrong=false;
   for(int i=0;i<12;i++){
    if(i==4)x=(x+offset)%4;
    x=m.step(x,0,z);
    if(i==4)wrong=x!=q.at(5);
    if(i>=9)recovered&=x==q.at(i+1);
   }
   y.damage+=recovered;y.late+=recovered&&wrong;
  }
  return y;
 }
};
void test(Circuit model,const vector<Path>&p,int n,int L,vector<Record> log,
          int stage,int hard,int th,bool snapshot){
 model.retain();int total=0;
 int shared[12]={};
 for(int i=0;i<n;i++){
  auto &r=log[i];int top=*max_element(r.cnt.begin(),r.cnt.end());
  if(top&&count(r.cnt.begin(),r.cnt.end(),top)==1){
   r.shadow=max_element(r.cnt.begin(),r.cnt.end())-r.cnt.begin();
   if(r.gen[r.shadow]==model.slots[r.shadow].generation)shared[r.shadow]++;
  }
 }
 for(int i=0;i<n;i++){
  if(!snapshot&&i!=n-1)continue;
  auto &r=log[i];int id=r.shadow;
  bool live=id>=0&&r.gen[id]==model.slots[id].generation;
  bool unique=live&&shared[id]==1;
  int seen=accumulate(r.cnt.begin(),r.cnt.end(),0);
  int used=count_if(r.cnt.begin(),r.cnt.end(),[](int v){return v>0;});
  int top=*max_element(r.cnt.begin(),r.cnt.end());
  // Common evaluator variates for the same probe at all checkpoints.
  model.hw.rd=Rand(model.seed+991023+2000*i);model.pick.seed(model.seed+991024+2000*i);
  auto a=model.score(p[i],L,model.arm=='O'?i:-1);
  assert(a.a>=0&&a.b>=0&&a.c>=0);
  cout<<model.seed<<','<<stage<<','<<hard<<','<<th<<','<<model.hw.c.name<<','<<model.arm<<','
      <<model.cap<<','<<model.d<<','<<L<<','<<n<<','<<i<<','<<snapshot<<','<<model.active<<','
      <<model.miss<<','<<model.reject<<','<<model.recycle<<','<<model.writes<<','<<model.keyChanges<<','
      <<model.comparisons<<','<<seen<<','<<used<<','<<top<<','<<id<<','<<live<<','<<unique<<','
      <<a.a<<','<<a.b<<','<<a.c<<','<<a.ev<<','<<a.aut<<','<<a.legacy<<','<<a.end<<','<<a.full<<','
      <<a.reset<<','<<a.rel<<','<<a.ok<<','<<a.damage<<','<<a.late<<'\n';
  total++;
 }
 assert(total==(snapshot?n:1));
}
int main(int argc,char **argv){
 assert(argc==4);int stage=atoi(argv[1]);
 gate='K';setMode(-2);int q=0;
 while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);
 for(int seed=atoi(argv[2]);seed<=atoi(argv[3]);seed++){
  #include "../split/paths.inc"
  Path p=*find_if(tasks.begin(),tasks.end(),[](auto p){return p.c==0&&p.g==0;});
  int A=p.at(0),D=p.at(1),B=p.at(2),C=p.at(5);
  vector<Path> pool;
  for(auto t:perm)if(t[1]<t[2])pool.push_back({0,0,{t[0],t[3],t[1],t[0],t[3],t[2]}});
  assert(pool.size()==12);
  if(stage==1){
   for(int hard:{0,1})for(int th:{3,20}){
    vector<Path> paths={p,{0,0,{A,B,D,A,hard?D:B,C}}};
    for(auto cfg:scan()){
     for(char arm:string(cfg.name=="I"||cfg.name=="M"?"AOKBR":"A")){
      Circuit m(seed,4,48,arm,th*.001f,cfg);vector<Record> log(2);
      m.train(paths,0,2,log);test(m,paths,2,6,log,1,hard,th,true);
     }
    }
   }
  }else if(stage==2){
   for(auto cfg:{Config("I"),joint()})for(int d:{48,24,12,8,4}){
    Circuit m(seed,6,d,'A',.020f,cfg);vector<Record> log(6);m.train(pool,0,6,log);
    for(int L=6;L>=0;L--)test(m,pool,6,L,log,2,0,20,true);
   }
  }else{
   assert(stage==3);
   for(int i=0;i<12;i++){
    cerr<<seed<<','<<i<<',';
    for(int a:pool[i].p)cerr<<a;
    cerr<<'\n';
   }
   for(auto cfg:{Config("I"),joint()})for(int cap:{3,6,12})for(char arm:string("AHFNROa")){
    if(arm=='O'&&cap<12)continue;
    Circuit m(seed,cap,arm=='a'?8:48,arm=='a'?'A':arm,.020f,cfg);
    vector<Record> log(12);
    for(int i=0;i<12;i++){
     m.train(pool,i,i+1,log);
     test(m,pool,i+1,6,log,3,0,20,false);
     if(i==2||i==5||i==11)test(m,pool,i+1,6,log,3,0,20,true);
    }
   }
  }
 }
 return 0;
}
