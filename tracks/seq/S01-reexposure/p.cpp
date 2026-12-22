
#include "learner.h"
struct Tr{Learner z;mt19937 ord;int w=0,seen=0;
 Tr(Net&n,Sim&b,int s):z(n,b,22,F,s),ord(s+2222){}
 bool upd(int r,bool target){ if(z.run(r)==target)return true; z.change(-1);
  for(int q:valid)if(z.probe[q]>0&&double(z.g())/4294967296.<-expm1(-rate*z.probe[q])){z.flip(q);w++;} return false;}
};
bool tgt(int y,int r){return y^(r/2)^(r%2);}
int main(int c,char**v){method=0;rate=.0625;int seed=atoi(v[1]);
 for(int type:{0,5}){Net n(seed,N,16);wire(n,seed,type);if(!ports(n,seed,4))continue;setup(n);Sim base(n);base.tune(n,seed);
  int P[2][2][8];mt19937 gen(seed+578654);
  for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,P[0][t]);copy(a,a+8,P[1][t]);do{shuffle(P[1][t],P[1][t]+8,gen);}while(inner_product(a,a+8,P[1][t],0)!=2);}
  auto in=[&](int j){for(int t=0;t<2;t++)copy(P[j][t],P[j][t]+8,n.pat[t][0]);};
  for(int rev:{0,1}){ in(0);Tr a(n,base,seed);bool stop=false;
   while(!stop&&a.seen<4096){int o[]={0,1,2,3};shuffle(o,o+4,a.ord);stop=true;for(int r:o){a.seen++;stop&=a.upd(r,tgt(rev,r));}}
   if(a.z.check(rev)!=15){cout<<"F,"<<seed<<','<<type<<','<<rev<<endl;continue;}
   int yb=seed%2; in(1);int b0=a.z.check(yb);in(0);
   // arm: external A replay every k B presentations (0 none); noise: per-B count; teacher 1=copy after A,2=copy before A
   struct Arm{const char*nm;int ext,noise,teach;};
   for(Arm m:{Arm{"I",0,0,0},{"E1",1,0,0},{"E4",4,0,0},{"E16",16,0,0},{"E64",64,0,0},{"C1",0,1,1},{"C4",0,4,1},{"K1",0,1,2},{"K4",0,4,2}}){
    Tr b=a;b.w=0;b.ord.seed(seed+102222);b.z.g.seed(seed+106666);mt19937 nz(seed+555);
    Sim teach=m.teach==2?base:a.z.s;Learner tl(n,teach,22,F,seed);
    int cnt=0,ma=15,mb=b0,both=0,ep=0,nA=0,nB=0,firstLoss=0,nev=0,dis=0;long tail=0,tA=0,tB=0;
    for(ep=1;ep<=1024;ep++){int o[]={0,1,2,3};shuffle(o,o+4,b.ord);int w0=b.w;
     for(int r:o){cnt++;in(1);b.upd(r,tgt(yb,r));
      if(m.ext&&cnt%m.ext==0){in(0);int q=nz()%4;b.upd(q,tgt(rev,q));}
      for(int h=0;h<m.noise;h++){for(int t=0;t<2;t++){auto p=n.pat[t][0];for(int i=0;i<8;i++)p[i]=i%2;shuffle(p,p+8,nz);}int q=nz()%4;bool y=tl.run(q);nev++;dis+=!b.upd(q,y);}
     }
     if(b.w!=w0){in(0);ma=b.z.check(rev);in(1);mb=b.z.check(yb);}
     if(ma!=15&&!firstLoss)firstLoss=ep;
     if(ep>768){tail+=ma==15&&mb==15;tA+=__builtin_popcount(ma);tB+=__builtin_popcount(mb);}
     if(ma==15&&mb==15)both++;
    }
    cout<<"R,"<<seed<<','<<type<<','<<rev<<','<<m.nm<<','<<b0<<','<<ma<<','<<mb<<','<<firstLoss<<','<<both<<','<<tail<<','<<tA<<','<<tB<<','<<b.w<<','<<nev<<','<<dis<<endl;
   } } } }
