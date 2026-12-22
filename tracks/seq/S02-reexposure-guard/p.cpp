#include "learner.h"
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

bool tgt(int y,int r){return y^(r/2)^(r%2);}
int main(int c,char**v){method=0;rate=.0625;int seed=atoi(v[1]);
 for(int type:{0,5}){Net n(seed,N,16);wire(n,seed,type);if(!ports(n,seed,4))continue;setup(n);Sim base(n);base.tune(n,seed);
  int P[2][2][8];mt19937 gen(seed+578654);
  for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,P[0][t]);copy(a,a+8,P[1][t]);do{shuffle(P[1][t],P[1][t]+8,gen);}while(inner_product(a,a+8,P[1][t],0)!=2);}
  auto in=[&](int j){for(int t=0;t<2;t++)copy(P[j][t],P[j][t]+8,n.pat[t][0]);};
  for(int rev:{0,1}){in(0);Train a(n,base,seed);bool stop=false;
   while(!stop&&a.seen<4096){int o[]={0,1,2,3};shuffle(o,o+4,a.ord);stop=true;for(int r:o)stop&=a.update(r,rev,'I');}
   if(a.z.check(rev)!=15){cout<<"F,"<<seed<<','<<type<<','<<rev<<endl;continue;}
   for(int j=0;j<3;j++)for(int r=0;r<4;r++){a.z.run(r);a.mark();}
   int yb=seed%2;in(1);int b0=a.z.check(yb);
   for(int ext:{0,16,64})for(char arm:{'I','P'}){
    Train b=a;b.w=b.seen=b.blocked=0;b.ord.seed(seed+102222);b.z.g.seed(seed+106666);mt19937 nz(seed+555);
    int cnt=0,ma=15,mb=b0,first=0,ep;int m128a=0,m128b=0;
    for(ep=1;ep<=1024;ep++){int o[]={0,1,2,3};shuffle(o,o+4,b.ord);int w0=b.w;bool allB=true;
     for(int r:o){cnt++;in(1);allB&=b.update(r,yb,arm);
      if(ext&&cnt%ext==0){in(0);b.update(nz()%4,rev,arm);}}
     if(b.w!=w0){in(0);ma=b.z.check(rev);in(1);mb=b.z.check(yb);}
     if(ma!=15&&!first)first=ep;
     if(ep==32)m128a=ma,m128b=mb;
     if(mb==15&&(ma==15||!ext))break;
    }
    if(ep<=32)m128a=ma,m128b=mb;
    cout<<"R,"<<seed<<','<<type<<','<<rev<<','<<arm<<ext<<','<<b0<<','<<ma<<','<<mb<<','<<first<<','<<m128a<<','<<m128b<<','<<b.w<<','<<ep<<endl;
   } } } }
