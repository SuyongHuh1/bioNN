#include "learner.h"
void train(Learner& z,int label,int seed){
 z.g.seed(seed+6666);mt19937 ord(seed+2222);
 z.proposals=z.errors=0;fill(z.touched,z.touched+M,0);
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o){bool correct=z.run(a)==(label^(a/2)^(a%2));z.change(-1);z.propose(correct,method);}}
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);method=0;rate=.0625;
 ofstream f("probe"+to_string(id)+".csv");f<<"seed,type,rev,row,q,harm,fix,full,ctx,rnd,k\n";
 for(int seed=20600+id;seed<20664;seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 Learner ini(n,base,22,F,seed),b=ini;
 for(int rev:{0,1}){
 Learner a=ini;train(a,rev,seed);int A=a.check(rev),label=seed%2;
 mt19937 rng(seed*7+type+rev*200);
 for(int r=0;r<4;r++){
 swapB();int correct=a.run(r)==(label^(r/2)^(r%2));a.change(-1);swapB();
 if(correct||accumulate(a.probe,a.probe+M,0.)==0)continue;
 discrete_distribution<int> sample(a.probe,a.probe+M);
 Learner test=a;
 for(int j=0;j<24;j++){
 int q=sample(rng),count=0;
 for(auto e:n.e[q/8])count+=a.s.x[a.bestTime[q]+3-e.d][e.j];
 int k=count>=3;
 test.flip(q);int harm=(A&~test.check(rev))!=0;
 swapB();int fix=test.run(r)==(label^(r/2)^(r%2));swapB();test.flip(q);
 auto acc=[&](double h){return expm1(-rate*a.probe[q]/(1.+h*.9892280131939755))/expm1(-rate*a.probe[q]);};
 f<<seed<<','<<type<<','<<rev<<','<<r<<','<<q<<','<<harm<<','<<fix<<','<<acc(a.trace[q])<<','<<acc(a.bins[k][q])<<','<<.5*(acc(a.sham[0][q])+acc(a.sham[1][q]))<<','<<k<<'\n';
 }
 }
 }}}
