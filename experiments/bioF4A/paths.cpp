#include "head.h"
using U=uint32_t;
struct Sim{
 U x[4][128]={};
 void step(const Net&n,int t,int phase,const int *edge=nullptr){
 for(int i=0;i<128;i++){
 U &z=x[t%4][i];
 if(i<16&&phase){int bit=i/2%4;
 z=phase==1?0xf0f0f0f0u:0xff00ff00u;
 if(phase==2&&bit>=2)z=~z;
 if(i%2)z=~z;continue;}
 U a=0,b=0,c=0,d=0;int target=n.th[i];
 for(int j=0;j<8;j++){
 auto e=n.e[i][j];U v=x[(t+4-e.d)%4][e.j];
 if(edge){int q=i*8+j;if(q==edge[0])v&=~0xaaaaaaaau;if(q==edge[1])v&=~0xccccccccu;if(q==edge[2])v&=~0xf0f0f0f0u;}
 if(n.sign[e.j]<0){v=~v;target++;}
 U u=a&v;a^=v;v=u;u=b&v;b^=v;v=u;u=c&v;c^=v;d|=u;}
 z=target&1?a:~0u;z=target&2?b&z:b|z;z=target&4?c&z:c|z;z=target&8?d&z:d|z;
 }
 }
};
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("path"+to_string(id)+".csv");
 f<<"seed,kind,trial,active,reverse,interaction2,interaction3,raw2,raw3,robust3,strong,nonzero3,strict3\n";
 for(int seed=11000+id;seed<11256;seed+=8){
 Net n(seed,0);mt19937 g(10911+seed);vector<int> adj[128];
 for(int i=16;i<128;i++)for(int j=0;j<8;j++)adj[n.e[i][j].j].push_back(8*i+j);
 int p[64][3];for(auto &row:p){int v=g()%16;set<int> seen;
 for(int k=0;k<3;k++){vector<int> pool;for(int q:adj[v])if(!seen.count(q/8))pool.push_back(q);
 if(pool.empty()){k=-1;seen.clear();v=g()%16;continue;}
 row[k]=pool[g()%pool.size()];v=row[k]/8;seen.insert(v);}}
 Sim pre;for(int t=0;t<20;t++)pre.step(n,t,t<4?1:0,nullptr);
 int noise=16+g()%112;
 for(int kind=0;kind<2;kind++)for(int r=0;r<64;r++){
 int e[3]={p[r][0],p[(r+kind*17)%64][1],p[(r+kind*37)%64][2]};
 if(e[1]==e[2]||e[0]==e[1]||e[0]==e[2])continue;
 int S[2][2][8]={},raw2=0,raw3=0,rob=0,strong=0,strict=0;
 for(int h=0;h<2;h++){
 Sim s=pre;
 for(auto &z:s.x)for(auto &v:z)v=(v>>(4*h)&1)?~0u:0;
 s.x[3][noise]^=0xffff0000u;
 for(int t=0;t<16;t++){
 s.step(n,t,t<4?2:0,e);
 if(r==0)for(int i=0;i<128;i++)for(int k=0;k<32;k++){
 int a=0;
 for(int j=0;j<8;j++){
 bool skip=false;for(int l=0;l<3;l++)if(e[l]==8*i+j&&(k>>l&1))skip=true;
 auto x=n.e[i][j];if(!skip)a+=n.sign[x.j]*int((s.x[(t+4-x.d)%4][x.j]>>k)&1);}
 int y=i<16&&t<4?int((k>>3&1)^(i/2%4>=2)^(i%2)):int(a>=n.th[i]);
 assert(int((s.x[t%4][i]>>k)&1)==y);
 }
 for(int i=16;i<128;i++)if(i!=e[0]/8&&i!=e[1]/8&&i!=e[2]/8){
 U v=s.x[t%4][i];
 if(!v||v==~0u)continue;
 for(int j=0;j<2;j++){
 U q=v>>(16*j);unsigned m=(q^(q>>8))&255;
 while(m){S[h][j][__builtin_ctz(m)]++;m&=m-1;}
 }
 auto I=[](U u){return __builtin_popcount(u&0x69)-__builtin_popcount(u&0x96);};
 for(int k=0;k<2;k++){
 U q=v>>(8*k);int z=I(q);raw2+=(__builtin_popcount(q&9)!=__builtin_popcount(q&6));raw3+=z!=0;
 rob+=z!=0&&z==I(q>>16);
 strong+=((q&127)==0||(q&127)==127)&&z!=0;
 strict+=((q&127)==0||(q&127)==127)&&z!=0&&((q^(q>>16))&255)==0;}
 }
 }}
 auto D=[&](int h,int j){return S[h][j][0]-S[h][j][1];};
 int i2=0,i3=0;for(int h=0;h<2;h++){auto a=S[h][0];i2+=a[0]-a[1]-a[2]+a[3]!=0;i3+=a[0]-a[1]-a[2]-a[4]+a[3]+a[5]+a[6]-a[7]!=0;}
 bool flip=D(0,0)*D(1,0)<0&&D(0,0)*D(0,1)>0&&D(1,0)*D(1,1)>0;
 f<<seed<<','<<kind<<','<<r<<','<<(D(0,0)!=0||D(1,0)!=0)<<','<<flip<<','<<i2<<','<<i3<<','<<raw2<<','<<raw3<<','<<rob<<','<<strong<<','<<(raw3>0)<<','<<strict<<'\n';
 }
 }
}
