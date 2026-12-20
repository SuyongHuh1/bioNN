#include "net.hpp"
using V=array<double,12>;
struct Back{
 Net& n;vector<Row> h;vector<V> p;double w[240][8];Row orig;
 Back(Net& net):n(net),h(n.d+1),p(n.d+1){
 orig=n.run(n.init,h);
 for(int l=0;l<=n.d;l++)for(int j=0;j<12;j++)p[l][j]=h[l][j].count()/256.;
 for(int i=0;i<n.d*12;i++)for(int k=0;k<8;k++){
 int l=i/12,j=n.src[i][k];B x=h[l][j],y=h[l+1][i%12];
 w[i][k]=(double((x&y).count())+1)/(y.count()+2.)-(double((x&~y).count())+1)/(256.-y.count()+2.);
 }
 }
 V rev(int l,V d,int scramble=0){
 V a={};for(int c=0;c<12;c++)if(d[c])for(int k=0;k<8;k++){
 int i=l*12+c,j=n.src[i][k];if(scramble==3&&!(n.init[i]>>k&1))continue;if(scramble==1)j=(j+1)%(l?12:8);
 a[j]+=w[i][k]*d[c]*(scramble==2?.5:1.);}
 for(int j=0;j<12;j++)a[j]=clamp(a[j],-p[l][j],1-p[l][j]);return a;
 }
 V cue(int i,B event,int scramble=0){
 int l=i/12;V d={};if(event.none())return d;
 for(int k=0;k<8;k++){
 int j=n.src[i][k];d[j]=((h[l][j]&event).count()+2*p[l][j])/(event.count()+2.)-p[l][j];}
 while(l>0){l--;d=rev(l,d,scramble);}return d;
 }
};
double mass(V d,B bad){
 double a[256]={1};
 for(int j=0;j<8;j++)for(int r=0;r<(1<<j);r++){
 a[r+(1<<j)]=a[r]*(.5+d[j]);a[r]*=.5-d[j];}
 double t=0;for(int r=0;r<256;r++)if(bad[r])t+=a[r];return t;
}
int main(){
 ofstream f("r2.csv"),c("c2.csv");
 f<<"d,seed,layer,k,local,harm,random,single,joint,shift,global,half,enabled,dev\n";c<<"d,seed,trial,harm,mode,fix,net,newerr,last\n";
 for(int D:{1,4,8,12,20})for(int seed=4300;seed<4380;seed++){
 mt19937 rng(D*100000+seed);Net n(D,rng);Back b(n);vector<Row> tmp(D+1);
 for(int l=0;l<D;l++){
 int i=l*12+rng()%12;B y=b.h[l+1][i%12];V single[8];
 for(int k=0;k<8;k++)single[k]=b.cue(i,y^n.cell(i,b.h[l],n.init[i]^(1<<k)));
 for(int K:{1,2,4}){
 vector<int> masks;for(int m=1;m<256;m++)if(__builtin_popcount(m)==K)masks.push_back(m);shuffle(masks.begin(),masks.end(),rng);
 for(int z=0;z<8;z++){
 int m=masks[z];S s=n.init;s[i]^=m;
 B e=y^n.cell(i,b.h[l],s[i]);B bad=err(n.run(s,tmp),b.orig);assert((bad&~e).none());
 double base=bad.count()/256.,sum=0,local=0,shift=0,ref=0;
 if(bad.any()){
 for(int j=0;j<8;j++)if((m>>j)&1)sum+=mass(single[j],bad)/K;
 local=mass(b.cue(i,e),bad);shift=mass(b.cue(i,e,true),bad);
 V d={};for(int j=0;j<8;j++)d[j]=((e&n.base[j]).count()+1.)/(2.+e.count())-.5;
 ref=mass(d,bad);
 if(l==0)assert(abs(local-ref)<1e-9);
 if(K==1)assert(abs(local-sum)<1e-9);}
 f<<setprecision(12)<<D<<','<<seed<<','<<l+1<<','<<K<<','<<e.count()<<','<<bad.count()<<','<<base<<','<<sum<<','<<local<<','<<shift<<','<<ref<<','<<mass(b.cue(i,e,2),bad)<<','<<mass(b.cue(i,e,3),bad)<<','<<[&](){double z=0;for(double x:b.cue(i,e))z+=abs(x);return z/8;}()<<'\n';
 }}}
 for(int t=0;t<8;t++){
 vector<int> idx(12*D);iota(idx.begin(),idx.end(),0);shuffle(idx.begin(),idx.end(),rng);int k[4];S s=n.init;
 for(int j=0;j<4;j++){k[j]=rng()%8;s[idx[j]]^=1<<k[j];}
 Row out=n.run(s,tmp);B bad=err(out,b.orig);if(bad.none())continue;
 int r=rng()%256;while(!bad[r])r=rng()%256;
 vector<V> sig(D+1);for(int j=0;j<4;j++)sig[D][j]=int(b.orig[j][r])-int(out[j][r]);
 for(int l=D-1;l>=0;l--)sig[l]=b.rev(l,sig[l+1]);
 vector<V> sh=sig;for(int l=D-1;l>=0;l--)sh[l]=b.rev(l,sh[l+1],1);
 bool last=false;
 double score[7][4],fix[4],net[4],extra[4];
 for(int j=0;j<4;j++){
 int i=idx[j],l=i/12,h=i%12;S a=s;a[i]^=1<<k[j];
 double delta=int(n.cell(i,tmp[l],a[i])[r])-int(tmp[l+1][h][r]);
 double v=sig[l+1][h];score[0][j]=0;score[1][j]=abs(delta);score[2][j]=abs(v);score[3][j]=abs(v*delta);score[4][j]=v*delta;score[5][j]=(l+1)*abs(delta);score[6][j]=abs(sh[l+1][h]*delta);last|=l==D-1;
 vector<Row> h2(D+1);B after=err(n.run(a,h2),b.orig);
 fix[j]=!after[r];net[j]=int(bad.count())-int(after.count());extra[j]=(after&~bad).count();}
 for(int m=0;m<7;m++){
 double mx=*max_element(score[m],score[m]+4),cnt=0,a=0,x=0,z=0;
 for(int j=0;j<4;j++)if(abs(score[m][j]-mx)<1e-12){cnt++;a+=fix[j];x+=net[j];z+=extra[j];}
 c<<D<<','<<seed<<','<<t<<','<<bad.count()<<','<<m<<','<<a/cnt<<','<<x/cnt<<','<<z/cnt<<','<<last<<'\n';}
 }
 }
}
