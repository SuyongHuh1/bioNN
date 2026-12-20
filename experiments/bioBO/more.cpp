#include "net.hpp"
using V=array<double,12>;
struct Back{
 Net& n;vector<Row> h;vector<V> p;double w[240][8];Row orig;
 Back(Net& net,B mask):n(net),h(n.d+1),p(n.d+1){
 orig=n.run(n.init,h);
 for(int l=0;l<=n.d;l++)for(int j=0;j<12;j++)p[l][j]=(h[l][j]&mask).count()/128.;
 for(int i=0;i<n.d*12;i++)for(int k=0;k<8;k++){
 int l=i/12,j=n.src[i][k];B x=h[l][j]&mask,y=h[l+1][i%12]&mask;
 w[i][k]=(double((x&y).count())+1)/(y.count()+2.)-(double((x&~y).count())+1)/(128.-y.count()+2.);
 }
 }
 V rev(int l,V d,bool scramble=false){
 V a={};for(int c=0;c<12;c++)if(d[c])for(int k=0;k<8;k++){
 int i=l*12+c,j=n.src[i][k];if(scramble)j=(j+1)%(l?12:8);
 a[j]+=w[i][k]*d[c];}
 for(int j=0;j<12;j++)a[j]=clamp(a[j],-p[l][j],1-p[l][j]);return a;
 }
};
enum {LOCAL,BL,BO,HARD,BN,COMBO,STALE,PATH,M};
struct Signals{
 double sc[240]={};int near[240]={};
 Signals(Back& b,S s,vector<Row>&h,int r,int stale,Row target,int mode){
 Net& n=b.n;int D=n.d; V v={};
 for(int j=0;j<4;j++)v[j]=int(target[j][r])-int(h[D][j][r]);
 for(int l=D-1;l>=0;l--){
 V next={};
 if(mode>=BL&&mode<=HARD&&l)next=b.rev(l,v);
 for(int j=0;j<12;j++){
 int i=l*12+j, a=0,x=0;
 for(int k=0;k<8;k++){
 int id=n.src[i][k],inv=n.inv[i]>>k&1;
 x|=(h[l][id][r]^inv)<<k;
 a|=(h[l][id][mode==STALE?stale:r]^inv)<<k;
 }
 int z=__builtin_popcount(x&s[i]);near[i]=z==1?x&~s[i]:z==2?x&s[i]:0;
 sc[i]=mode==LOCAL?1:abs(v[j]);
 if(l&&mode>=BN&&v[j]){
 int cnt=__builtin_popcount(a&s[i]);
 int mask=mode==PATH?s[i]:cnt==1?(~a&s[i]):cnt==2?(a&s[i]):0;
 while(mask){int k=__builtin_ctz(mask);mask&=mask-1;int p=n.src[i][k];
 next[p]=max(next[p],mode==COMBO?abs(v[j])*(h[l][p][r]?1.:.25):1.);}
 }
 }
 if(l&&(mode==BO||mode==HARD))for(int j=0;j<12;j++)if(!h[l][j][r])next[j]*=mode==BO?.25:0.;
 v=next;
 }
 }
 double score(int q){return (near[q/8]>>(q%8)&1)?sc[q/8]:0.;}
};
int main(int argc,char**argv){
 int D=atoi(argv[1]);string tag=argv[1];
 ofstream a("f"+tag+".csv"),f("x"+tag+".csv");
 a<<"d,seed,t,minhop,mode,fix,net,damage,signal\n";
 f<<"d,seed,t,on,hop,mode,step,need,fix,hurt,edits,trained,exact,signal,check,proposals,extra\n";
 for(int seed=4500;seed<4580;seed++){
 mt19937 g(D*100000+seed);Net n(D,g);vector<int>keys(256);iota(keys.begin(),keys.end(),0);shuffle(keys.begin(),keys.end(),g);
 B train;for(int j=0;j<128;j++)train.set(keys[j]);Back b(n,train);vector<Row> h(D+1),tmp(D+1);
 for(int t=0;t<16;t++){
 vector<int>idx(D*12);iota(idx.begin(),idx.end(),0);shuffle(idx.begin(),idx.end(),g);
 int q[4],mh=D;S s=n.init;
 for(int j=0;j<4;j++){q[j]=8*idx[j]+g()%8;toggle(s,q[j]);mh=min(mh,D-1-idx[j]/12);}
 B bad=err(b.orig,n.run(s,h));if(bad.none())continue;
 int r=g()%256;while(!bad[r])r=g()%256;int st=(r+1+g()%255)%256;
 B after[4];for(int j=0;j<4;j++){S w=s;toggle(w,q[j]);after[j]=err(b.orig,n.run(w,tmp));}
 for(int m=0;m<M;m++){
 Signals u(b,s,h,r,st,b.orig,m);double mx=0;
 for(int p:q)mx=max(mx,u.score(p));
 if(mx==0){for(auto &score:u.sc)score=1;for(int p:q)mx=max(mx,u.score(p));}
 double count=0,fix=0,net=0,damage=0;
 for(int j=0;j<4;j++)if(u.score(q[j])==mx){
 count++;fix+=!after[j][r];net+=int(bad.count())-int(after[j].count());damage+=(after[j]&~bad).count();}
 a<<D<<','<<seed<<','<<t<<','<<mh<<','<<m<<','<<fix/count<<','<<net/count<<','<<damage/count<<','<<(mx>0)<<'\n';
 }
 }
 if(D<8)continue;
 int Q=96*(D-4);
 for(int t=0;t<16;t++){
 int q=g()%Q;S teach=n.init;toggle(teach,q);Row target=n.run(teach,tmp);B bad=err(target,b.orig);
 if((bad&train).none()||(bad&~train).none())continue;
 int cue[32],stale[32],eps[32],tie[32];
 for(int j=0;j<32;j++){int key=g()%128;cue[j]=keys[key];stale[j]=keys[(key+1+g()%127)%128];eps[j]=g()%20;tie[j]=g();}
 for(int test:{0,1,9})for(int m=0;m<M;m++){
 mt19937 rs(seed*100000+D*1000+t);int proposals=0,extra=0;
 S s=n.init;int edits=0,signal=0;
 for(int j=0;j<32;j++){
 int r=cue[j];B replay;while(replay.count()<8){int p=keys[rs()%128];if(p!=r)replay.set(p);}
 Row out=n.run(s,h);
 if(err(target,out)[r]){
 Signals u(b,s,h,r,stale[j],target,m);double best=0;vector<int> pool;
 for(int i=0;i<Q/8;i++)if(u.near[i]&&u.sc[i]>best)best=u.sc[i];
 signal+=best>0;
 if(eps[j])for(int i=0;i<Q/8;i++)if(!best||u.sc[i]==best){
 int mask=u.near[i];while(mask){pool.push_back(i*8+__builtin_ctz(mask));mask&=mask-1;}}
 unsigned v=tie[j];int chosen=pool.empty()?v%Q:pool[v%pool.size()];S trial=s;toggle(trial,chosen);proposals++;
 bool accept=true;
 if(test){
 B e=err(target,n.run(trial,tmp));extra++;accept=!e[r];
 if(test==9&&accept){
 extra+=16;accept=(e&replay&~err(target,out)).none();
 }}
 if(accept){s=trial;edits++;}
 }
 if(j==0||j==7||j==31){
 B wrong=err(target,n.run(s,h));
 f<<D<<','<<seed<<','<<t<<','<<int(n.init[q/8]>>(q%8)&1)<<','<<D-1-q/96<<','<<m<<','<<j+1<<','<<(bad&~train).count()<<','<<(bad&~wrong&~train).count()<<','<<(wrong&~bad&~train).count()<<','<<edits<<','<<(wrong&train).count()<<','<<(s==teach)<<','<<signal<<','<<test<<','<<proposals<<','<<extra<<'\n';
 }
 }
 }
 }
 }
}
