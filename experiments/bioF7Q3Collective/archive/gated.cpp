#include "gated.hpp"
int main(int argc,char**argv){
int first=atoi(argv[1]),N=atoi(argv[2]),groups=atoi(argv[3]);
double total[6][3][6]={}; int n=0;
for(int seed=first;seed<first+N;seed++){
Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

protect=false;Net base(12,7,seed,k);
for(int t=0;t<8;t++)for(int g=0;g<6;g++)for(int a=0;a<12;a++)base.event(a,g,(g+(a/6)*groups)%4);
for(int a:{0,1,2,3,6,7,8,9})base.event(a,6,1);
for(int t=0;t<20;t++)base.night();
bool ok=true;for(int a:{0,1,2,3,4,10})ok&=base.ask(a,6)==1;if(!ok)continue;n++;
for(int method=0;method<6;method++)for(int s=0;s<3;s++){
Net m=base;int count=0;bool seen[12]={};float E[48]={};
if(method)m.k.lr=0;
for(int j=0;j<12;j++){
int a=j%(s==0?1:s==1?2:4);
if(method&&(!seen[a]||method==1)){
 float x[4];if(m.said(a,6,x)==1){seen[a]=true;count++;for(int d=0;d<48;d++)E[d]+=m.u[a*48+d];}}
m.event(a,6,2);}
if(method&&count>=(method>=3?3:1)){
float h=method==3?.1:method==5?.4:.2;
for(int d=0;d<48;d++){m.W[25*48+d]-=h*E[d];m.W[26*48+d]+=h*E[d];}}
bool b=m.ask(4,6)==(s==2?2:1),c=m.ask(10,6)==1,own=true;
for(int a=0;a<(s==0?1:s==1?2:4);a++)own&=m.ask(a,6)==2;
double* r=total[method][s];r[0]+=b;r[1]+=c;r[2]+=own;r[3]+=b&&c&&own;
protect=true;m.k.lr=.1;for(int j=0;j<5;j++)m.night();
bool own5=true;for(int a=0;a<(s==0?1:s==1?2:4);a++)own5&=m.ask(a,6)==2;r[4]+=own5&&m.ask(4,6)==(s==2?2:1)&&m.ask(10,6)==1&&m.ask(0,6)==2;
}}
cout<<n<<endl;
for(auto &p:total){for(auto &q:p){for(int i=0;i<5;i++)cout<<q[i]<<" ";cout<<"| ";}cout<<endl;}}
