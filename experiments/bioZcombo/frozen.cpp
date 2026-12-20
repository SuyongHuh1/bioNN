#define main trainingMain
#include "z.cpp"
#undef main
struct Stats {B zero,one; U trace[256]={};};
Stats evaluate(int seed,int v,int mask,bool verify){
 config(v,mask);B u[2][60]={};
 for(int j=0;j<8;j++)for(int x=0;x<256;x++)u[0][j][x]=u[1][j][x]=x>>j&1;
 Stats r;
 for(int k=1;k<=169;k++){
 auto a=u[1-k%2],b=u[k%2];if(k>=25)fill_n(a,8,B{});
 for(int i=0;i<48;i++){
 auto inp=[&](int j){B x=a[id[1][i][j]];return (sgn[i]>>j&1)?~x:x;};
 B x=inp(0),y=inp(1),z=inp(2),w=inp(3),h=a[12+i];
 B normal=fire(x,y,z,w);
 if(gain[i]==1)normal|=h&(x|y|z|w);
 if(gain[i]==-1)normal&=(~h)|((x&y)&(z|w))|((x|y)&(z&w));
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
 int b=atoi(argv[1]);setup();
 for(int g=0;g<3;g++)for(int s=0;s<16;s++)for(int p=0;p<32;p++)lut[g][s]|=U(thresholdTable[g][s][p/16][p%16])<<p;
 ofstream f("frozen"+to_string(b)+".csv"),p("pairs"+to_string(b)+".csv");
 f<<"seed,v,mask,pairs,unstable\n";p<<"seed,v,full,baseline,min1,min2,min3,min4,strict,lost,anySingleLost\n";
 int family[5]={};for(int m=0;m<16;m++)family[__builtin_popcount(m)]|=1<<m;
 for(int seed=16200+b;seed<16440;seed+=8){
 network(seed);
 for(int v=1;v<=12;v++){
 Stats s[16];int z[256]={},o[256]={};
 for(int m=v<5?0:15;m<=15;m++){
 s[m]=evaluate(seed,v,m,seed==16200);
 f<<seed<<','<<v<<','<<m<<','<<s[m].zero.count()*s[m].one.count()<<','<<256-s[m].zero.count()-s[m].one.count()<<'\n';
 for(int x=0;x<256;x++){z[x]|=s[m].zero[x]<<m;o[x]|=s[m].one[x]<<m;}}
 if(v>4)continue;
 int count[5]={},strict=0,total=0,lost=0,other=0;
 for(int x=0;x<256;x++)for(int y=0;y<x;y++){
 int a=(z[x]&o[y])|(z[y]&o[x]);
 if(a>>15){
 total++;int k=0;while(!(family[k]&a))k++;count[k]++;
 if(k>=2){bool ok=true;for(int m:{0,1,2,4,8})ok&=s[m].trace[x]==s[m].trace[y];strict+=ok;}}
 else{lost+=a&1;other+=!!(a&family[1]);}}
 p<<seed<<','<<v<<','<<total;for(int x:count)p<<','<<x;p<<','<<strict<<','<<lost<<','<<other<<'\n';
 }
 }}
