#include "net.hpp"
int main(int argc,char**argv){
int d=atoi(argv[1]),N=d*12;
cout<<"depth,seed,lesion,mode,step,need,fix,damage,edits,bystanders,restored,accuracy,gap\n";
for(int seed=3400;seed<3480;seed++){
 mt19937 rng(100000*d+seed);Net n(d,rng);vector<Row> history(d+1),ref(d+1);
 Row orig=n.run(n.init,ref);vector<int>idx(N),keys(256);iota(idx.begin(),idx.end(),0);iota(keys.begin(),keys.end(),0);shuffle(idx.begin(),idx.end(),rng);shuffle(keys.begin(),keys.end(),rng);
 B tr;for(int i=0;i<128;i++)tr.set(keys[i]);vector<double> goal(N),shuffled;
 auto activity=[&](const vector<Row>&h,int i){return h[1+i/12][i%12];};
 for(int i=0;i<N;i++)goal[i]=(activity(ref,i)&tr).count()/128.;
 shuffled=goal;for(int i=0;i<N;i+=12)shuffle(shuffled.begin()+i,shuffled.begin()+i+12,rng);
 for(int lesion=0;lesion<3;lesion++){
 S damaged=n.init;
 for(int j=0;j<4;j++){
 int id=idx[j];vector<int> on,off;for(int k=0;k<8;k++)((n.init[id]>>k&1)?on:off).push_back(id*8+k);
 shuffle(on.begin(),on.end(),rng);shuffle(off.begin(),off.end(),rng);
 toggle(damaged,lesion&&j%2?off[1]:on[0]);toggle(damaged,lesion&&j%2==0?on[1]:off[0]);}
 if(lesion==2)damaged=n.init;
 Row altered=n.run(damaged,history);B bad=err(orig,altered);
 B mask;for(int j=0;j<64;j++)mask.set(keys[j]);
 B half;for(int j=0;j<32;j++)half.set(keys[j]);
 array<B,64> subs;auto perm=keys;mt19937 rnd(9000*d+seed);
 for(auto &b:subs){shuffle(perm.begin(),perm.begin()+64,rnd);for(int j=0;j<32;j++)b.set(perm[j]);}
 for(string m:{"AY1","AY2","oracle","slow","hold","fixed32","vary32","equal"}){
 bool gated=m=="hold"||m=="AX"||m=="AY1"||m=="frozen",aw=m=="AW";
 S a=damaged;int edits=0;
 vector<double> f(8*N),s(8*N);
 B pre=(m=="fixed32"||m=="vary32")?half:mask;
 for(int i=0;i<N;i++)for(int k=0;k<8;k++){
   B x=ref[i/12][n.src[i][k]];if(n.inv[i]>>k&1)x.flip();
   f[i*8+k]=s[i*8+k]=(x&activity(ref,i)&pre).count()/double(pre.count());
 }
 mt19937 g(700000+d*1000+seed);uniform_real_distribution<double> u;
 for(int r=1;r<=64;r++){
   n.run(a,history); B b=m=="vary32"?subs[r-1]:pre;double denom=b.count(),gap=0;
   for(int i=0;i<N;i++){
     int l=i/12; B valid=b,y=activity(history,i);
     if(gated||aw)for(int k=0;k<8;k++){int j=n.src[i][k];valid&=~(history[l][j]^ref[l][j]);}
     for(int k=0;k<8;k++){
       int q=8*i+k;B x=history[l][n.src[i][k]];if(n.inv[i]>>k&1)x.flip();
       double z=(x&y&b).count()/denom;
       if(m=="hold"&&valid!=b){u(g);continue;}
       f[q]+=(z-f[q])*(m=="AX"?1.:.5);
       if(m!="AX"&&m!="frozen")s[q]+=(z-s[q])*(m=="equal"?.5:1./64);
       double delta=s[q]-f[q];
       if(aw)delta=(double((x&valid&activity(ref,i)).count())-(x&valid&y).count())/denom;
       if(m=="reverse")delta=-delta;
       gap+=abs(delta);
       if(u(g)<(m=="slow"?.0024:.12)*abs(delta)&&(m!="oracle"||damaged[i]!=n.init[i])&&(!gated||valid==b)&&bool((a[i]>>k)&1)!=(delta>0)){toggle(a,q);edits++;}
     }
   }
   if(r!=8&&r!=32&&r!=64)continue;
   B wrong=err(n.run(a,history),orig);int by=0,rest=0;
   for(int i=0;i<N;i++){by+=a[i]!=damaged[i]&&damaged[i]==n.init[i];rest+=damaged[i]!=n.init[i]&&a[i]==n.init[i];}
   cout<<d<<','<<seed<<','<<lesion<<','<<m<<','<<r<<','<<(bad&~tr).count()<<','<<(bad&~wrong&~tr).count()<<','<<(wrong&~bad&~tr).count()<<','<<edits<<','<<by<<','<<rest<<','<<1-(wrong&~tr).count()/128.<<','<<gap/(8*N)<<'\n';
 }
 }
 }
}
}
