#include "learner.h"
void region(Net& n,int L){
 valid.clear();
 for(int i=0;i<N;i++){
 int d=distOut[i];
 okcell[i]=n.in[i]<0&&d<999&&(L==0?d>=3:L==1?d==1||d==2:L==2?d>=1:true);
 if(okcell[i])for(int k=0;k<8;k++)valid.push_back(8*i+k);
 }}
int main(int argc,char**argv){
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
 int A=a.check(rev);swapB();int B=a.check(seed%2);swapB();
 string id=to_string(seed)+","+to_string(N)+","+to_string(type)+","+to_string(rev);
 static int ref[8][22][N];int live[M]={},old[M];
 for(int q=0;q<M;q++)old[q]=a.weight(q);
 for(int j=0;j<8;j++){
 if(j==4)swapB();a.run(j%4);
 for(int t=0;t<22;t++)copy_n(a.s.x[t+3],N,ref[j][t]);
 if(j<4)for(int q=0;q<M;q++)if(a.active(q))live[q]|=1<<j;
 }
 // B is selected between interventions. Only the tested coefficient is written.
 map<int,string> cache;
 auto measure=[&](int q){
 if(cache.count(q))return cache.at(q);
 int& w=a.weight(q);assert(w==old[q]);w=3*n.sign[a.source(q)]-w;
 assert(w!=old[q]&&abs(w)<=2&&abs(w)>=1);
 int after[2]={},output[2]={};bitset<N> diff[2];
 swapB();
 for(int j=0;j<8;j++){
 if(j==4)swapB();int p=j/4,r=j%4;
 int ok=a.run(r)==((p?seed%2:rev)^(r/2)^(r%2));after[p]|=ok<<r;
 for(int t=0;t<22;t++){
 auto x=a.s.x[t+3];auto y=ref[j][t];
 for(int i=0;i<N;i++)if(x[i]!=y[i]){
 assert(p||(live[q]>>r&1));diff[p][i]=1;
 if(t>=14&&n.out[i]>=0)output[p]++;}
 }}
 w=old[q];
 if(!output[0])assert(after[0]==A);
 if(!output[1])assert(after[1]==B);
 ostringstream res;
 res<<q<<','<<live[q]<<','<<after[0]<<','<<after[1]<<','<<diff[0].count()<<','<<diff[1].count()<<','<<output[0]<<','<<output[1];
 return cache[q]=res.str();};
 for(int r=0;r<4;r++){
 region(n,2);a.run(r);a.change(-1);
 vector<int> qs[2];vector<double> cum[2];double mass[2]={};
 for(int q:valid)if(a.probe[q]>0){
 int k=distOut[q/8]<3;qs[k].push_back(q);mass[k]+=a.probe[q];cum[k].push_back(mass[k]);}
 cout<<"S,"<<id<<','<<r<<','<<A<<','<<B<<','<<a.proposals<<','<<qs[0].size()<<','<<qs[1].size()<<'\n';
 if((B>>r&1)||!mass[0]||!mass[1])continue;
 for(int k=0;k<2;k++){
 mt19937 rng(3000000+seed*32+(type==5)*16+rev*8+r*2+k);
 for(int j=0;j<32;j++){
 double u=mass[k]*((rng()+.5)/4294967296.);
 int idx=upper_bound(cum[k].begin(),cum[k].end(),u)-cum[k].begin();
 int q=qs[k].at(idx);
 string result=measure(q);
 cout<<"D,"<<id<<','<<r<<','<<k<<','<<j<<','<<result<<'\n';
 }}}
 for(int q=0;q<M;q++)assert(a.weight(q)==old[q]);
 assert(a.check(seed%2)==B);swapB();assert(a.check(rev)==A);
 }}}
