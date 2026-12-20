#include<bits/stdc++.h>
using namespace std;
#include "net.h"
struct S{
 int x[4][128]={},t=0;
 float s[128][8]={},p[128][8]={},h[128]={};
 void step(const Net& n,int m,int task,int cue,int target,bool learn){
 int* y=x[t%4];
 for(int i=0;i<128;i++){
 int j=n.port[i],v=j%2?target:cue;
 float sum=0;int a[8];
 for(int k=0;k<8;k++){auto e=n.e[i][k];a[k]=x[(t+4-e.d)%4][e.j];if(a[k])sum+=n.sign[e.j]*(1+.70f*s[i][k]);}
 y[i]=j<16&&v!=-1?(v==-2?0:n.pat[task][j%2][j/2]^v):sum>=n.th[i]-.5f;
 if(!learn)continue;
 for(int k=0;k<8;k++){
 float& b=s[i][k];float& l=p[i][k];float u=a[k];
 if(m==1||m==2){u=m==1?l:l*u;l+=.25f*(a[k]-l);}
 if(m==3)u*=h[i];
 b*=m==4?(.9986471129f+.0013528871f*abs(b)):.9986471129f;
 if(y[i])b+=.025f*(n.sign[n.e[i][k].j]*(2*u-1)-b);
 }
 if(m==3)h[i]+=.25f*(y[i]-h[i]);
 }t++;}
 void rest(int m,int r){
 t=0;memset(x,0,sizeof x);memset(p,0,sizeof p);memset(h,0,sizeof h);
 float z=exp2f(-r/512.f);
 for(auto &a:s)for(float&b:a){
 if(m==4)for(int j=0;j<r;j++)b*=.9986471129f+.0013528871f*abs(b);
 else b*=z;
 }}
};
void prime(S& z,const Net&n,int m,int h,int gap,bool l){
 for(int t=0;t<4+gap;t++)z.step(n,m,1,t<4?h:-1,t<4?-2:-1,l);
}
void train(S &z,const Net& n,int m,int gap,int rev,int task,int d,int a){
 int h=a/2,b=a%2;
 prime(z,n,m,h,gap,true);
 for(int t=0;t<12+d;t++)z.step(n,m,0,t<6?b:-1,t>=d&&t<d+6?b^rev^(h*task):-1,true);
}
struct Score{double early=0,late=0;};
Score test(S z,const Net&n,int m,int gap,int rev,int task,int dt,int rest){
 z.rest(m,rest);Score q;
 for(int a=0;a<4;a++){
 S u=z;int h=a/2,b=a%2;prime(u,n,m,h,gap,false);
 for(int t=0;t<10+dt;t++){
 u.step(n,m,0,t<6?b:-1,-1,false);
 if(t<2)continue;
 for(int j=0;j<8;j++){
 bool hit=u.x[(u.t-1)%4][n.idx[2*j+1]]==(n.pat[0][1][j]^rev^b^(task*h));
 if(t<10)q.early+=hit/256.;
 if(t>=2+dt)q.late+=hit/256.;
 }}}
 return q;
}
int depth(Net&n,int gap,ostream&g,int seed,int loc){
 int h[128],d[128];for(int i=0;i<128;i++)h[i]=d[i]=(i<16&&i%2==0)?0:999;
 for(int b=0;b<128;b++)for(int i=0;i<128;i++)for(auto e:n.e[i]){h[i]=min(h[i],h[e.j]+1);d[i]=min(d[i],d[e.j]+e.d);}
 int ds[8];
 for(int j=0;j<8;j++)ds[j]=d[n.idx[2*j+1]];
 sort(ds,ds+8);assert(ds[4]<20);
 for(int c=0;c<2;c++){
 S a,b;prime(a,n,0,c,gap,false);b=a;int first[8];fill(first,first+8,-1);
 for(int t=0;t<24;t++){
 a.step(n,0,0,t<6?0:-1,-1,false);b.step(n,0,0,t<6?1:-1,-1,false);
 for(int j=0;j<8;j++){int i=n.idx[2*j+1];if(first[j]<0&&a.x[(a.t-1)%4][i]!=b.x[(b.t-1)%4][i])first[j]=t;}
 }
 for(int j=0;j<8;j++){int i=n.idx[2*j+1];assert(first[j]<0||first[j]>=d[i]);
 g<<seed<<','<<loc<<','<<gap<<','<<c<<','<<j<<','<<h[i]<<','<<d[i]<<','<<first[j]<<'\n';}}
 return ds[4];
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("run"+to_string(id)+".csv"),g("path"+to_string(id)+".csv");
 f<<setprecision(12)<<"seed,loc,gap,d,m,task,rev,one,four,full,late,rest512,idle,old,newacc\n";
 g<<"seed,loc,gap,c,j,hops,delay,first\n";
 for(int seed=16000+id;seed<16256;seed+=8){
 mt19937 gen(seed+4182);int order[20][4];for(auto&a:order){iota(a,a+4,0);shuffle(a,a+4,gen);}
 for(int loc:{0,32,64})for(int gap:{0,8}){
 if(gap&&loc)continue;
 Net n(seed,0);
 for(int j=1;j<16;j+=2)swap(n.idx[j],n.idx[j+loc]);
 for(int i=0;i<128;i++)n.port[n.idx[i]]=i;
 int dt=depth(n,gap,g,seed,loc);
 Net other=n;swap(other.pat[0],other.pat[1]);
 for(int d:{0,dt})for(int m=0;m<5;m++)for(int task:{0,1})for(int rev:{0,1}){
 if(gap&&d)continue;
 S z;double one=0,four=0;
 for(int j=0;j<16;j++){
 for(int a:order[j])train(z,n,m,gap,rev,task,d,a);
 if(j==0||j==3)(j?four:one)=test(z,n,m,gap,rev,task,0,64).early;}
 auto q=test(z,n,m,gap,rev,task,dt,64);
 double r=test(z,n,m,gap,rev,task,0,512).early;
 double idle=test(z,n,m,gap,rev,task,0,64+16*(16+d+gap)).early;
 for(int j=16;j<20;j++)for(int a:order[j])train(z,other,m,gap,rev^1,task,d,a);
 f<<seed<<','<<loc<<','<<gap<<','<<d<<','<<m<<','<<task<<','<<rev<<','<<one<<','<<four<<','<<q.early<<','<<q.late<<','<<r<<','<<idle<<','<<test(z,n,m,gap,rev,task,0,64).early<<','<<test(z,other,m,gap,rev^1,task,0,64).early<<'\n';
 }
 }}return 0;}
