#include "core.hpp"

int main(){
for(int noise:{0,1})for(int sh:{0,20}){
double tot[14]={};for(int seed=1;seed<=1000;seed++){
Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

k.shock=sh;if(noise)k.bias=.12,k.vg=.05,k.slip=.1,k.readb=1;
Net m(6,7,seed,k);
auto similarity=[&](){double z=0;for(int i=0;i<6;i++)for(int j=0;j<i;j++){double a=0,b=0,c=0;for(int d=0;d<48;d++){double x=m.u[i*48+d],y=m.u[j*48+d];a+=x*x;b+=y*y;c+=x*y;}z+=c/sqrt(a*b)*(i/3==j/3?1./6:-1./9);}return z;};
tot[0]+=similarity();
for(int t=0;t<8;t++)for(int g=0;g<6;g++)for(int a=0;a<6;a++)m.event(a,g,(g+a/3)%4);
double s=similarity();tot[1]+=s;
m.event(0,6,1);bool formed=m.m[6].best()==1&&m.ask(0,6)==1;
for(int j=0;j<20;j++)m.night();
bool con=m.m[6].gone&&m.ask(0,6)==1;bool tr=m.ask(1,6)==1;
float x[4];m.logits(2,6,x,true);m.soft(x);bool hi=x[1]>.5;
bool prior=m.ask(1,6)==1; m.event(2,6,3);bool stable=m.ask(1,6)==1;bool ex=m.ask(2,6)==3&&m.said(2,6,x)!=3;
bool keep=true;int n=13;for(int j=1;j<=12;j++){m.event(0,6,2);if(m.ask(1,6)==2)n=min(j,n);bool h=m.ask(2,6)==3;keep&=h;ex&=h;}
bool change=m.ask(1,6)==2;
int l=2;for(double v:{double(formed),double(con),double(tr),double(hi),double(ex),double(change),double(n),double(formed&&con&&tr&&hi&&ex&&change&&s>.1),double(keep),double(prior&&stable),double(prior&&stable&&change&&ex&&con&&hi&&s>.1),double(hi&&prior&&!stable)})tot[l++]+=v;
}cout<<noise<<" "<<sh<<" ";for(double t:tot)cout<<t/1000<<" ";cout<<endl;}}
