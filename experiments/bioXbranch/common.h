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
// Four parallel independent cases packed in four bits. Contacts inverted by ^15.
struct Reader{
 int d[5]={},a[6]={},p[3]={},out=0;
 int push(int x){
 int y=out;
 out=fire(p[0],p[1],p[2],15);
 p[0]=fire(a[0],15^a[5],0,0);
 p[1]=fire(a[1],a[4],0,0);
 p[2]=fire(15^a[2],a[3],0,0);
 auto trio=[&](int i,int u,int v,int w){
 a[i]=fire(u,v,w,15);a[i+1]=fire(u,v,w,0);a[i+2]=fire(u^15,v^15,w^15,15);};
 trio(0,x,d[0],d[1]);trio(3,d[2],d[3],d[4]);
 for(int i=4;i>=0;i--)d[i]=fire(i?d[i-1]:x,15,0,0);
 return y;
 }
};
int readout, cue[8];
void init(int seed){
 mt19937 rng(seed);int read=(seed-4700)%12;
 for(int i=0;i<48;i++){
 sgn[i]=rng()%16;int x[12];iota(x,x+12,0);shuffle(x,x+(i>=12?12:8),rng);
 for(int k=0;k<4;k++)for(int t=0;t<3;t++)id[t][i][k]=(k==3&&pred[t][i%12]>=0)?12+i/12*12+pred[t][i%12]:i/12*12+x[k];
 }
 int fan[3][60]={};
 for(int t=0;t<3;t++)for(auto&g:id[t])for(int j:g)fan[t][j]++;
 for(int j=0;j<60;j++)assert(fan[0][j]==fan[1][j]&&fan[1][j]==fan[2][j]);
 int cues[256];iota(cues,cues+256,0);shuffle(cues,cues+256,rng);
readout=48+read;
for(int j=0;j<8;j++){cue[j]=0;for(int x=0;x<4;x++)cue[j]|=((cues[x]>>j)&1)<<x;}
}
using S=array<int,60>;
struct Net{
 S states[2]={};int k=0;
 Net(){for(auto &a:states)copy_n(cue,8,a.begin());}
 S& now(){return states[k%2];}
 void step(){if(k==24)for(auto &a:states)fill_n(a.begin(),8,0);
 tick(now().data(),states[1-k%2].data(),1,sgn,15);k++;}
 void until(int n){while(k<n)step();}
};
int vote(int *h){Reader r;for(int j=0;j<6;j++)r.push(h[j]);r.push(0);r.push(0);return r.push(0);}
