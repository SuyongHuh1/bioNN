#include "net.hpp"
int main(int argc,char**argv){
int d=atoi(argv[1]),N=d*12;
cout<<"depth,seed,lesion,mode,step,need,fix,damage,edits,bystanders,restored,condition,fill,offEdits,firstCell,firstContact,mass\n";
for(int seed=3500;seed<3580;seed++){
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
 for(string cond:{"fixed64","fixed32","vary32"}){
 int budget[65]={};
 for(string m:{"AZ","AY2","quarter","matched"}){
 S a=damaged;int edits=0,off=0,fill=0;
 bool match=m=="matched",az=m=="AZ";
 vector<double> f(8*N),s(8*N),w(8*N);
 B pre=cond=="fixed64"?mask:half;
 for(int i=0;i<N;i++)for(int k=0;k<8;k++){
 B x=ref[i/12][n.src[i][k]];if(n.inv[i]>>k&1)x.flip();
 f[i*8+k]=s[i*8+k]=(x&activity(ref,i)&pre).count()/double(pre.count());
 }
 mt19937 g(700000+d*1000+seed);uniform_real_distribution<double> u;
 double hit=0,contact=0,total=0;
 for(int r=1;r<=64;r++){
 n.run(a,history);B b=cond=="vary32"?subs[r-1]:pre;double denom=b.count();
 int before=edits;
 auto flip=[&](int q){off+=damaged[q/8]==n.init[q/8];toggle(a,q);edits++;};
 for(int i=0;i<N;i++){
 B y=activity(history,i);double mean=0;
 for(int k=0;k<8;k++){
 int q=8*i+k;B x=history[i/12][n.src[i][k]];if(n.inv[i]>>k&1)x.flip();
 double z=(x&y&b).count()/denom;
 f[q]+=(z-f[q])*.5;s[q]+=(z-s[q])/64;
 w[q]=s[q]-f[q];mean+=w[q]/8;
 }
 for(int k=0;k<8;k++){
 int q=8*i+k;double delta=w[q]-(az?mean:0.);
 double p=bool((a[i]>>k)&1)!=(delta>0)?abs(delta):0;
 w[q]=p;
 if(r==1){total+=p;if(damaged[i]!=n.init[i])hit+=p;if(((damaged[i]^n.init[i])>>k)&1)contact+=p;}
 if(!match&&u(g)<(m=="quarter"?.03:.12)*p)flip(q);
 }
 }
 if(az)budget[r]=edits-before;
 if(match){
 for(int j=0;j<budget[r];j++){
 double sum=0;for(double v:w)if(v>0)sum+=v;
 int q=0;
 if(sum>0){double pick=sum*u(g);for(int z=0;z<8*N;z++)if(w[z]>0){q=z;pick-=w[z];if(pick<0)break;}}
 else{fill++;do q=g()%(8*N);while(w[q]<0);}
 flip(q);w[q]=-1;
 }}
 if(r!=8&&r!=32&&r!=64)continue;
 B wrong=err(n.run(a,history),orig);int by=0,rest=0;
 for(int i=0;i<N;i++){by+=a[i]!=damaged[i]&&damaged[i]==n.init[i];rest+=damaged[i]!=n.init[i]&&a[i]==n.init[i];}
 cout<<d<<','<<seed<<','<<lesion<<','<<m<<','<<r<<','<<(bad&~tr).count()<<','<<(bad&~wrong&~tr).count()<<','<<(wrong&~bad&~tr).count()<<','<<edits<<','<<by<<','<<rest<<','<<cond<<','<<fill<<','<<off<<','<<hit<<','<<contact<<','<<total<<'\n';
 }
 }
 }
 }
}
}
