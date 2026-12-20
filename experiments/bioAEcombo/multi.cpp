#include "cell.h"
struct Layer {int a[32][4];int s[32],th[32];};
struct Wide{
 int n,D;Layer l[32];
 int eval(int adapt,int *count=nullptr){
 U x[32]={0xaaaa,0xcccc,0xf0f0,0xff00},y[32];
 for(int i=0;i<D;i++){
 auto &p=l[i];int m=i==D-1?1:n;
 for(int j=0;j<m;j++){
 auto u=p.a[j];int v=p.s[j];
 U a=x[u[0]]^-(v&1),b=x[u[1]]^-((v>>1)&1),c=x[u[2]]^-((v>>2)&1),d=x[u[3]]^-((v>>3)&1);
 U t=cell(a,b,c,d);
 if(adapt&&i<D-1){U r=~cell(~a,~b,~c,~d);p.th[j]=__builtin_popcount(t)+__builtin_popcount(r)>16;}
 y[j]=p.th[j]?U(~cell(~a,~b,~c,~d)):t;
 }
 copy_n(y,m,x);
 if(count&&i+1==D/2){
 unsigned code[16]={};for(int b=0;b<16;b++)for(int j=0;j<n;j++)code[b]|=unsigned((x[j]>>b)&1)<<j;
 sort(code,code+16);*count=unique(code,code+16)-code;}
 }
 return x[0];
 }
 void flip(int j){l[j/(4*n)].s[(j/4)%n]^=1<<(j%4);}
};

int main(int argc,char**argv){
 int id=atoi(argv[1]);ifstream in("pairs.csv");ofstream f("multi"+to_string(id)+".csv");f<<"D,r,mode,main,aux,joint,right,resetFront,resetBack,resetFirst\n";
 int D,r,t,u;while(in>>D>>r>>t>>u)if(r<128&&r%8==id){
 int n=32,k=D/2;
 mt19937 gen(119000+D*10000+r);Wide init{};init.n=n;init.D=D;
 auto randlayer=[&](Layer&l,int i){
 for(int j=0;j<n;j++){
 int a[32];iota(a,a+n,0);l.s[j]=gen()%16;
 for(int h=0;h<4;h++){swap(a[h],a[h+gen()%((i?n:4)-h)]);l.a[j][h]=a[h];}}};
 for(int i=0;i<D;i++)randlayer(init.l[i],i);
 Wide aux=init;for(int i=k;i<D;i++)randlayer(aux.l[i],i);
 for(int mode:{0,1,2,3,4,5}){
 Wide w[2]={init,aux};if(mode==5)w[1].D=k+1;
 mt19937 g(5000000+D*100000+r),h(15000000+D*100000+r);
 int a=0,bud[]={mode>=4||mode==3?2048:4096,mode>=4?2048:0},goal[]={t,u};
 vector<int> live;
 auto flip=[&](int j){w[a].flip(j);if(j<k*4*n)w[1-a].flip(j);};
 while(bud[0]+bud[1]){
 if(!bud[a])a^=1;int row=g()%16;
 for(;;){
 bud[a]--;if(!(((w[a].eval(0)^goal[a])>>row)&1))break;
 if(!bud[a]){for(int j:live)flip(j);break;}
 for(int i=int(live.size())-1;i>=0;i--)if(h()%8>=6){flip(live[i]);live[i]=live.back();live.pop_back();}
 int lo=mode==1?k*n*4:mode==2?(D-1)*n*4:0;
 int j=lo+g()%((w[a].D-1)*n*4+4-lo);flip(j);
 auto it=find(live.begin(),live.end(),j);if(it==live.end())live.push_back(j);else live.erase(it);
 }
 live.clear();a^=1;
 }
 int err=__builtin_popcount(w[0].eval(0)^t),ok=w[1].eval(0)==u;
 Wide front=w[0],back=w[0],first=w[0];first.l[0]=init.l[0];
 for(int i=0;i<D;i++)(i<k?front:back).l[i]=init.l[i];
 f<<D<<','<<r<<','<<mode<<','<<!err<<','<<ok<<','<<(!err&&ok)<<','<<16-err<<','<<(front.eval(0)==t)<<','<<(back.eval(0)==t)<<','<<(first.eval(0)==t)<<'\n';
 }
 }
}
