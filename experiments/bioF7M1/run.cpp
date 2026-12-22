#include "../bioE0/learner.h"
struct Train {
 Learner z;
 mt19937 ord,loc;
 int w=0,blocked=0,guard[M]={},seen=0;
 vector<int> pool;
 Train(Net&n,Sim&base,int seed):z(n,base,22,F,seed),ord(seed+2222),loc(seed+7000000),pool(valid){}
 void mark(){
  for(int q:valid)if(guard[q]<3){
   int i=q/8;auto edge=z.n.e[i][q%8];int delta=(3-2*abs(z.weight(q)))*z.n.sign[edge.j];
   for(int t=3+edge.d;t<25;t++)if(z.s.x[t-edge.d][edge.j]&&
    (z.s.v[t][i]+delta>=z.th[i])!=bool(z.s.x[t][i])){guard[q]++;break;}
  }
 }
 bool update(int r,int y,char arm){
  seen++;
  if(z.run(r)==(y^(r/2)^(r%2))){if(arm=='P')mark();return true;}
  z.change(-1);int count=0;
  for(int q:valid)if(z.probe[q]>0&&double(z.g())/4294967296.<-expm1(-rate*z.probe[q])){
   if(arm=='R'){count++;continue;}
   if(arm=='P'&&guard[q]){guard[q]--;blocked++;}
   else{z.flip(q);w++;}
  }
  for(int j=0;j<count;j++){uniform_int_distribution<int> pick(j,pool.size()-1);swap(pool[j],pool[pick(loc)]);z.flip(pool[j]);w++;}
  return false;
 }
};
int main(int argc,char**argv){
 method=0;rate=.0625;int seed=atoi(argv[1]);bool dev=argc>2;clock_t start=clock();
 for(int type:{0,5}){
  if(dev&&type)continue;
  Net n(seed,N,16);wire(n,seed,type);if(!ports(n,seed,4)){cout<<"SKIP,"<<seed<<','<<type<<endl;continue;}
  setup(n);Sim base(n);base.tune(n,seed);
  int alt[2][8];mt19937 gen(seed+578654);
  for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
  auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
  for(int rev:{0,1})for(char alg:{'I','R'}){
   if(dev&&alg=='R')continue;
   Train a(n,base,seed);bool stop=false;int mask=0;
   string key=to_string(seed)+","+to_string(type)+","+to_string(rev);
   for(int limit:{128,1024,4096}){
    while(!stop&&a.seen<limit){
     int o[]={0,1,2,3};shuffle(o,o+4,a.ord);stop=true;
     for(int r:o)stop&=a.update(r,rev,alg);
    }
    mask=a.z.check(rev);assert(!stop||mask==15);
    if(dev){cout<<seed<<','<<rev<<','<<mask<<','<<a.w<<endl;break;}
    cout<<"A,"<<key<<','<<alg<<','<<limit<<','<<mask<<','<<a.w<<','<<a.seen<<endl;
   }
   if(dev||alg=='R'||mask!=15)continue;
   for(int j=0;j<3;j++)for(int r=0;r<4;r++){assert(a.z.run(r)==(rev^(r/2)^(r%2)));a.mark();}
   swapB();
   for(char arm:{'I','P'}){
    Train b=a;b.w=b.seen=0;b.ord.seed(seed+102222);b.z.g.seed(seed+106666);
    int first=0;stop=false;
    for(int limit:{0,128,1024,4096}){
     while(!stop&&b.seen<limit){
      int o[]={0,1,2,3};shuffle(o,o+4,b.ord);stop=true;
      for(int r:o){
       int w=b.w;stop&=b.update(r,seed%2,arm);
       if(!first&&w!=b.w){swapB();if(b.z.check(rev)!=15)first=b.seen;swapB();}
      }
     }
     int mb=b.z.check(seed%2);swapB();int ma=b.z.check(rev);swapB();
     assert((first||ma==15)&&(!stop||mb==15));
     cout<<"B,"<<key<<','<<arm<<','<<limit<<','<<ma<<','<<mb<<','<<b.w<<','<<first<<','<<b.blocked<<','<<b.seen<<endl;
    }
   }
   swapB();
  }
 }
 assert(double(clock()-start)/CLOCKS_PER_SEC<900);
}
