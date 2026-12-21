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
 int quota[128]={};
 for(string arm:{"P","I","Q"}){
  mt19937 pick(seed+765000+type*17+rev),diag(seed+802000+type*17+rev);
  int debt=0,step=0,late=0;
  Learner z(n,base,22,F,seed);
  int protect[M]={},old[M]={};
  int A=0,B=0,aw=0,prev=0,ar=0;
  bitset<M> live;
  for(int p=0;p<2;p++){
   int bs=seed+p*100000;z.g.seed(bs+6666);
   string path;int err=0,w=0,back=0;
   for(int r:order(bs)){
    bool good=z.run(r)==((p?seed%2:rev)^(r/2)^(r%2));
    if(!good){err++;z.change(-1);}
    int before=w;vector<int> pool,take;
    for(int q:valid){
     int i=q/8,u=abs(z.weight(q));auto edge=n.e[i][q%8];
     if((!p||arm=="P")&&good&&protect[q]<3){
      int delta=(3-2*u)*n.sign[edge.j];
      for(int t=3+edge.d;t<25;t++)if(z.s.x[t-edge.d][edge.j]&&
       (z.s.v[t][i]+delta>=z.th[i])!=bool(z.s.x[t][i])){protect[q]++;break;}
     }
     if(!good&&z.probe[q]>0&&double(z.g())/4294967296.<-expm1(-rate*z.probe[q])){
      pool.push_back(q);
      if(protect[q])protect[q]--;
      else take.push_back(q);
     }
    }
    if(p){
     if(arm=="P"){
      quota[step]=take.size();
      if(take.size()&&take.size()<pool.size()){
       auto score=[&](const vector<int>&list){
        for(int q:list)z.flip(q);
        int b=z.check(seed%2);swapB();int a=z.check(rev);swapB();
        for(int q:list)z.flip(q);
        return a+16*b;
       };
       int orig=score({});assert(orig%16==prev);
       cout<<"D,"<<seed<<','<<type<<','<<rev<<','<<step<<','<<pool.size()<<','<<take.size()<<','<<orig<<','<<score(take);
       for(int j=0;j<4;j++){
        shuffle(pool.begin(),pool.end(),diag);
        cout<<','<<score(vector<int>(pool.begin(),pool.begin()+take.size()));
       }
       cout<<endl;
      }
     }else if(arm=="Q"){
      debt+=quota[step];shuffle(pool.begin(),pool.end(),pick);
      pool.resize(min(debt,int(pool.size())));take=pool;debt-=take.size();
      late+=debt>0;
     }
     step++;
    }
    for(int q:take){z.flip(q);w++;}
    if(p){
     if(w!=before){swapB();prev=z.check(rev);swapB();}
     path+="0123456789abcdef"[prev];
    }
   }
   if(!p){
    A=prev=z.check(rev);aw=w;ar=back;if(arm!="P")fill(protect,protect+M,0);
    for(int r=0;r<4;r++){z.run(r);for(int q:valid)if(z.active(q))live[q]=1;}
    for(int q:valid)old[q]=z.weight(q);
    swapB();B=z.check(seed%2);
   }else{
    int b=z.check(seed%2);swapB();assert(z.check(rev)==prev);
    int net=0,act=0;for(int q:valid)if(z.weight(q)!=old[q]){net++;act+=live[q];}
    cout<<seed<<','<<type<<','<<rev<<','<<arm<<','<<A<<','<<B<<','<<prev<<','<<b<<','<<err<<','<<w<<','<<net<<','<<act<<','<<aw<<','<<debt<<','<<late<<','<<path<<'\n';
   }
  }
 }
 }}}
