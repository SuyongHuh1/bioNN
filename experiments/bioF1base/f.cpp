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
int main(int argc,char**argv){
 int id=atoi(argv[1]),lo=atoi(argv[2]),hi=atoi(argv[3]);
 ofstream f("f"+to_string(lo)+"_"+to_string(id)+".csv");f<<setprecision(9)<<"seed,graph,inh,het,delay,t,activity,flip,spread,damage,states,bits,decode,far,lagclean,lagnoisy,quiet,saturated\n";
 for(int seed=lo+id;seed<hi;seed+=8){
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
 for(int inh:{0,2,4,6})for(int het:{0,1})for(int delay:{0,1}){
 int sign[128],theta[128];mt19937 th(93200+seed);
 for(int i=0;i<128;i++){sign[order[i]]=i%16<inh?-1:1;theta[i]=3;}
 if(het)for(int i=0;i<128;i+=16){fill(theta+i,theta+i+8,2);fill(theta+i+8,theta+i+16,4);shuffle(theta+i,theta+i+16,th);}
 for(auto &row:edges)for(auto &e:row)e.w=sign[e.s];
 U x[4][128]={};Mat ref{};
 for(int t=-3;t<=64;t++){
 U *cur=x[(t+4)%4],*last=x[(t+3)%4];
 for(int i=0;i<128;i++){
 if(i<16&&t<=0){U b=(U[]){0xaaaa,0xcccc,0xf0f0,0xff00}[(i/2)%4];b|=b<<16;cur[i]=i%2?~b:b;continue;}
 if(!type&&i<16){cur[i]=0;continue;}
 // bit-sliced count: (+ active) + (- inactive) >= theta + number inhibitory
 U a=0,b=0,c=0,d=0;int target=theta[i];
 for(auto e:edges[i]){
 U v=x[(t+8-(delay?e.d:2))%4][e.s];
 if(e.w<0){v=~v;target++;}
 U carry=a&v;a^=v;v=carry;carry=b&v;b^=v;v=carry;carry=c&v;c^=v;d|=carry;
 }
 U z=~0u;z=(target&1)?a&z:a|z;z=(target&2)?b&z:b|z;z=(target&4)?c&z:c|z;z=(target&8)?d&z:d|z;
 cur[i]=z;
 }
 if(t==0)cur[noise]^=0xffff0000u;
 if(t<0||!(t==0||t==4||t==8||t==16||t==24||t==32||t==48||t==64))continue;
 Mat m{};int act=0,flip=0,damage=0;double spread=0;int quiet=0,sat=0;
 for(int i=0;i<128;i++){
 U v=cur[i];act+=__builtin_popcount(v&65535);flip+=__builtin_popcount((v^last[i])&65535);damage+=__builtin_popcount((v^(v>>16))&65535);
 while(v){int p=__builtin_ctz(v);(i<64?m[p].lo:m[p].hi)|=1ULL<<(i%64);v&=v-1;}
 }
 double H=0;int states=0;
 for(int i=0;i<16;i++){
 int n=0;for(int j=0;j<16;j++)n+=m[i]==m[j];states+=count(m.begin(),m.begin()+i,m[i])==0;
 H+=log2(16./n)/16;int a=dist(m[i],{});quiet+=a==0;sat+=a==128;
 int reach=0;for(int k=0;k<8;k++)if(((k<4?m[i].lo:m[i].hi)>>(16*(k%4)))&65535)reach=max(reach,min(k,8-k));spread+=reach/16.;
 }
 if(t==32)ref=m;
 if(!type&&t>=24)assert(!act&&!damage);
 if(!t)assert(damage==16&&states==16);
 f<<seed<<','<<type<<','<<inh<<','<<het<<','<<delay<<','<<t<<','<<act/2048.<<','<<flip/2048.<<','<<spread<<','<<damage/2048.<<','<<states<<','<<H<<','<<decode(m,m,16)<<','<<decode(m,m,16,true)<<','<<(t==64?decode(ref,m,0):-1)<<','<<(t==64?decode(ref,m,16):-1)<<','<<quiet/16.<<','<<sat/16.<<'\n';
 }
 }
 }
 }
}
