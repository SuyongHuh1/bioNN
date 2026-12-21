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
 region(n,0);
 for(string arm:{"I","H","P","M","C","MC"}){
  bool meta=arm.find("M")!=string::npos,slow=arm.find("C")!=string::npos;
  Learner z(n,base,22,F,seed);
  int protect[M]={},old[M]={}; double m[M]={},ref[M]={};
  for(int q:valid)ref[q]=abs(z.weight(q));
  mt19937 prob(seed+918244),restore(seed+915415);
  int A=0,B=0,aw=0,prev=0,ar=0;
  bitset<M> live;
  for(int p=0;p<2;p++){
   int bs=seed+p*100000;z.g.seed(bs+6666);
   string path;int err=0,w=0,back=0;
   for(int r:order(bs)){
    bool good=z.run(r)==((p?seed%2:rev)^(r/2)^(r%2));
    if(!good){err++;z.change(-1);}
    bitset<N> fired;
    if(meta||slow)for(int i=0;i<N;i++)for(int t=3;t<25;t++)if(z.s.x[t][i]){fired.set(i);break;}
    int before=w;
    for(int q:valid){
     int i=q/8,u=abs(z.weight(q));auto edge=n.e[i][q%8];
     double factor=meta?exp(-m[q]*u):1.;
     if(arm=="P"&&good&&protect[q]<3){
      int delta=(3-2*u)*n.sign[edge.j];
      for(int t=3+edge.d;t<25;t++)if(z.s.x[t-edge.d][edge.j]&&
       (z.s.v[t][i]+delta>=z.th[i])!=bool(z.s.x[t][i])){protect[q]++;break;}
     }
     bool edit=false;
     if(!good&&z.probe[q]>0&&double(z.g())/4294967296.<-expm1(-rate*z.probe[q])*(arm=="H"?.5:1.)){
      if(protect[q])protect[q]--;
      else if(!meta||double(prob())/4294967296.<factor)edit=true;
     }
     if(slow){
      if(!edit&&fired[i]&&double(restore())/4294967296.<.05*abs(ref[q]-u)*factor){edit=true;back++;}
      ref[q]+=(u-ref[q])/64.;
     }
     if(meta&&m[q]<2&&fired[i]&&z.active(q))m[q]+=1./32;
     if(edit){z.flip(q);w++;}
    }
    if(p){
     if(w!=before){swapB();prev=z.check(rev);swapB();}
     path+="0123456789abcdef"[prev];
    }
   }
   if(!p){
    A=prev=z.check(rev);aw=w;ar=back;
    for(int r=0;r<4;r++){z.run(r);for(int q:valid)if(z.active(q))live[q]=1;}
    for(int q:valid)old[q]=z.weight(q);
    swapB();B=z.check(seed%2);
   }else{
    int b=z.check(seed%2);swapB();assert(z.check(rev)==prev);
    int net=0,act=0;for(int q:valid)if(z.weight(q)!=old[q]){net++;act+=live[q];}
    cout<<seed<<','<<type<<','<<rev<<','<<arm<<','<<A<<','<<B<<','<<prev<<','<<b<<','<<err<<','<<w<<','<<net<<','<<act<<','<<aw<<','<<ar<<','<<back<<','<<path<<'\n';
   }
  }
 }
 }}}
