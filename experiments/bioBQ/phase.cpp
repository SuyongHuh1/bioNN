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
 int batch=atoi(argv[1]);ofstream a("phase.csv");
a<<"seed,top,late,stable,variable,period6,stablebits,anybits,countcode,sliding\n";
for(int seed=4700;seed<4820;seed++){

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

 for(int j=0;j<8;j++)st[0][j]=st[1][j]=B{};
 for(int k=0;k<120;k++)tick(st[k%2],st[1-k%2],t,sgn,~B{});
 int hist[25][4][256]={};int counts[4][256]={};B base[60],diff[60],p6;copy_n(st[0],60,base);
 for(int k=1;k<=24;k++){
 tick(st[(k-1)%2],st[k%2],t,sgn,~B{});
 int r=0;for(int j:{2,5,8,11}){for(int x=0;x<256;x++){hist[k][r][x]=st[k%2][48+j][x];if(k<=6)counts[r][x]+=hist[k][r][x];}r++;diff[j]|=base[48+j]^st[k%2][48+j];if(k==6)p6|=diff[0]|(base[48+j]^st[k%2][48+j]);}
 }
 B change;int stable=0,any=0;
 for(int j:{2,5,8,11}){
 change|=diff[j];auto b=base[48+j];if(b.any()&&!b.all()){any++;stable+=diff[j].none();}}
 int cc=0;bool same=true;for(int k=7;k<=24;k++)for(int r=0;r<4;r++)for(int x=0;x<256;x++)same&=hist[k][r][x]==hist[k-6][r][x];for(auto& row:counts)cc|=*max_element(row,row+256)!=*min_element(row,row+256);a<<seed<<','<<t<<','<<ent(base)<<','<<(any&&change.none())<<','<<change.count()/256.<<','<<p6.count()/256.<<','<<stable<<','<<any<<','<<cc<<','<<(cc&&same)<<'\n';
 }}}
