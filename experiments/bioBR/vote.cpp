#include<bits/stdc++.h>
using namespace std;
using B=bitset<256>;using Row=array<B,12>;using State=array<Row,4>;
int pred[3][12]={{-1,0,1,2,3,4,-1,6,7,8,9,10},{-1,3,1,2,0,4,-1,9,7,8,6,10},{-1,9,1,2,0,4,-1,3,7,8,6,10}};
int order[12]={1,2,3,0,4,5,7,8,9,6,10,11};
int src[48][4],sgn[48],id[3][48][4];
template<class T> inline T fire(T a,T b,T c,T d){return (a&b)|(c&d)|((a|b)&(c|d));}
template<class T>void tick(T* old,T* nxt,int type,int* signs,T mask){
 for(int i=0;i<48;i++){
 auto v=[&](int k){return old[id[type][i][k]]^((signs[i]>>k&1)?mask:T{});};
 nxt[12+i]=fire(v(0),v(1),v(2),v(3));
 }}
double ent(B* a){
 int count[16]={};for(int x=0;x<256;x++){int y=0;for(int j:{2,5,8,11})y=y*2+a[48+j][x];count[y]++;}
 double e=0;for(double n:count)if(n)e-=n/256*log2(n/256);return e;
}
int main(int argc,char**argv){
 int batch=atoi(argv[1]);ofstream a("/dev/null"),b("vote.csv");
 a<<"seed,top,words,entropy,sensitivity,next,period6,blank4,blank24,blank30\n";
 b<<"seed,top,target,exact,stable,vote,counts\n";
 for(int seed=4700+batch;seed<4820;seed++){
 mt19937 rng(seed);int read=(seed-4700)%12;
 for(int i=0;i<48;i++){
 sgn[i]=rng()%16;int x[12];iota(x,x+12,0);shuffle(x,x+(i>=12?12:8),rng);
 for(int k=0;k<4;k++)for(int t=0;t<3;t++)id[t][i][k]=(k==3&&pred[t][i%12]>=0)?12+i/12*12+pred[t][i%12]:i/12*12+x[k];
 }
 int fan[3][60]={};
 for(int t=0;t<3;t++)for(auto&g:id[t])for(int j:g)fan[t][j]++;
 for(int j=0;j<60;j++)assert(fan[0][j]==fan[1][j]&&fan[1][j]==fan[2][j]);
 int cues[256];iota(cues,cues+256,0);shuffle(cues,cues+256,rng);
 int groups[2][48];for(int i=0;i<48;i++)groups[0][i]=groups[1][i]=i/12*12+order[i%12];
 shuffle(groups[1],groups[1]+48,rng);
 for(int t=0;t<3;t++){
 B st[2][60]={};for(int x=0;x<256;x++)for(int j=0;j<8;j++)st[0][j][x]=st[1][j][x]=x>>j&1;
 for(int k=0;k<24;k++)tick(st[k%2],st[1-k%2],t,sgn,~B{});
 int w[256]={},sens=0;set<int> words;
 for(int x=0;x<256;x++){for(int j:{2,5,8,11})w[x]=2*w[x]+st[0][48+j][x];words.insert(w[x]);}
 for(int x=0;x<256;x++)for(int j=0;j<8;j++)sens+=w[x]!=w[x^(1<<j)];
 a<<seed<<','<<t<<','<<words.size()<<','<<ent(st[0])<<','<<sens/2048.;
 B copy[2][60];memcpy(copy,st,sizeof(st));
 for(int k=1;k<=6;k++){tick(copy[(k-1)%2],copy[k%2],t,sgn,~B{});if(k==1||k==6){B diff;for(int j:{2,5,8,11})diff|=st[0][48+j]^copy[k%2][48+j];a<<','<<diff.count()/256.;}}
 for(int j=0;j<8;j++)st[0][j]=st[1][j]=B{};
 for(int k=1;k<=30;k++){tick(st[(k-1)%2],st[k%2],t,sgn,~B{});if(k==4||k==24||k==30)a<<','<<ent(st[k%2]);}
 a<<'\n';
 for(int target=0;target<16;target++)for(int size:{48})for(int sh=0;sh<(size==48?1:2);sh++){
 mt19937 g(10000*seed+target);int signs[48];copy_n(sgn,48,signs);int edits=0,group=0,prev=-1,initial=0;bool robust=false;
 int u[2][60]={};for(int j=0;j<8;j++)for(int x=0;x<4;x++)if(cues[x]>>j&1){u[0][j]|=1<<x;u[1][j]|=1<<x;}
 for(int q=0;q<=512;q++){
 if(prev<0){
 fill(u[0]+12,u[0]+60,0);
 for(int k=0;k<24;k++)tick(u[k%2],u[1-k%2],t,signs,15);
 prev=u[0][48+read]^target;robust=!prev;
 if(!prev)for(int k=1;k<=6;k++){tick(u[(k-1)%2],u[k%2],t,signs,15);robust&=u[k%2][48+read]==target;}
 }
 if(q==0)initial=prev;

 if(q==512){
 fill(u[0]+12,u[0]+60,0);
 int hist[49][4]={};
 for(int k=1;k<=48;k++){
 tick(u[(k-1)%2],u[k%2],t,signs,15);
 for(int x=0;x<4;x++)hist[k][x]=u[k%2][48+read]>>x&1;}
 bool vote=true,stablecount=true;
 for(int x=0;x<4;x++)for(int k=24;k<=43;k++){
 int n=0;for(int j=k;j<k+6;j++)n+=hist[j][x];
 vote&=(n>=4)==bool(target>>x&1);
 if(k>24)stablecount&=hist[k+5][x]==hist[k-1][x];}
 b<<seed<<','<<t<<','<<target<<','<<!prev<<','<<robust<<','<<vote<<','<<stablecount<<'\n';
 break;}
 int row=g()%4; if(prev>>row&1){
 if(edits%4==0)group=g()%(48/size);
 int loc=groups[sh][group*size+g()%size];signs[loc]^=1<<(g()%3);edits++;prev=-1;}
 }
 }
 }
 }
}
