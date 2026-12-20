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
 int id=atoi(argv[1]);ifstream in("targets.csv");ofstream f("wide"+to_string(id)+".csv");f<<"D,r,n,adapt,before,mid,right,exact\n";
 int D,r,t;while(in>>D>>r>>t)if(r<128&&r%8==id)for(int n:{4,16,32}){
 mt19937 gen(119000+D*10000+r);Wide init{};init.n=n;init.D=D;
 for(int i=0;i<D;i++)for(int j=0;j<n;j++){
 auto &l=init.l[i];int u[32];iota(u,u+n,0);l.s[j]=gen()%16;
 for(int h=0;h<4;h++){swap(u[h],u[h+gen()%((i?n:4)-h)]);l.a[j][h]=u[h];}}
 for(int adapt:{0,1}){
 Wide w=init;int before,mid,ans=w.eval(adapt,&before);mt19937 g(5000000+D*100000+r),h(15000000+D*100000+r);
 int row=-1;vector<int> live;
 for(int q=0;q<4096;q++){
 if(row<0)row=g()%16;
 if(!((ans^t)>>row&1)){live.clear();row=-1;continue;}
 if(q==4095)break;
 for(int k=int(live.size())-1;k>=0;k--)if(h()%8>=6){w.flip(live[k]);live[k]=live.back();live.pop_back();}
 int j=g()%((D-1)*n*4+4);w.flip(j);auto it=find(live.begin(),live.end(),j);if(it==live.end())live.push_back(j);else live.erase(it);
 ans=w.eval(0);
 }
 for(int j:live)w.flip(j);ans=w.eval(0,&mid);
 f<<D<<','<<r<<','<<n<<','<<adapt<<','<<before<<','<<mid<<','<<16-__builtin_popcount(ans^t)<<','<<(ans==t)<<'\n';
 }
 }
}
