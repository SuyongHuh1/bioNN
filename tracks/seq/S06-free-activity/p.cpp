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

typedef bitset<N> V;
int main(int c,char**v){method=0;rate=.0625;int seed=atoi(v[1]);
 for(int type:{0,5}){Net n(seed,N,16);wire(n,seed,type);if(!ports(n,seed,4))continue;setup(n);Sim base(n);base.tune(n,seed);
  int P[2][2][8];mt19937 gen(seed+578654);
  for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,P[0][t]);copy(a,a+8,P[1][t]);do{shuffle(P[1][t],P[1][t]+8,gen);}while(inner_product(a,a+8,P[1][t],0)!=2);}
  auto in=[&](int j){for(int t=0;t<2;t++)copy(P[j][t],P[j][t]+8,n.pat[t][0]);};
  auto temps=[&](Learner&z,int j){vector<V>T;in(j);for(int r=0;r<4;r++){z.run(r);for(int t=10;t<22;t++){V b;for(int i=0;i<N;i++)b[i]=z.s.x[t+3][i];if(b.any())T.push_back(b);}}in(0);return T;};
  // usage rule: receiver fired -> lines that delivered drift to 2, silent lines drift to 1
  auto use=[&](Learner&z,const vector<V>&h,const V&y,double p,mt19937&g){for(int i=0;i<N;i++)if(okcell[i]&&y[i])for(int k=0;k<8;k++)if(g()<p*4294967296.){auto e=n.e[i][k];bool on=h[h.size()-e.d][e.j];int&w=z.s.w[i][k];w=n.sign[e.j]*(on?2:1);}};
  struct Out{double alive,sa,sb,act;};
  auto flow=[&](Learner&z,int ticks,double p,mt19937&g){auto A=temps(z,0),B=temps(z,1);Out o{0,0,0,0};int m=0;vector<V>h;int since=0,kicks=0;
   auto kick=[&]{h.clear();for(int q=0;q<3;q++){V b;for(int i=0;i<N;i++)b[i]=g()%100<15;h.push_back(b);}since=0;kicks++;};kick();
   for(int t=0;t<ticks;t++){V y;for(int i=0;i<N;i++){int s=0;for(int k=0;k<8;k++){auto e=n.e[i][k];if(h[h.size()-e.d][e.j])s+=z.s.w[i][k];}y[i]=s>=z.s.th[i];}
    if(p>0)use(z,h,y,p,g);h.push_back(y);if(h.size()>8)h.erase(h.begin());since++;
    if(since>20){bool dead=y.none();o.alive+=!dead;m++;o.act+=y.count()/double(N);if(!dead){auto f=[&](vector<V>&T){double b=0;for(auto&x:T){double u=(x|y).count();b=max(b,(x&y).count()/u);}return b;};o.sa+=f(A);o.sb+=f(B);}}
    if(since>=100)kick();}
   double l=max(1.,o.alive);return Out{o.alive/m,o.sa/l,o.sb/l,o.act/m};};
  for(int rev:{0,1}){in(0);Train a(n,base,seed);Train pre=a;bool stop=false;
   while(!stop&&a.seen<4096){int o[]={0,1,2,3};shuffle(o,o+4,a.ord);stop=true;for(int r:o)stop&=a.update(r,rev,'I');}
   if(a.z.check(rev)!=15)continue;string key=to_string(seed)+","+to_string(type)+","+to_string(rev);
   mt19937 g(seed+1),g2(seed+1);auto o0=flow(pre.z,2000,0,g),o1=flow(a.z,2000,0,g2);
   cout<<"S,"<<key<<','<<o0.alive<<','<<o0.sa<<','<<o0.sb<<','<<o0.act<<','<<o1.alive<<','<<o1.sa<<','<<o1.sb<<','<<o1.act<<endl;
   for(double p:{0.0003,0.003,0.03})for(int m:{0,1}){Train b=a;mt19937 q(seed+9);cout<<"U,"<<key<<','<<p<<','<<m;
     for(int st=0;st<3;st++){int pres=st==0?32:st==1?224:768;
      if(m==0){for(int e=0;e<pres;e++){int r=q()%4;b.z.run(r);vector<V>h;for(int t=0;t<25;t++){V x;for(int i=0;i<N;i++)x[i]=b.z.s.x[t][i];if(t>=3)use(b.z,h,x,p,q);h.push_back(x);}}}
      else flow(b.z,pres*22,p,q);
      cout<<','<<b.z.check(rev);}
     mt19937 g3(seed+1);auto o=flow(b.z,2000,0,g3);cout<<','<<o.alive<<','<<o.sa<<','<<o.sb<<','<<o.act<<endl;}
  } } }
