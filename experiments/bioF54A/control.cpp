#include "learner.h"
int main(int argc,char**argv){
 int id=atoi(argv[1]);int start=18700;
 ofstream f("control"+to_string(id)+".csv");f<<"seed,type,home,end,rev,mode,lambda,init,live,final,errors,edits,zero,multi,changed,noise\n";
 for(int seed=start+id;seed<start+64;seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);if(!ports(n,seed,4))continue;setup(n);
 Sim base(n);
 for(int home:{0,1}){
 if(!home)continue;
 if(home)base.tune(n,seed);
 for(int end:{22})for(int rev:{0,1})for(int m:{1,2}){
 if(start==18600&&(end!=22||m!=1))continue;
 if(start==18400&&m!=0)continue;
 for(int j=0;j<(start==18600?7:1);j++){
 rate=start==18600?ldexp(1.,2*j-8):0.0625;
 Learner z(n,base,end,D,seed);mt19937 ord(seed+2222),coin(seed+332);
 int init=z.check(rev),errors=0;
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o){bool right=z.run(a)==(rev^(a/2)^(a%2));
 int old=z.pending.size();if(!right){errors++;if(double(coin())/4294967296.<(m==1?.204:.5893))z.change(b*4);}
 if(old){vector<int> fresh(z.pending.begin()+old,z.pending.end());z.pending.resize(old);z.commit(right);z.pending.insert(z.pending.end(),fresh.begin(),fresh.end());}
 }}
 int live=z.check(rev);for(int q:z.pending)z.flip(q);int final=z.check(rev);
 int count=0,noise=0;
 for(int q:valid)count+=z.weight(q)!=base.w[q/8][q%8];
 if(start==18700)for(int a=0;a<4;a++)for(int k=0;k<8;k++)if(n.pat[0][0][k]^(a%2)){
 n.pat[0][0][k]^=1;noise+=z.run(a)==(rev^(a/2)^(a%2));n.pat[0][0][k]^=1;}
 f<<seed<<','<<type<<','<<home<<','<<end<<','<<rev<<','<<m<<','<<rate<<','<<init<<','<<live<<','<<final<<','<<errors<<','<<z.proposals<<','<<z.zero<<','<<z.multi<<','<<count<<','<<noise<<'\n';
 }}}}}
