#include<bits/stdc++.h>
using namespace std;
using U=uint32_t;
struct Edge{int s,d,w;};
struct Sim{U x[4][128]={};};
int type,delay,theta[128],port[128],noise;Edge edges[128][8];
U pre[16],cue[16];
void step(Sim &s,int t,int phase,const bitset<128>&off){
 auto x=s.x;U* cur=x[t%4];
 for(int i=0;i<128;i++){
 if(off[i]){cur[i]=0;continue;}
 if(port[i]>=0&&phase){cur[i]=(phase==1?pre:cue)[port[i]];continue;}
 if(!type&&i<16){cur[i]=0;continue;}
 U a=0,b=0,c=0,d=0;int target=theta[i];
 for(auto e:edges[i]){
 U v=x[(t+4-(delay?e.d:2))%4][e.s];if(e.w<0){v=~v;target++;}
 U u=a&v;a^=v;v=u;u=b&v;b^=v;v=u;u=c&v;c^=v;d|=u;}
 U z=a; if(!(target&1))z=~0u;
 z=(target&2)?b&z:b|z;z=(target&4)?c&z:c|z;z=(target&8)?d&z:d|z;cur[i]=z;
 }
}
struct Out{int sum[16]={};int part[128][16]={};};
Out test(Sim s,bitset<128>off){
 Out y;
 for(int t=0;t<12;t++){
 step(s,t,t<4?2:0,off);
 if(t<4)continue;
 for(int i=0;i<128;i++)if(port[i]<0){
 U a=s.x[t%4][i];U v=(a^(a>>1))&0x55555555u;
 while(v){int h=__builtin_ctz(v)/2;y.sum[h]++;y.part[i][h]++;v&=v-1;}
 }
 }
 return y;
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("states"+to_string(id)+".csv");
 for(int j=0;j<16;j++)for(int k=0;k<32;k++){
 int h=(k/4)%4,bit=(j/2)%4,u=(k/2%2?6:3)^(k%2?15:0);
 pre[j]|=U(((5*h>>bit)^j)&1)<<k;cue[j]|=U(((u>>bit)^j)&1)<<k;
 }
 for(int seed=4100+id;seed<4228;seed+=8){
 int order[128];iota(order,order+128,0);mt19937 rng(77890+seed);
 for(int i=0;i<128;i+=16)shuffle(order+i,order+i+16,rng);
 for(type=0;type<4;type++){
 mt19937 gen(180000+seed),dl(851000+seed);
 for(int i=0;i<128;i++){
 int list[128],n=0;for(int j=0;j<128;j++){int d=abs(i-j);
 if(type<=1?j/16==(i/16+7)%8:(j!=i&&(type==3||min(d,128-d)<=16)))list[n++]=j;}
 for(int k=0;k<8;k++){swap(list[k],list[k+gen()%(n-k)]);edges[i][k]={list[k],int(dl()%3+1),1};}}
 int sign[128];mt19937 th(93200+seed);
 for(int i=0;i<128;i++)sign[order[i]]=i%16<2?-1:1;
 for(int i=0;i<128;i+=16){fill(theta+i,theta+i+8,2);fill(theta+i+8,theta+i+16,4);shuffle(theta+i,theta+i+16,th);}
 for(auto &row:edges)for(auto &e:row)e.w=sign[e.s];
 for(int scatter=0;scatter<=(type>=2);scatter++)for(delay=type<2;delay<=1;delay++)for(int gap:{16,64}){
 int ids[128];iota(ids,ids+128,0);mt19937 g(seed+71923);if(scatter)shuffle(ids,ids+128,g);
 fill(port,port+128,-1);for(int j=0;j<16;j++)port[ids[j]]=j;
 noise=ids[16+g()%112];Sim s;
 for(int t=0;t<4+gap;t++){step(s,t,t<4?1:0,{});if(t==3+gap)s.x[3][noise]^=0xffff0000u;}

 for(int a=0;a<4;a++)for(int b=a+1;b<4;b++){
 int n=0,m=0,d=0;
 for(int i=0;i<128;i++){
 n+=s.x[3][i]>>(a*4)&1;m+=s.x[3][i]>>(b*4)&1;
 for(int k=0;k<(delay?3:2);k++)d+=((s.x[3-k][i]>>(a*4))^(s.x[3-k][i]>>(b*4)))&1;}
 f<<seed<<','<<type<<','<<delay<<','<<scatter<<','<<gap<<','<<a<<','<<b<<','<<n<<','<<m<<','<<d<<'\n';
 }
 }
 }
 }
}