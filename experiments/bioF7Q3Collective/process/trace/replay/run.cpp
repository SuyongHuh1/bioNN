#include "core.hpp"
using Paths=vector<Path>;
int mask(NetRun&b,const Paths&t){
 int n=0;for(int i=0;i<21;i++)n|=b.walk(t[i],0,120)<<i;return n;
}
void lap(NetRun&b,const Paths&t,int n=1){
 for(auto&p:t)for(int i=0;i<n;i++){b.trainPath(p);b.finish();}
}
void mechanism(int seed,NetRun b,const Paths&t){
 auto a=b;lap(a,t,2);lap(b,t);auto d=b;lap(d,t);
 cout<<seed<<','<<mask(b,t);
 for(int k=0;k<5;k++){
    double sum=0;int count=0;
    auto diff=[&](float x,float y){sum+=abs(x-y);count+=x!=y;};
    auto &u=b.m.base,&v=d.m.base;
    if(k==0)for(int i=0;i<576;i++)diff(u.u[i],v.u[i]);
    if(k==1)for(int i=0;i<1344;i++)diff(u.W[i],v.W[i]);
    if(k==2)for(int i=0;i<84;i++)for(int j=0;j<4;j++)diff(u.m[i].c[j],v.m[i].c[j]);
    if(k>=3)for(int i=0;i<1372;i++)if((i%49==48)==(k==4))diff(b.aux(i),d.aux(i));
    cout<<','<<count<<','<<sum;
 }
 for(int m=0;m<32;m++){
    auto h=a;
    if(m&1)h.m.base.u=d.m.base.u;
    if(m&2)h.m.base.W=d.m.base.W;
    if(m&4)h.m.base.m=d.m.base.m;
    for(int i=0;i<1372;i++)if(m&(i%49==48?16:8))h.aux(i)=d.aux(i);
    int y=mask(h,t);if(m==31)assert(y==mask(d,t));
    cout<<','<<y;
 }
 for(int mode=0;mode<3;mode++){
    auto h=b;
    for(auto&p:t){
      h.begin();h.context=p.c;h.symbol=p.g;h.prepare(p.g);
      if(mode==1)for(int j=0;j<96;j++)h.present(p.a(j),p.g,p.at(j+1));
      if(mode!=2)for(int j=0;j<5;j++)h.night();
      if(mode==2)for(int i=1;i<=40;i++){
        State z{};for(int j=0;j<12;j++)h.teach(p.a(j),p.g,p.at(j+1),z);
        if(i%10==0)h.sleepLocal();
      }
      h.finish();
    }
    cout<<','<<mask(h,t);
 }
 cout<<'\n';
}
#include "later.hpp"
int main(int argc,char**argv){
 gate='K';int q;Limits cut{};while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50&&argc==4);
 for(int seed=atoi(argv[2]);seed<=atoi(argv[3]);seed++){
    Task t(seed,0);t.base=Analog(seed,settings(),3);NetRun b(t,'K',cut);
    #include "paths.inc"
    if(*argv[1]=='1')mechanism(seed,b,tasks);
    else later(*argv[1],seed,b,tasks);
 }
}
