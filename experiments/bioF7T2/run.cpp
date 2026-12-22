#include "timing.h"
struct Edit{int q,d;};
struct State{
 Learner z;
 mt19937 order[2],proposal[2],mix,kind,dir,loc;
 int writes[2]={},seen[2]={},err=0,last=0,delays=0;
 vector<vector<Edit>> hist;
 State(Net&n,Sim&base,int seed):z(n,base,22,F,seed),mix(seed+13000000),kind(seed+18000000),dir(seed+19000000),loc(seed+20000000){
  for(int j=0;j<2;j++){order[j].seed(seed+100000*j+2222);proposal[j].seed(seed+100000*j+6666);}
 }
 int next(int q){return z.n.e[q/8][q%8].d==2?1+2*(dir()&1):2;}
 void apply(Edit e){
  if(!e.d)z.flip(e.q);
  else{int& d=z.n.e[e.q/8][e.q%8].d;assert(abs(d-e.d)==1);d=e.d;delays++;}
 }
 bool step(int task,int r,int target,int arm){
  seen[task]++;
  if(z.run(r)==(target^(r/2)^(r%2)))return true;
  err++;
  if(arm)for(int q:valid)z.delayTo[q]=(arm%2||(kind()&1))?next(q):0;
  z.change(-1);
  vector<Edit> edits;
  for(int q:valid)if(z.probe[q]>0&&double(proposal[task]())/4294967296.<-expm1(-rate*z.probe[q]))edits.push_back({q,z.delayTo[q]});
  if(!edits.empty()){
   if(arm>=3){
    auto pool=valid;
    int i=0;
    for(auto& e:edits){
     swap(pool[i],pool[uniform_int_distribution<int>(i,pool.size()-1)(loc)]);
     e.q=pool[i++];if(e.d)e.d=next(e.q);
    }
   }
   for(auto e:edits)apply(e);
   writes[task]+=edits.size();last=seen[0]+seen[1];hist.push_back(move(edits));
  }
  return false;
 }
};
int main(int argc,char**argv){
 method=0;rate=.0625;int seed=atoi(argv[1]),rev=seed/2%2;bool dev=argc>2;
 for(int type:{0,5}){
  Net n(seed,N,16);wire(n,seed,type);
  if(!ports(n,seed,4)){cout<<"SKIP,"<<seed<<','<<type<<endl;continue;}
  setup(n);Sim base(n);base.tune(n,seed);Net original=n;
  int pat[2][2][8];mt19937 gen(seed+578654);
  for(int t=0;t<2;t++){
   auto a=n.pat[t][0],alt=pat[1][t];copy(a,a+8,pat[0][t]);copy(a,a+8,alt);
   do{shuffle(alt,alt+8,gen);}while(inner_product(a,a+8,alt,0)!=2);
  }
  auto input=[&](int j){for(int t=0;t<2;t++)copy(pat[j][t],pat[j][t]+8,n.pat[t][0]);};
  int y[]={rev,seed%2};
  auto check=[&](State& s){
   input(0);int a=s.z.check(y[0]);input(1);int b=s.z.check(y[1]);input(0);
   return to_string(a)+","+to_string(b);
  };
  string key=to_string(seed)+","+to_string(type)+","+to_string(rev)+",";
  vector<vector<Edit>> logs[5];int cap=INT_MAX;
  for(int arm=0;arm<(dev?1:5);arm++){
   n=original;State s(n,base,seed);bool done=false;
   for(int limit:{0,128,1024,4096}){
    while(!done&&s.seen[0]<limit){
     int row[2][4]={{0,1,2,3},{0,1,2,3}},idx[2]={};
     for(int j=0;j<2;j++)shuffle(row[j],row[j]+4,s.order[j]);
     int seq[]={0,0,0,0,1,1,1,1};shuffle(seq,seq+8,s.mix);done=true;
     for(int j:seq){input(j);done&=s.step(j,row[j][idx[j]++],y[j],arm);}
    }
    auto masks=check(s);assert(!done||masks=="15,15");
    cout<<key<<(dev?2:arm)<<','<<limit<<','<<masks<<','<<s.writes[0]<<','<<s.writes[1]<<','<<s.seen[0]<<','<<s.seen[1]<<','<<s.err<<','<<s.last;
    if(!dev)cout<<','<<s.delays;
    cout<<endl;
   }
   if(dev)continue;
   cap=min(cap,s.writes[0]+s.writes[1]);logs[arm]=move(s.hist);
   State resetW(n,base,seed);auto w=check(resetW);n=original;
   cout<<key<<arm<<",-2,"<<w<<','<<check(s)<<endl;
  }
  if(dev)continue;
  for(int arm=0;arm<5;arm++){
   n=original;State s(n,base,seed);int used=0;
   for(auto& batch:logs[arm]){
    if(used+int(batch.size())>cap)break;
    for(auto e:batch)s.apply(e);
    used+=batch.size();
   }
   cout<<key<<arm<<",-1,"<<check(s)<<','<<cap<<','<<used<<endl;
  }
 }
}
