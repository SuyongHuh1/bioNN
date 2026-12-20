#define main trainingMain
#include "z.cpp"
#undef main
struct Stats {B zero,one; U trace[256]={};};
int omit; Stats evaluate(int seed,int v,int mask,bool verify){
 config(v,mask);B u[2][60]={};
 for(int j=0;j<8;j++)for(int x=0;x<256;x++)u[0][j][x]=u[1][j][x]=x>>j&1;
 Stats r;
 for(int k=1;k<=169;k++){
 auto a=u[1-k%2],b=u[k%2];if(k>=25)fill_n(a,8,B{});
 for(int i=0;i<48;i++){
 auto inp=[&](int j){B x=a[id[1][i][j]];return (sgn[i]>>j&1)?~x:x;};
 B x=inp(0),y=inp(1),z=inp(2),w=inp(3),h=a[12+i];
 int phase=k<=24?0:k<=48?1:2;int g=omit==4*phase+i/12?0:gain[i]; B normal=fire(x,y,z,w);
 if(g==1)normal|=h&(x|y|z|w);
 if(g==-1)normal&=(~h)|((x&y)&(z|w))|((x|y)&(z&w));
 b[12+i]=normal;}
 if(k>=145)for(int x=0;x<256;x++)r.trace[x]=r.trace[x]*2+b[readout][x];
 }
 if(verify)for(int i=0;i<48;i++)update(i);
 for(int x=0;x<256;x++){
 int voteSum=0;
 for(int k=0;k<20;k++)voteSum+=__builtin_popcount((r.trace[x]>>k)&63)>=4;
 r.one[x]=voteSum==20;r.zero[x]=voteSum==0;
 if(verify)for(int t:{0,1})assert(sim(x,t,0,false,true)==(t?r.one:r.zero)[x]);
 }
 return r;
}

int main(int argc,char**argv){
 int b=atoi(argv[1]);ofstream f("timing"+to_string(b)+".csv");
 f<<"seed,full,only4,omit,loss,loss4,newpairs,example0,example1\n";
 for(int seed=16200+b;seed<16440;seed+=8){
 network(seed);Stats r[16];omit=-1;
 for(int m=0;m<16;m++)r[m]=evaluate(seed,1,m,false);
 vector<pair<int,int>> base,strict;
 for(int i=0;i<256;i++)for(int j=0;j<i;j++)if((r[15].one[i]&&r[15].zero[j])||(r[15].one[j]&&r[15].zero[i])){
 base.emplace_back(i,j);bool ok=true;
 for(int k=0;k<15;k++)if((r[k].one[i]&&r[k].zero[j])||(r[k].one[j]&&r[k].zero[i]))ok=false;
 if(ok)strict.emplace_back(i,j);}
 for(omit=0;omit<12;omit++){
 Stats s=evaluate(seed,1,15,false);
 auto loss=[&](auto& vec){int n=0;for(auto [i,j]:vec) n+=!((s.one[i]&&s.zero[j])||(s.one[j]&&s.zero[i]));return n;};
 int l=loss(base);
 auto output=[&](int x){return s.one[x]?1:(s.zero[x]?0:-1);};
 f<<seed<<','<<base.size()<<','<<strict.size()<<','<<omit<<','<<l<<','<<loss(strict)<<','<<int(s.one.count()*s.zero.count())-int(base.size())+l<<','<<output(9)<<','<<output(2)<<'\n';
 }
 }}
