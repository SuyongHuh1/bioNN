#include "common.h"
int score(int y,int target){return 4-__builtin_popcount(y^target);}
int signum(int x){return (x>0)-(x<0);}
void flip(int j){sgn[j/3]^=1<<(j%3);}
int run(){
 Net n;n.until(49);int h[6];for(auto &v:h){v=n.now()[readout];n.step();}return vote(h);}
using Mask=bitset<144>;
int lateErr(int t){
 Net n;n.until(145);Reader r;int m=0;
 for(int i=0;i<28;i++){int y=r.push(n.now()[readout]);if(i>=8)m|=y^t;n.step();}return m;}
using P=array<int,4>;
P propose(mt19937 &g){P p;for(int i=0;i<4;i++){do{p[i]=g()%144;}while(find(p.begin(),p.begin()+i,p[i])!=p.begin()+i);}return p;}
int main(int argc,char**argv){
 int part=atoi(argv[1]);ofstream f("test"+to_string(part)+".csv"),a("start"+to_string(part)+".csv");
 a<<"seed,first,success\n";f<<"seed,target,start,mode,locked,attempts,proposed,accepted,old,new,both,everLost,oldCount,newCount,firstLoss,singleRisk,checks\n";
 for(int seed=10800+part;seed<11280;seed+=8){
 init(seed);mt19937 g(seed*17);int y=run(),q=0;
 for(;q<256&&(y&3)!=2;q++){
 auto p=propose(g);for(int j:p)flip(j);int z=run();
 if((z^2)&~(y^2)&3){for(int j:p)flip(j);}else y=z;}
 a<<seed<<','<<q<<','<<((y&3)==2)<<'\n';
 if((y&3)!=2)continue;
 assert(!(lateErr(2)&3));
 int snap[48];copy_n(sgn,48,snap);Mask m[9];Net n;
 for(int k=1;k<=54;k++){
 S pre=n.now();if(k==25)fill_n(pre.begin(),8,0);n.step();
 for(int i=0;i<48;i++)for(int x=0;x<2;x++){
 int sum=0,v[4];for(int j=0;j<4;j++){v[j]=((pre[id[1][i][j]]>>x)^(sgn[i]>>j))&1;sum+=v[j];}
 bool post=n.now()[12+i]>>x&1;assert(post==(sum>=2));
 for(int j=0;j<3;j++){int u=i*3+j;
 if(v[j]&&post)m[1].set(u);
 if(post!=((sum+1-2*v[j])>=2))m[3].set(u);}
 }}
 for(int j=0;j<144;j++){flip(j);if((run()&3)!=2)m[5].set(j);flip(j);}
 m[7]=m[5];
 for(int i:{1,3,5}){vector<int> v(144);iota(v.begin(),v.end(),0);shuffle(v.begin(),v.end(),g);for(int j=0;j<m[i].count();j++)m[i+1].set(v[j]);}
 vector<P> seq;for(int i=0;i<256;i++)seq.push_back(propose(g));
 for(int t:{6,10})for(int mode=0;mode<7;mode++){
 copy_n(snap,48,sgn);int cur=y,used=0,accepted=0,lost=0;

 int first=-1,risk=-1,checks=0;
 for(int i=0;i<256;i++){
 Mask block=mode==0||mode==1||mode==3?m[5]:Mask{};
 int count=0,which[4];
 for(int j:seq[i])if(!block[j]){flip(j);which[count++]=j;if(mode==1||mode==2)break;}
 if(count){
 int z=run();used+=count;
 bool ok=!((z^t)&~(cur^t)&12);
 if(ok&&mode>=3){
 int sample=mode==5?3:1<<(i%2);
 if(mode==6)sample=1<<((i/4)%2);
 if(mode==6 && i%4!=0)sample=0;
 checks+=__builtin_popcount(sample);
 ok=!((z^t)&~(cur^t)&sample);}
 if(!ok){for(int h=0;h<count;h++)flip(which[h]);}
 else{
 if(first==-1&&((z^t)&3)){
 first=i+1;risk=0;
 for(int h=0;h<count;h++)flip(which[h]);
 assert(run()==cur);
 for(int h=0;h<count;h++){
 flip(which[h]);risk+=!!((run()^t)&3);flip(which[h]);}
 for(int h=0;h<count;h++)flip(which[h]);
 if(mode==1||mode==0)assert(accepted>0||!risk);
 }
 accepted++;cur=z;}}
 lost|=(cur^t)&3;
 if(i==127||i==255){int e=lateErr(t);assert(e==(cur^t));
 f<<seed<<','<<t<<','<<2-__builtin_popcount((y^t)&12)<<','<<mode<<','<<block.count()<<','<<i+1<<','<<used<<','<<accepted<<','<<!(e&3)<<','<<!(e&12)<<','<<!e<<','<<!!lost<<','<<2-__builtin_popcount(e&3)<<','<<2-__builtin_popcount(e&12)<<','<<first<<','<<risk<<','<<checks<<'\n';}
 }
 }
 }}
