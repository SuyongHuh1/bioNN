#include "learner.h"
void region(Net& n,int L){
 valid.clear();
 for(int i=0;i<N;i++){
 int d=distOut[i];
 okcell[i]=n.in[i]<0&&d<999&&(L==0?d>=3:L==1?d==1||d==2:L==2?d>=1:true);
 if(okcell[i])for(int k=0;k<8;k++)valid.push_back(8*i+k);
 }}
int main(int argc,char**argv){
 cout<<setprecision(15);

 int seed=atoi(argv[1]);method=0;rate=.0625;
 for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 auto order=[](int s){vector<int> v;mt19937 g(s+2222);
 for(int j=0;j<32;j++){int o[]={0,1,2,3};shuffle(o,o+4,g);v.insert(v.end(),o,o+4);}return v;};
 for(int rev:{0,1}){
 region(n,0);Learner a(n,base,22,F,seed);
 for(int r:order(seed)){bool good=a.run(r)==(rev^(r/2)^(r%2));if(!good){a.change(-1);a.propose(false,0);}}
 int A=a.check(rev),bs=seed+100000;bool elig=__builtin_popcount(A)>=3;
 bitset<M> live;
 for(int r=0;r<4;r++){a.run(r);for(int q:valid)if(a.active(q))live[q]=1;}
 swapB();int B=a.check(seed%2);
 for(char arm:string("K")){
 Learner z=a;z.g.seed(bs+6666);
 int prev=A,err=0,w=0,keep=0,expire=0,opp=0,act=0;
 string path;
 struct Event{int q,w,arr=0,f=0,stop=0;};
 vector<Event> events[129];int step=0,correct[129]={};
 mt19937 diag(seed*101+type*5+rev);
 cout<<"H,"<<seed<<','<<type<<','<<rev<<endl;
 for(int r:order(bs)){
 bool good=z.run(r)==((seed%2)^(r/2)^(r%2));
#include "observe.inc"
 vector<int> add;
 if(!good){
 err++;z.change(-1);
 for(int q:valid)if(z.probe[q]>0&&double(z.g())/4294967296.<-expm1(-rate*z.probe[q])){
 assert(!z.age[q]);z.flip(q);w++;
 if(arm=='I')keep++;else add.push_back(q);
 }}
 int j=0;
 for(int q:z.pending){
 bool on=good&&z.active(q);opp+=good;act+=on;
 if((arm=='K'&&on)||(arm=='C'&&good)){keep++;z.age[q]=0;}
 else if(!--z.age[q]){expire++;z.flip(q);}
 else z.pending[j++]=q;
 }
 z.pending.resize(j);
 for(int q:add){events[step].push_back({q,z.weight(q)});z.age[q]=4;z.pending.push_back(q);}
 swapB();prev=z.check(rev);swapB();
 path+="0123456789abcdef"[prev];
 }
 int bfast=z.check(seed%2);
 for(int q:z.pending)z.flip(q);
 int b=z.check(seed%2);swapB();int af=z.check(rev);swapB();
 int net=0,active=0;
 for(int q:valid)if(a.weight(q)!=z.weight(q)){net++;active+=live[q];}
 assert(keep+expire+z.pending.size()==w);
 assert(arm!='X'||(!net&&af==A&&b==B));
 for(int j=1;j<=128;j++)if(events[j].size()){
  cout<<"W,"<<j;
  for(auto o:events[j])cout<<','<<o.q<<','<<o.w<<','<<o.arr<<','<<o.f<<','<<o.stop;
  cout<<endl;
 }
 cout<<"S,"<<seed<<','<<type<<','<<rev<<','<<arm<<','<<A<<','<<B<<','<<prev<<','<<bfast<<','<<af<<','<<b<<','<<err<<','<<w<<','<<keep<<','<<expire<<','<<z.pending.size()<<','<<opp<<','<<act<<','<<net<<','<<active<<','<<path<<'\n';
 }
 swapB();
 }}
}
