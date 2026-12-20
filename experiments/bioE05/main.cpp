#include "learner.h"
void train(Learner& z,int label,int seed){
 z.g.seed(seed+6666);mt19937 ord(seed+2222);
 z.proposals=z.errors=0;fill(z.touched,z.touched+M,0);
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o)if(z.run(a)!=(label^(a/2)^(a%2)))z.change(0);}
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);method=0;rate=.0625;
 ofstream f("main"+to_string(id)+".csv"),p("rows"+to_string(id)+".csv"),d("pairs"+to_string(id)+".csv");
 f<<"seed,type,rev,init,A,AB,Bonly,Bscore,Bctrl,lost,core,repaired,random,allLost,undo,postB,readAB,readB,deltaAB,deltaB,readA\n";
 p<<"seed,type,rev,row,original,retained,unit,sync,lag\n";d<<"seed,type,rev,i,j,base,one,two,both\n";
 for(int seed=20000+id;seed<20128;seed+=8)for(int type:{0,5}){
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
 auto acc=[](int m){return 25*__builtin_popcount(m);};
 vector<int> lost,core;
 Learner undo=ab,all=ab,fix=ab;
 for(int q:valid)if(a.weight(q)!=ab.weight(q)){
 undo.flip(q);
 if(a.weight(q)==ini.weight(q))continue;
 lost.push_back(q);all.flip(q);
 a.flip(q);bool crit=A&&(A&~a.check(rev));a.flip(q);
 if(crit){core.push_back(q);fix.flip(q);}
 }
 assert(undo.check(rev)==A);
 int repaired=fix.check(rev);swapB();int postB=fix.check(seed%2);swapB();
 mt19937 rng(seed*53+type*2+rev);
 double random=0;
 for(int k=0;k<12;k++){
 shuffle(lost.begin(),lost.end(),rng);Learner z=ab;
 for(int j=0;j<(int)core.size();j++)z.flip(lost[j]);random+=acc(z.check(rev))/12.;
 }
 vector<pair<int,int>> pairs;
 for(int i:core)for(int j:core)if(i<j)pairs.push_back({i,j});
 shuffle(pairs.begin(),pairs.end(),rng);if(pairs.size()>16)pairs.resize(16);
 for(auto [i,j]:pairs){
 ab.flip(i);int one=ab.check(rev);ab.flip(j);int both=ab.check(rev);
 ab.flip(i);int two=ab.check(rev);ab.flip(j);
 d<<key<<i<<','<<j<<','<<AB<<','<<one<<','<<two<<','<<both<<'\n';
 }
 static int X[4][4][T+3][N];
 Learner* nets[]={&ini,&a,&ab,&b};
 for(int m=0;m<4;m++)for(int r=0;r<4;r++){nets[m]->run(r);memcpy(X[m][r],nets[m]->s.x,sizeof(X[m][r]));}
 int masks[2][4]={};
 for(int r=0;r<4;r++){
 int label=rev^(r/2)^(r%2);
 for(int diff=0;diff<2;diff++)for(int m=1;m<4;m++){
 int ds[2]={};
 for(int i:hid)for(int t=13;t<25;t++){
 int mu[2]={};
 for(int k=0;k<4;k++)mu[rev^(k/2)^(k%2)]+=X[1][k][t][i]-diff*X[0][k][t][i];
 for(int j=0;j<2;j++){int v=2*(X[m][r][t][i]-diff*X[0][r][t][i])-mu[j];ds[j]+=v*v;}
 }
 masks[diff][m]|=((ds[1]<ds[0])==label)<<r;
 }
 int inter[3]={},uni[3]={};
 auto add=[&](int k,int v,int w){inter[k]+=v&w;uni[k]+=v|w;};
 for(int i:hid)for(int t=13;t<25;t++){
 auto &x=X[1][r],&y=X[2][r];int u=x[t][i],v=y[t][i];add(0,u,v);
 if(!u&&!v)continue;
 for(auto e:n.e[i])if(n.in[e.j]<0&&n.out[e.j]<0){
 add(1,u*x[t][e.j],v*y[t][e.j]);
 if(t-e.d>=13)add(2,u*x[t-e.d][e.j],v*y[t-e.d][e.j]);
 }}
 p<<key<<r<<','<<((A>>r)&1)<<','<<((AB>>r)&1);
 for(int k=0;k<3;k++)p<<','<<setprecision(12)<<(uni[k]?double(inter[k])/uni[k]:1.);
 p<<'\n';
 }
 f<<key<<ini.check(rev)<<','<<A<<','<<AB<<','<<B<<','<<bs<<','<<bc<<','<<lost.size()<<','<<core.size()<<','<<repaired<<','<<setprecision(12)<<random<<','<<all.check(rev)<<','<<undo.check(rev)<<','<<postB<<','<<masks[0][2]<<','<<masks[0][3]<<','<<masks[1][2]<<','<<masks[1][3]<<','<<masks[0][1]<<'\n';
 }}}
