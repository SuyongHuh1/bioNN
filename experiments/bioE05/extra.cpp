#include "learner.h"
void train(Learner& z,int label,int seed){
 z.g.seed(seed+6666);mt19937 ord(seed+2222);
 z.proposals=z.errors=0;fill(z.touched,z.touched+M,0);
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o)if(z.run(a)!=(label^(a/2)^(a%2)))z.change(0);}
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);method=0;rate=.0625;
 ofstream f("extra"+to_string(id)+".csv");f<<"seed,type,rev,orig,invert,old,oldInv,normal,normalInv,bscore\n";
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
 Learner inv=ini;train(inv,1-rev,seed);swapB();train(inv,seed%2,seed+100000);swapB();
 static int X[4][4][T+3][N];
 Learner* nets[]={&ini,&a,&ab,&inv};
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
 }
 f<<seed<<','<<type<<','<<rev<<','<<masks[0][2]<<','<<masks[0][3]<<','<<masks[1][2]<<','<<masks[1][3]<<','<<AB<<','<<inv.check(rev)<<','<<bs<<'\n';
 }}}
