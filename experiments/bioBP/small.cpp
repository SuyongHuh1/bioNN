#include "life.hpp"
int main(int argc,char**argv){
 int F[16][64];for(auto&v:F)for(auto&x:v)cin>>x;
 int mode=atoi(argv[1]);mt19937 rng(62200+mode);
 int mask[64][4]={};
 auto H=[](int s,int r){int a=(r>>1)^(s&1),b=(r&1)^((s>>1)&1);return s&4?a|b:a&b;};
 for(int s=0;s<64;s++)for(int r=0;r<4;r++)for(int j=0;j<6;j++){
 int p=j/3*3;if(H(s>>p,r)!=H((s^(1<<j))>>p,r))mask[s][r]|=1<<j;}
 cout<<"id,k,mode,noise,step,rest,fix,keep,perfect,intact,bits,adds,loss\n";
 for(int id=0,g,s,t,k;cin>>g>>s>>t>>k;id++)for(int noise=0;noise<=1;noise++){
 int ch=F[g][s]^t,target=noise?F[g][s]:t;
 double sum[2][3][7]={};
 for(int rep=0;rep<48;rep++){
 int f=0,adds=0,loss=0;bool intact=true;
 Life bits[6]={};mt19937 cues(810000+id*48+rep);
 for(int step=1;step<=512;step++){
 int r=cues()%4;
 bool ok=!((F[g][s^f]^target)>>r&1);
 if(noise&&cues()%20==0)ok=!ok;
 int e=mask[s^f][r]&f;
 if(mode==SHUFFLE&&e&&e!=f){
 int count=__builtin_popcount(e);e=0;
 while(count--){int a=f&~e;int rank=rng()%__builtin_popcount(a);while(rank--)a&=a-1;e|=a&-a;}}
 int rem=0;
 for(int a=f;a;a&=a-1){int q=__builtin_ctz(a);if(expire(mode,bits[q],ok,e>>q&1,rng))rem|=1<<q;}
 f^=rem;loss+=__builtin_popcount(rem);
 if(!ok){int q=rng()%6;if(!(f>>q&1)){f|=1<<q;bits[q]={q,mode==LONG?12:mode==MID?6:0};adds++;}}
 intact&=!((F[g][s^f]^target)&(noise?15:15^ch));
 if(step==128||step==512){
 mt19937 rest(9230000+id*48+rep+step*100000);
 double draws[6];for(auto&v:draws)v=rest()/4294967296.;
 for(int b=0;b<3;b++){
 int live=f;for(int a=f;a;a&=a-1){int q=__builtin_ctz(a);if(draws[q]>=survive(bits[q].z,b==0?0:b==1?64:1024))live^=1<<q;}
 int diff=F[g][s^live]^target;auto&z=sum[step==512][b];
 z[0]+=!(diff&ch);z[1]+=1-__builtin_popcount(diff&~ch)/3.;z[2]+=!diff;z[3]+=intact;z[4]+=__builtin_popcount(live);z[5]+=adds;z[6]+=loss;
 }
 }
 }
 }
 for(int j=0;j<2;j++)for(int b=0;b<3;b++){
 cout<<id<<','<<k<<','<<mode<<','<<noise<<','<<(j?512:128)<<','<<(b==0?0:b==1?64:1024);
 for(auto v:sum[j][b])cout<<','<<setprecision(12)<<v/48;cout<<'\n';}
 }
}
