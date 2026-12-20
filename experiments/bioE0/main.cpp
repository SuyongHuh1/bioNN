#include "learner.h"
void train(Learner& z,int label,int seed){
 z.g.seed(seed+6666);mt19937 ord(seed+2222);
 z.proposals=z.errors=0;fill(z.touched,z.touched+M,0);
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o)if(z.run(a)!=(label^(a/2)^(a%2)))z.change(0);}
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);method=0;rate=.0625;
 ofstream f("main"+to_string(id)+".csv"),p("cue"+to_string(id)+".csv"),d("dist"+to_string(id)+".csv");
 f<<"seed,type,rev,init,A,AB,Bonly,Bscore,Bctrl,n,remain,untouched,bychance,core,coreLeft,otherLeft,reset,errFirst,errAgain,errCtrl,finAgain,finCtrl,editFirst,editAgain,editCtrl\n";
 p<<"seed,type,rev,ctrl,pct,same,other,random\n";
 d<<"seed,type,rev,dist,bits,match,ctrl\n";
 for(int seed=19800+id;seed<19896;seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 Learner ini(n,base,22,F,seed),b=ini;
 swapB();train(b,seed%2,seed+100000);int bc=b.check(seed%2);swapB();
 vector<int> hid;
 for(int i=0;i<N;i++)if(n.in[i]<0&&n.out[i]<0)hid.push_back(i);
 shuffle(hid.begin(),hid.end(),gen);auto perm=hid;shuffle(perm.begin(),perm.end(),gen);
 for(int rev:{0,1}){
 Learner a=ini;train(a,rev,seed);int A=a.check(rev);
 Learner ab=a;swapB();train(ab,seed%2,seed+100000);int bs=ab.check(seed%2);swapB();
 int AB=ab.check(rev),B=b.check(rev);
 string key=to_string(seed)+","+to_string(type)+","+to_string(rev)+",";
 int total=0,remain=0,by=0,stay=0,core=0,left=0;
 Learner reset=ab;
 for(int q:valid)if(a.weight(q)!=ini.weight(q)){
 total++;bool same=ab.weight(q)==a.weight(q);remain+=same;stay+=!ab.touched[q];by+=b.weight(q)==a.weight(q);
 if(same)reset.flip(q);
 a.flip(q);bool critical=A&&(A&~a.check(rev));a.flip(q);core+=critical;left+=same&&critical;}
 assert(stay<=remain&&remain<=total);
 static int trace[4][T+3][N];
 int bits[5]={},ok[5]={},ctrl[5]={};
 for(int r=0;r<4;r++){
 a.run(r);ini.run(r);ab.run(r);b.run(r);
 memcpy(trace[r],a.s.x,sizeof(trace[r]));
 for(int i:hid)if(distOut[i]<999)for(int t=3;t<25;t++)if(a.s.x[t][i]!=ini.s.x[t][i]){
 int k=min(4,distOut[i]);bits[k]++;ok[k]+=a.s.x[t][i]==ab.s.x[t][i];ctrl[k]+=a.s.x[t][i]==b.s.x[t][i];}}
 for(int k=1;k<=4;k++)d<<key<<k<<','<<bits[k]<<','<<ok[k]<<','<<ctrl[k]<<'\n';
 for(int c=0;c<2;c++){
 Learner z=c?b:ab;fill(z.s.rankN,z.s.rankN+N,N);iota(z.s.perm,z.s.perm+N,0);
 for(int j=0;j<(int)hid.size();j++)z.s.rankN[hid[j]]=j;
 for(int pct:{5,10,20,40}){
 z.s.limit=lround(hid.size()*pct/100.);p<<key<<c<<','<<pct;
 for(int kind=0;kind<3;kind++){
 int mask=0;for(int j=0;j<(int)hid.size();j++)z.s.perm[hid[j]]=kind==2?perm[j]:hid[j];
 for(int r=0;r<4;r++){z.s.templ=trace[r^(kind==1)];mask|=(z.run(r)==(rev^(r/2)^(r%2)))<<r;}
 p<<','<<mask;}p<<'\n';}}
 Learner again=ab,first=b;train(again,rev,seed);train(first,rev,seed);
 f<<key<<ini.check(rev)<<','<<A<<','<<AB<<','<<B<<','<<bs<<','<<bc<<','<<total<<','<<remain<<','<<stay<<','<<by<<','<<core<<','<<left<<','<<remain-left<<','<<reset.check(rev)<<','<<a.errors<<','<<again.errors<<','<<first.errors<<','<<again.check(rev)<<','<<first.check(rev)<<','<<a.proposals<<','<<again.proposals<<','<<first.proposals<<'\n';
 }}}
