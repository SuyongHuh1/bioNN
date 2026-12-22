#include <climits>
#include "../bioE0/learner.h"
struct State {
 Learner z;
 mt19937 order[2],proposal[2],mix;
 int writes[2]={},seen[2]={};
 State(Net&n,Sim&base,int seed):z(n,base,22,F,seed),mix(seed+13000000){
  for(int j=0;j<2;j++){
   order[j].seed(seed+100000*j+2222);
   proposal[j].seed(seed+100000*j+6666);
  }
 }
 int arm=2,err=0,last=0;
 mt19937 loc;
 vector<vector<int>> hist;
 bool step(int task,int r,int target){
  seen[task]++;
  if(z.run(r)==(target^(r/2)^(r%2)))return true;
  err++;vector<int> edits;
  z.change(-1);
  for(int q:valid)if(z.probe[q]>0&&double(proposal[task]())/4294967296.<-expm1(-rate*z.probe[q])){
   edits.push_back(q);
  }
  if(!edits.empty()){
   if(arm<2){
    vector<int> chosen;
    uniform_int_distribution<int> pick(0,valid.size()-1);
    while(chosen.size()<edits.size()){
     int q=valid[pick(loc)];
     if((!arm||z.active(q))&&find(chosen.begin(),chosen.end(),q)==chosen.end())chosen.push_back(q);
    }
    edits.swap(chosen);
   }
   for(int q:edits){z.flip(q);writes[task]++;}
   last=seen[0]+seen[1];hist.push_back(move(edits));
  }
  return false;
 }
};
int main(int argc,char**argv){
 method=0;rate=.0625;int seed=atoi(argv[1]);bool dev=argc>2;clock_t start=clock();
 for(int type:{0,5}){
  Net n(seed,N,16);wire(n,seed,type);
  if(!ports(n,seed,4)){cout<<"SKIP,"<<seed<<','<<type<<endl;continue;}
  setup(n);Sim base(n);base.tune(n,seed);
  int pat[2][2][8];mt19937 gen(seed+578654);
  for(int t=0;t<2;t++){
   auto a=n.pat[t][0],alt=pat[1][t];copy(a,a+8,pat[0][t]);copy(a,a+8,alt);
   do{shuffle(alt,alt+8,gen);}while(inner_product(a,a+8,alt,0)!=2);
  }
  auto input=[&](int j){for(int t=0;t<2;t++)copy(pat[j][t],pat[j][t]+8,n.pat[t][0]);};
  for(int rev:{0,1}){
   int y[]={rev,seed%2};
   string key=to_string(seed)+","+to_string(type)+","+to_string(rev);
   vector<vector<int>> log[3];int W=INT_MAX;
   for(int arm=2;arm<3;arm++){
    State s(n,base,seed);s.arm=arm;s.loc.seed(seed+16000000);
    int task=2;string name=dev?"X":to_string(arm);
    bool done=false;
    for(int limit:{0,128,1024,4096}){
     while(!done&&s.seen[task==2?0:task]<limit){
      int row[2][4]={{0,1,2,3},{0,1,2,3}},idx[2]={};
      for(int j=0;j<2;j++)if(task==2||task==j)shuffle(row[j],row[j]+4,s.order[j]);
      int seq[]={0,0,0,0,1,1,1,1};
      if(task==2)shuffle(seq,seq+8,s.mix);
      done=true;
      for(int h=0;h<(task==2?8:4);h++){
       int j=task==2?seq[h]:task;int r=row[j][idx[j]++];
       input(j);done&=s.step(j,r,y[j]);
      }
      assert((task==1||idx[0]==4)&&(task==0||idx[1]==4));
     }
     input(0);int a=s.z.check(y[0]);input(1);int b=s.z.check(y[1]);input(0);
     if(done)assert((task==1||a==15)&&(task==0||b==15));
     cout<<key<<','<<name<<','<<limit<<','<<a<<','<<b<<','<<s.writes[0]<<','<<s.writes[1]<<','<<s.seen[0]<<','<<s.seen[1];
     if(!dev)cout<<','<<s.err<<','<<s.last;
     if(limit==0||limit==4096){
      ofstream dump("raw/"+to_string(seed)+".bin",ios::binary|ios::app);
      for(int j=0;j<2;j++){
       input(j);
       for(int r=0;r<4;r++){
        s.z.run(r);
        for(int i=0;i<N;i++)if(okcell[i]){
         auto mask=[&](int src,int d){
          unsigned char v=0;
          for(int t=14;t<22;t++)v|=s.z.s.x[t+3-d][src]<<(t-14);
          dump.put(v);
         };
         mask(i,0);
         for(auto e:n.e[i])mask(e.j,e.d);
        }
       }
      }
      input(0);dump.flush();assert(dump);
     }
     cout<<endl;
    }
    W=min(W,s.writes[0]+s.writes[1]);log[arm]=move(s.hist);
   }
  }
 }
}
