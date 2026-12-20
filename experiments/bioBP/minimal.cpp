#include "life.hpp"
#include "net.hpp"
int main(int argc,char**argv){
 int D=atoi(argv[1]),Q=(D-4)*96;
 cout<<"d,seed,t,mode,step,need,fix,hurt,edits,active,exact\n";
 for(int seed=4600;seed<4680;seed++){
 mt19937 g(100000*D+seed);Net n(D,g);vector<Row> h(D+1);
 vector<int> idx(256);iota(idx.begin(),idx.end(),0);shuffle(idx.begin(),idx.end(),g);
 B test;for(int i=128;i<256;i++)test.set(idx[i]);
 Row orig=n.run(n.init,h);
 for(int t=0;t<8;t++){
 int hidden=g()%Q;S teacher=n.init;toggle(teacher,hidden);Row target=n.run(teacher,h);
 B bad=err(target,orig);if((bad&test).none()||(bad&~test).none())continue;
 int cues[512],trial[512];for(int i=0;i<512;i++){cues[i]=idx[g()%128];trial[i]=g()%Q;}

 for(int m:{0,1}){
 S s=n.init;mt19937 rng(3991*seed+t);int edits=0;
 geometric_distribution<int> skip(1./Q);
 for(int j=0;j<512;j++){
 int r=cues[j]; Row out=n.run(s,h);
 if(err(out,target)[r]){
 if(m==0){toggle(s,trial[j]);edits++;}
 else for(int q=skip(rng);q<Q;q+=1+skip(rng)){toggle(s,q);edits++;}
 }
 if(j==127||j==511){
 B wrong=err(n.run(s,h),target);int count=0;
 for(int i=0;i<12*D;i++)count+=__builtin_popcount(s[i]^n.init[i]);
 cout<<D<<','<<seed<<','<<t<<','<<m<<','<<j+1<<','<<(bad&test).count()<<','<<(bad&~wrong&test).count()<<','<<(~bad&wrong&test).count()<<','<<edits<<','<<count<<','<<(s==teacher)<<'\n';
 }
 }
 }
 }
 }
}
