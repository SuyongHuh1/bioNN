#include "learner.h"
void train(Learner& z,int label,int seed){
 z.g.seed(seed+6666);mt19937 ord(seed+2222);
 z.proposals=z.errors=0;fill(z.touched,z.touched+M,0);
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o){bool correct=z.run(a)==(label^(a/2)^(a%2));z.change(-1);z.propose(correct,method);}}
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);method=0;rate=.0625;
 ofstream f("main"+to_string(id)+".csv"),p("probe"+to_string(id)+".csv");
 f<<"seed,type,rev,mode,init,A,B0,AB,B,errA,edA,errB,edB,zeroAB,remain,n\n";
 p<<"seed,type,rev,row,q,history,bscore,harm,nlost,fix\n";
 for(int seed=20200+id;seed<20328;seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 Learner ini(n,base,22,F,seed),b=ini;
 for(int rev:{0,1}){
 method=0; Learner a=ini;train(a,rev,seed);int A=a.check(rev),label=seed%2;
 string key=to_string(seed)+","+to_string(type)+","+to_string(rev)+",";
 swapB();int B0=a.check(label);swapB();
 mt19937 rng(seed*7+type+rev*200);
 for(int r=0;r<4;r++)if(!(B0>>r&1)){
 swapB();a.run(r);a.change(-1);swapB();
 discrete_distribution<int> sample(a.probe,a.probe+M);
 if(accumulate(a.probe,a.probe+M,0.)==0)continue;
 Learner test=a;
 for(int j=0;j<24;j++){
 int q=sample(rng);test.flip(q);int lost=__builtin_popcount(A&~test.check(rev));
 swapB();int fix=test.run(r)==(label^(r/2)^(r%2));swapB();test.flip(q);
 p<<key<<r<<','<<q<<','<<setprecision(12)<<a.trace[q]<<','<<a.probe[q]<<','<<(lost>0)<<','<<lost<<','<<fix<<'\n';
 }}
 for(method=0;method<5;method++){
 Learner z=a;swapB();train(z,label,seed+100000);int B=z.check(label);swapB();int AB=z.check(rev);
 int rem=0,num=0;
 for(int q:valid)if(a.weight(q)!=ini.weight(q)){num++;rem+=z.weight(q)==a.weight(q);}
 f<<key<<method<<','<<ini.check(rev)<<','<<A<<','<<B0<<','<<AB<<','<<B<<','<<a.errors<<','<<a.proposals<<','<<z.errors<<','<<z.proposals<<','<<z.zero<<','<<rem<<','<<num<<'\n';
 }
 }}}
