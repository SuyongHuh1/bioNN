#include<bits/stdc++.h>
using namespace std;
using U=uint32_t;
struct Edge{int s,d,w;};
struct Sim{U x[4][128]={};};
int type,delay,theta[128],port[128],noise;Edge edges[128][8];
U mid[16],pre[16],cue[16];
void step(Sim &s,int t,int phase,const bitset<128>&off){
 auto x=s.x;U* cur=x[t%4];
 for(int i=0;i<128;i++){
 if(off[i]){cur[i]=0;continue;}
 if(port[i]>=0&&phase){cur[i]=(phase==1?pre:phase==2?mid:cue)[port[i]];continue;}
 if(!type&&i<16){cur[i]=0;continue;}
 U a=0,b=0,c=0,d=0;int target=theta[i];
 for(auto e:edges[i]){
 U v=x[(t+4-(delay?e.d:2))%4][e.s];if(e.w<0){v=~v;target++;}
 U u=a&v;a^=v;v=u;u=b&v;b^=v;v=u;u=c&v;c^=v;d|=u;}
 U z=a; if(!(target&1))z=~0u;
 z=(target&2)?b&z:b|z;z=(target&4)?c&z:c|z;z=(target&8)?d&z:d|z;cur[i]=z;
 }
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("abc"+to_string(id)+".csv");
 f<<"seed,graph,delay,scatter,gap,any,rate,repeat,far,abs,base,reverse\n";
 for(int j=0;j<16;j++)for(int k=0;k<32;k++){
 int b=(j/2)%4;
 auto bit=[&](int val){return U(((val>>b)^j)&1)<<k;};
 pre[j]|=bit(k&4?15:0);mid[j]|=bit(k&2?10:5);cue[j]|=bit(k&1?12:3);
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

 for(int t=0;t<4+gap;t++)step(s,t,t<4?1:0,{});
 for(int t=0;t<4+gap;t++)step(s,t,t<4?2:0,{});
 s.x[3][noise]^=0xff00;
 int n=0,rep=0,far=0,am=0,base=0,rev=0;
 for(int t=0;t<16;t++){
 step(s,t,t<4?3:0,{});
 if(t<4)continue;
 for(int i=0;i<128;i++)if(port[i]<0){
 U x=s.x[t%4][i];
 auto diff=[&](int j){return int((x>>j)&1)-int((x>>(j+1))&1);};
 auto interaction=[&](int j){return diff(j)-diff(j+2)-diff(j+4)+diff(j+6);};
 int z=interaction(0),v=interaction(8);
 base+=abs(diff(0))+abs(diff(2))+abs(diff(4))+abs(diff(6));
 if(z){n++;am+=abs(z);rep+=v==z;far+=!scatter&&i>=64&&i<80;
 rev+=(diff(0)-diff(2))*(diff(4)-diff(6))<0;}
 }
 }
 if(type==0&&gap==64)assert(n==0);
 f<<seed<<','<<type<<','<<delay<<','<<scatter<<','<<gap<<','<<(n>0)<<','<<n/1344.<<','<<rep/1344.<<','<<far<<','<<am<<','<<base<<','<<rev<<'\n';
 }
 }
 }
}
