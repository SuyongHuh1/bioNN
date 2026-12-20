#include "cell.h"
using Code=array<U,4>;
using W=array<U,32>;
Code input={0xaaaa,0xcccc,0xf0f0,0xff00};
inline U readout(Code x,int v){
 return cell(x[0]^-(v&1),x[1]^-((v>>1)&1),x[2]^-((v>>2)&1),x[3]^-((v>>3)&1));}
Code run(Code x,const W&w,int n){
 for(int i=0;i<n;i++){int v=w[i];x={readout(x,v),readout(x,v>>4),readout(x,v>>8),readout(x,v>>12)};}return x;}
struct Net{
 W shared,head[2];int k,len[2];
 Code front()const{return run(input,shared,k);}
 U out(int a)const{return readout(run(front(),head[a],len[a]-1),head[a][len[a]-1]);}
 U& at(int a,int j){return j<16*k?shared[j/16]:head[a][j/16-k];}
};
struct Info{int codes,loss;};
Info info(Code x,int t){
 int cnt[16][2]={};int n=0,l=0;
 for(int r=0;r<16;r++){int v=0;for(int j=0;j<4;j++)v=2*v+((x[j]>>r)&1);cnt[v][(t>>r)&1]++;}
 for(auto &c:cnt){n+=c[0]+c[1]>0;l+=min(c[0],c[1]);}
 return {n,l};
}
long long stats[2][5];
int train(Net&net,int t,int u,int b0,int b1,unsigned seed,bool frozen=false){
 mt19937 g(seed),h(seed+10000000);int budget[]={b0,b1},goal[]={t,u};Net temp=net;
 int a=0,ed=0;vector<int> v;
 while(budget[0]+budget[1]){
 if(!budget[a])a^=1;
 int r=g()%16;
 for(;;){
 --budget[a];
 if(!(((temp.out(a)^goal[a])>>r)&1)){if(b1&&v.size()){
 bool frontChanged=temp.shared!=net.shared;
 if(frontChanged){
 int diff=(net.out(1-a) ^ goal[1-a]),newdiff=(temp.out(1-a)^goal[1-a]);
 stats[a][0]++;stats[a][1]+=__builtin_popcount(newdiff)>__builtin_popcount(diff);
 stats[a][2]+=__builtin_popcount(newdiff)<__builtin_popcount(diff);
 stats[a][3]+=(!diff);stats[a][4]+=(!diff&&newdiff);
 }
 }
 net=temp;break;}
 if(!budget[a]){temp=net;break;}
 for(int i=int(v.size())-1;i>=0;i--)if(h()%8>=6){
 int j=v[i];temp.at(a,j)^=1<<(j%16);v[i]=v.back();v.pop_back();}
 int lo=frozen?net.k*16:0;
 int j=lo+g()%((net.k+net.len[a]-1)*16+4-lo);
 temp.at(a,j)^=1<<(j%16);ed++;
 auto it=find(v.begin(),v.end(),j);if(it==v.end())v.push_back(j);else v.erase(it);
 }
 v.clear();a^=1;
 }
 return ed;
}
int main(int argc,char**argv){
 int shard=atoi(argv[1]);ofstream f("probe"+to_string(shard)+".csv");
 f<<"D,r,mode,c0,c1,ct,ok0,ok1,okt,impossible0,impossible1,initialA,trainedA,teacherA,nA,worseB,betterB,perfectB,lostB,nB,worseA,betterA,perfectA,lostA,main,transfer,oracle,randomEnd\n";
 for(int D:{4,8,16,32})for(int r=shard;r<512;r+=8){
 int k=D/2;unsigned seed=D*100000+r;mt19937 g(seed);W w;vector<int> pool;int draws=0;
 auto randomize=[&](W&z){for(auto &j:z)j=g();};
 do{
 draws++;randomize(w);Code x=run(input,w,k);pool.clear();
 for(int j=0;j<16;j++){int t=readout(x,j);if(depends(t)&&find(pool.begin(),pool.end(),t)==pool.end()&&find(pool.begin(),pool.end(),65535^t)==pool.end())pool.push_back(t);}
 assert(draws<1000000);
 }while(pool.size()<3);
 shuffle(pool.begin(),pool.end(),g);int A=pool[0],B=pool[1],C=pool[2];
 Net init{};init.k=k;init.len[0]=init.len[1]=k;randomize(init.shared);randomize(init.head[0]);randomize(init.head[1]);W novel;randomize(novel);
 for(int m:{0,3,5}){
 memset(stats,0,sizeof stats);
 Net z=init;int u=m%2?B:A;if(m>=4)z.len[1]=1;
 int ed=train(z,A,u,m==0?4096:2048,m>=2?2048:0,seed+5000000);
 auto I=info(z.front(),C);
 Net y=z;y.head[0]=novel;train(y,C,0,4096,0,seed+6000000,true);int ce=__builtin_popcount(y.out(0)^C);assert(ce>=I.loss&&y.shared==z.shared);
 int ae=__builtin_popcount(z.out(0)^A),aux=z.out(1)==u;
 Net teacher=init;teacher.shared=w;Net y0=init; y0.head[0]=teacher.head[0]=novel;
 auto F=info(init.front(),C),T=info(teacher.front(),C);
 assert(T.loss==0);
 train(teacher,C,0,4096,0,seed+6000000,true);train(y0,C,0,4096,0,seed+6000000,true);
 f<<D<<','<<r<<','<<m<<','<<F.codes<<','<<I.codes<<','<<T.codes<<','<<!F.loss<<','<<!I.loss<<','<<!T.loss<<','<<F.loss<<','<<I.loss<<','<<!info(init.front(),A).loss<<','<<!info(z.front(),A).loss<<','<<!info(teacher.front(),A).loss;
 for(auto &v:stats)for(auto n:v)f<<','<<n;
 f<<','<<!ae<<','<<!ce<<','<<(teacher.out(0)==C)<<','<<(y0.out(0)==C)<<'\n';
 }
 }
}
