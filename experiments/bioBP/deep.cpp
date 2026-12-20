#include "life.hpp"
#include "net.hpp"
int main(int argc,char**argv){
 int D=atoi(argv[1]),Q=(D-4)*96;
 cout<<"d,seed,t,mode,rest,need,fix,hurt,edits,active,exact\n";
 for(int seed=4600;seed<4680;seed++){
 mt19937 g(100000*D+seed);Net n(D,g);vector<Row> h(D+1);
 vector<int> idx(256);iota(idx.begin(),idx.end(),0);shuffle(idx.begin(),idx.end(),g);
 B test;for(int i=128;i<256;i++)test.set(idx[i]);
 Row orig=n.run(n.init,h);
 for(int t=0;t<8;t++){
 int hidden=g()%Q;S teacher=n.init;toggle(teacher,hidden);Row target=n.run(teacher,h);
 B bad=err(target,orig);if((bad&test).none()||(bad&~test).none())continue;
 int cues[512],trial[512];for(int i=0;i<512;i++){cues[i]=idx[g()%128];trial[i]=g()%Q;}
 for(int m:{SHORT,MID,LONG,GLOBAL,LOCAL,SHUFFLE,INSTANT,GI}){
 S s=n.init;vector<Life> v;mt19937 rng(7000*seed+t+100*m);int adds=0;
 for(int j=0;j<512;j++){
 int r=cues[j];Row out=n.run(s,h);bool ok=!err(out,target)[r];
 vector<int> elig(v.size());
 if(m==LOCAL||m==SHUFFLE||m==INSTANT)for(int a=0;a<(int)v.size();a++){
 int q=v[a].q,i=q/8;
 elig[a]=h[i/12+1][i%12][r]!=n.cell(i,h[i/12],s[i]^(1<<(q%8)))[r];}
 if(m==SHUFFLE)shuffle(elig.begin(),elig.end(),rng);
 int keep=0;
 for(int a=0;a<(int)v.size();a++){
 if(expire(m,v[a],ok,elig[a],rng))toggle(s,v[a].q);
 else v[keep++]=v[a];}
 v.resize(keep);
 int q=trial[j];if(!ok&&!(((s[q/8]^n.init[q/8])>>(q%8))&1)){
 toggle(s,q);v.push_back({q,m==MID?6:m==LONG?12:0});adds++;}
 }
 mt19937 rest(9000*seed+t);vector<double> u(v.size());for(auto&x:u)x=rest()/4294967296.;
 for(int ticks:{0,64,1024}){
 S result=n.init;int count=0;
 for(int a=0;a<(int)v.size();a++)if(u[a]<survive(v[a].z,ticks)){toggle(result,v[a].q);count++;}
 if(!ticks)assert(s==result);
 B wrong=err(n.run(result,h),target);
 cout<<D<<','<<seed<<','<<t<<','<<m<<','<<ticks<<','<<(bad&test).count()<<','<<(bad&~wrong&test).count()<<','<<(~bad&wrong&test).count()<<','<<adds<<','<<count<<','<<(result==teacher)<<'\n';
 }
 }
 }
 }
}
