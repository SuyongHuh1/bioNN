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
 bool step(int task,int r,int target){
  seen[task]++;
  if(z.run(r)==(target^(r/2)^(r%2)))return true;
  z.change(-1);
  for(int q:valid)if(z.probe[q]>0&&double(proposal[task]())/4294967296.<-expm1(-rate*z.probe[q])){
   z.flip(q);writes[task]++;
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
   auto stage=[&](State &s,int task,string name){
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
     if(dev){
      if(name=="A"&&limit)cout<<"A,"<<key<<','<<limit<<','<<a<<','<<s.writes[0]<<endl;
      if(name=="AB")cout<<"B,"<<key<<','<<limit<<','<<a<<','<<b<<','<<s.writes[1]<<endl;
     }else cout<<key<<','<<name<<','<<limit<<','<<a<<','<<b<<','<<s.writes[0]<<','<<s.writes[1]<<','<<s.seen[0]<<','<<s.seen[1]<<endl;
    }
   };
   State a(n,base,seed);stage(a,0,"A");stage(a,1,"AB");
   if(dev)continue;
   State b(n,base,seed);stage(b,1,"B");stage(b,0,"BA");
   State x(n,base,seed);stage(x,2,"X");
  }
 }
 assert(double(clock()-start)/CLOCKS_PER_SEC<1500);
}
