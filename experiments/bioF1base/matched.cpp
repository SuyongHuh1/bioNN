#include<bits/stdc++.h>
using namespace std;
using U=uint32_t;
struct Edge{int s,d,w;};
struct Code{uint64_t lo=0,hi=0;bool operator==(const Code&b)const{return lo==b.lo&&hi==b.hi;}};
int dist(Code a,Code b){return __builtin_popcountll(a.lo^b.lo)+__builtin_popcountll(a.hi^b.hi);}
using Mat=array<Code,32>;
double decode(const Mat&ref,const Mat&cur,int offset,bool far=false){
 double y=0;
 for(int i=0;i<16;i++){
 int best=200,k=0,truth=-1;
 for(int j=0;j<16;j++){
 int d=far?__builtin_popcount((cur[i+offset].hi^ref[j].hi)&65535):dist(cur[i+offset],ref[j]);
 if(i==j)truth=d;
 if(d<best){best=d;k=1;}else if(d==best)k++;
 }
 if(truth==best)y+=1./k;
 }
 return y/16;
}
struct Sim{
 U x[4][128]={};
 Mat step(int t,int type,int delay,Edge (&edges)[128][8],int *theta,int noise,int probe=-1){
 Mat m{};auto cur=x[(t+4)%4];
 for(int i=0;i<128;i++){
 if(i<16&&t<=0){U b=(U[]){0xaaaa,0xcccc,0xf0f0,0xff00}[(i/2)%4];b|=b<<16;cur[i]=i%2?~b:b;}
 else if(i<16&&probe>=0&&t<=68)cur[i]=-U(((probe>>((i/2)%4))&1)^(i%2));
 else if(i<16&&!type)cur[i]=0;
 else{
 U a=0,b=0,c=0,d=0;int target=theta[i];
 for(auto e:edges[i]){
 U v=x[(t+8-(delay?e.d:2))%4][e.s];
 if(e.w<0){v=~v;target++;}
 U carry=a&v;a^=v;v=carry;carry=b&v;b^=v;v=carry;carry=c&v;c^=v;d|=carry;
 }
 U z=~0u;z=(target&1)?a&z:a|z;z=(target&2)?b&z:b|z;z=(target&4)?c&z:c|z;z=(target&8)?d&z:d|z;
 cur[i]=z;
 if(t<=64)for(int p:{0,7,15,18}){
 int sum=0;for(auto e:edges[i])sum+=e.w*int((x[(t+8-(delay?e.d:2))%4][e.s]>>p)&1);
 assert(((z>>p)&1)==unsigned(sum>=theta[i]));}
 }
 if(!t&&i==noise)cur[i]^=0xffff0000u;
 if(probe<0)for(U v=cur[i];v;v&=v-1){int p=__builtin_ctz(v);(i<64?m[p].lo:m[p].hi)|=1ULL<<(i%64);}
 }
 return m;
 }
};
int main(){
 ofstream f("matched.csv");f<<"seed,graph,het,delay,cat,pairs,hits,total\n";
 for(int seed=2000;seed<2256;seed++){
 int order[128];iota(order,order+128,0);mt19937 rng(77890+seed);
 for(int i=0;i<128;i+=16)shuffle(order+i,order+i+16,rng);
 int noise=16+rng()%112;
 for(int type=0;type<4;type++){
 Edge edges[128][8];mt19937 gen(180000+seed),dl(851000+seed);
 for(int i=0;i<128;i++){
 int list[128],n=0;
 for(int j=0;j<128;j++){
 int d=abs(i-j);
 if(type<=1?j/16==(i/16+7)%8:(j!=i&&(type==3||min(d,128-d)<=16)))list[n++]=j;}
 for(int k=0;k<8;k++){swap(list[k],list[k+gen()%(n-k)]);edges[i][k]={list[k],int(dl()%3+1),1};}
 }
 for(int inh:{2})for(int het:{0,1})for(int delay:{0,1}){
 if(!(type==2?het==1:type==3?het!=delay:(!het&&delay)))continue;
 int sign[128],theta[128];mt19937 th(93200+seed);
 for(int i=0;i<128;i++){sign[order[i]]=i%16<inh?-1:1;theta[i]=3;}
 if(het)for(int i=0;i<128;i+=16){fill(theta+i,theta+i+8,2);fill(theta+i+8,theta+i+16,4);shuffle(theta+i,theta+i+16,th);}
 for(auto &row:edges)for(auto &e:row)e.w=sign[e.s];
 Sim s,base;Mat ref,last;int changed=0;double lag=0,same=0,far=0,changes=0,hd=0,nd=0,mod=0,farm=0;
 for(int t=-3;t<=260;t++){
 auto m=s.step(t,type,delay,edges,theta,noise);
 if(t==32)ref=m;
 if(t==64)base=s;
 if(t==61||t==253)changed=0,lag=same=far=changes=0;
 if((t>=61&&t<=68)||t>=253){
 for(int j=0;j<16;j++){if(!(m[j]==last[j]))changed|=1<<j;changes+=dist(m[j],last[j])/16384.;}
 lag+=decode(ref,m,16)/8;same+=decode(m,m,16)/8;far+=decode(m,m,16,true)/8;}
 last=m;
 if(t==68||t==260){
 int still=0,q=0;
 for(int j=0;j<16;j++){int active=dist(m[j],{})>0;still+=active&&!(changed>>j&1);q+=!active;}
 if(t==68){
 int size[16]={},pairs[3]={},hits[3]={};double rate[3]={};
 for(int i=0;i<128;i++)for(int j=0;j<16;j++)size[j]+=base.x[0][i]>>j&1;
 for(int j=0;j<16;j++)for(int l=0;l<j;l++){
 if(!size[j]||!size[l])continue;
 for(int cat=0;cat<3;cat++){
 if(cat==1&&size[j]!=size[l])continue;
 if(cat==2&&size[j]/8!=size[l]/8)continue;
 pairs[cat]++;
 }}

 for(int u=0;u<8;u++){
 Sim a=base,b=base;bool any=false,remote=false;int counts[16][16]={};
 for(int k=65;k<=80;k++){
 a.step(k,type,delay,edges,theta,noise,u);b.step(k,type,delay,edges,theta,noise,u^15);
 for(int i=16;i<128;i++){
 U v=a.x[k%4][i],w=b.x[k%4][i];
 U up=v&~w,dn=w&~v;
 int p=__builtin_popcount(up&65535),n=__builtin_popcount(dn&65535),o=16-p-n;
 int diff=p*n+p*o+n*o;
 if(diff)for(int j=0;j<16;j++)for(int l=0;l<j;l++)counts[j][l]+=(((up>>j)^(up>>l)|(dn>>j)^(dn>>l))&1);
 hd+=double(diff)/(120*112*16*8);nd+=double(__builtin_popcount((((up>>16)^up)|((dn>>16)^dn))&65535))/(16*112*16*8);
 if(diff){any=true;if(i>=64&&i<80)remote=true;}
 }
 }
 for(int j=0;j<16;j++)for(int l=0;l<j;l++){
 if(!size[j]||!size[l])continue;
 for(int cat=0;cat<3;cat++){
 if(cat==1&&size[j]!=size[l])continue;
 if(cat==2&&size[j]/8!=size[l]/8)continue;
 hits[cat]+=counts[j][l]>0;rate[cat]+=counts[j][l]/1792.;
 }}
 mod+=any/8.;farm+=remote/8.;
 }
 for(int cat=0;cat<3;cat++)f<<seed<<','<<type<<','<<het<<','<<delay<<','<<cat<<','<<pairs[cat]*8<<','<<hits[cat]<<','<<rate[cat]<<'\n';
 }
 }
 }
 }
 }
 }
}