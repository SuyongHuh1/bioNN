#include "learner.h"
int main(int argc,char**argv){
 int seed=atoi(argv[1]),K=atoi(argv[2]);method=0;rate=.0625;
 for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int pat[4][2][8];mt19937 gen(seed+578654);
 for(int p=0;p<K;p++)for(int t=0;t<2;t++){
 auto a=n.pat[t][0],b=pat[p][t];copy(a,a+8,b);
 if(p)while(true){
 shuffle(b,b+8,gen);bool ok=true;
 for(int u=0;u<p;u++){int d=inner_product(b,b+8,pat[u][t],0);if(p==1?d!=2:d==0||d==4)ok=false;}
 if(ok)break;}}
 auto setpat=[&](int p){for(int t=0;t<2;t++)copy_n(pat[p][t],8,n.pat[t][0]);};
 for(int rev:{0,1}){
 int y[]={rev,seed%2,rev^(seed%2),1-rev},quota[4][128]={};
 for(int L=0;L<5;L++){
 valid.clear();for(int i=0;i<N;i++){
 int d=distOut[i];okcell[i]=n.in[i]<0&&d<999&&
 (L==0?d>=3:L==1?d==1||d==2:L==2?d>=1:true);
 if(okcell[i])for(int k=0;k<8;k++)valid.push_back(i*8+k);}
 Learner z(n,base,22,F,seed);
 int A=0,prev=0,pre=0,old[M]={};bitset<M> live;
 for(int p=0;p<K;p++){
 setpat(p);int bs=seed+100000*p;z.g.seed(bs+6666);mt19937 ord(bs+2222);
 int debt=0,ed=0,step=0,wrong=0;string path;
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int r:o){
 bool good=z.run(r)==(y[p]^(r/2)^(r%2));wrong+=!good;
 int nw=0;
 if(L<4){
 if(!good){z.change(-1);int before=z.proposals;z.propose(false,0);nw=z.proposals-before;}
 if(!L)quota[p][step]=nw;
 }else{
 debt+=quota[p][step];
 if(!good&&debt){
 z.change(-1);vector<pair<double,int>> v;
 for(int q:valid)if(z.probe[q]>0)v.emplace_back(-log((z.g()+.5)/4294967296.)/z.probe[q],q);
 nw=min(debt,int(v.size()));partial_sort(v.begin(),v.begin()+nw,v.end());
 for(int j=0;j<nw;j++)z.flip(v[j].second);
 debt-=nw;
 }}
 ed+=nw;step++;
 if(p&&nw){setpat(0);prev=z.check(rev);setpat(p);}
 path+="0123456789abcdef"[prev];
 }}
 int mask[4]={};for(int u=0;u<=p;u++){setpat(u);mask[u]=z.check(y[u]);}
 int active=0,net=0;
 if(!p){
 A=prev=mask[0];setpat(1);pre=z.check(y[1]);setpat(0);
 for(int r=0;r<4;r++){z.run(r);for(int q:valid)if(z.active(q))live[q]=1;}
 for(int q:valid)old[q]=z.weight(q);
 }else{
 assert(prev==mask[0]);for(int q:valid)if(old[q]!=z.weight(q)){net++;active+=live[q];}
 }
 cout<<seed<<','<<N<<','<<K<<','<<type<<','<<rev<<','<<L<<','<<p<<','<<valid.size()<<','<<A<<','<<pre;
 for(int m:mask)cout<<','<<m;
 cout<<','<<wrong<<','<<ed<<','<<debt<<','<<net<<','<<active<<','<<(p?path:"-")<<'\n';
 }
 }}}
}
