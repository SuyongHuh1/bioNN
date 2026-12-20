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
int main(int argc,char**argv){
 Reader r;
 for(int word=0;word<64;word++){
 int y=0;for(int j=0;j<9;j++)y=r.push((word>>j&1)*15);
 assert(y==15*(__builtin_popcount(word)>=4));}
 int batch=atoi(argv[1]);ofstream b("late"+to_string(batch)+".csv");
 b<<"seed,top,target,mode,edits,exact,raw,vote,constant,blankraw,blankvote,blankconstant\n";
 for(int ii=120+batch;ii<240;ii+=8){
 int seed=ii<120?4700+ii:6000+ii-120;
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
if(t==1) for(int mode:{3})
 for(int target=0;target<16;target++)for(int size:{48})for(int sh=0;sh<(size==48?1:2);sh++){
 mt19937 g(10000*seed+target);int signs[48];copy_n(sgn,48,signs);int edits=0,group=0,prev=-1,initial=0;bool robust=false;
 int u[2][60]={};for(int j=0;j<8;j++)for(int x=0;x<4;x++)if(cues[x]>>j&1){u[0][j]|=1<<x;u[1][j]|=1<<x;}
 for(int q=0;q<=512;q++){
 if(prev<0){
 fill(u[0]+12,u[0]+60,0);
 int kmax=54, z=0;
 for(int k=1;k<=kmax;k++){
 if(k==25)for(auto &row:u)fill(row,row+8,0);
 tick(u[1-k%2],u[k%2],t,signs,15);
 if(k==54)for(auto &row:u)for(int j=0;j<8;j++)for(int x=0;x<4;x++)if(cues[x]>>j&1)row[j]|=1<<x;
 z=u[k%2][48+read];
 if(k>=49)r.push(z);
 }
 if(mode==3){r.push(0);r.push(0);z=r.push(0);}
 prev=z^target;
 }
 if(q==512){
 b<<seed<<','<<t<<','<<target<<','<<mode<<','<<edits<<','<<!prev;
 for(int blank:{0,1}){
 int h[175]={},start=blank?145:24,first=-1;
 bool raw=true,vote=true,constant=true;
 int v[2][60]={};copy_n(u[0],8,v[0]);copy_n(u[0],8,v[1]);
 for(int k=1;k<=start+27;k++){
 if(blank&&k==25)for(auto& row:v)fill(row,row+8,0);
 tick(v[1-k%2],v[k%2],t,signs,15);
 h[k]=v[k%2][48+read];int y=r.push(h[k]);
 if(k>=9){
 for(int j=0;j<4;j++){int n=0;for(int i=k-8;i<=k-3;i++)n+=h[i]>>j&1;
 assert((n>=4)==bool(y>>j&1));}
 }
 if(k>=start+8){
 if(first<0)first=y;
 constant&=first==y;raw&=h[k-3]==target;vote&=y==target;
 }}
 b<<','<<raw<<','<<vote<<','<<constant;
 }
 b<<'\n';break;}
 int row=g()%4; if(prev>>row&1){
 if(edits%4==0)group=g()%(48/size);
 int loc=groups[sh][group*size+g()%size];signs[loc]^=1<<(g()%3);edits++;prev=-1;}
 }
 }
 }
 }
}
