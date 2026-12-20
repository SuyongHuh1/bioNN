#include "net.hpp"
int main(){
cout<<"d,seed,layer,cell,k,on,harm,local,m,events,p1,p8,p32,cover8,unique8\n";
for(int d:{1,4,8,12,20})for(int seed=4100;seed<4180;seed++){
 mt19937 g(100000*d+seed);Net n(d,g);vector<Row> h(d+1),tmp(d+1);Row orig=n.run(n.init,h);
 for(int l=0;l<d;l++){
 int i=12*l+g()%12;
 for(int k=0;k<8;k++){
 int on=n.init[i]>>k&1;
 B x=h[l][n.src[i][k]];if(n.inv[i]>>k&1)x.flip();
 B active=on?(x&h[l+1][i%12]):B(),once,twice;
 for(int j=0;j<8;j++)if(j!=k&&(n.init[i]>>j&1)){
 B u=h[l][n.src[i][j]];if(n.inv[i]>>j&1)u.flip();twice|=once&u;once|=u;}
 B near=x&once&~twice;
 auto summarize=[&](B z){array<double,8> p;for(int j=0;j<8;j++)p[j]=(1.+(z&n.base[j]).count())/(2.+z.count());return p;};
 auto pa=summarize(active),pn=summarize(near);
 S a=n.init;toggle(a,i*8+k);B bad=err(orig,n.run(a,tmp));
 assert((tmp[l+1][i%12]^h[l+1][i%12])==near&& (bad&~near).none());
 for(int m=0;m<3;m++){
 double total=0,p=0,cover=0,uniq=0;
 for(int r=0;r<256;r++){
 double prob=1;for(int j=0;j<8;j++){double b=m==0?.5:m==1?pa[j]:pn[j];prob*=r>>j&1?b:1-b;}
 total+=prob;double found=1-pow(1-prob,8);uniq+=found;
 if(bad[r]){p+=prob;cover+=found;}
 }
 assert(abs(total-1)<1e-9);
 cout<<setprecision(12)<<d<<','<<seed<<','<<l+1<<','<<i<<','<<k<<','<<on<<','<<bad.count()<<','<<near.count()<<','<<m<<','<<(m==1?active.count():m==2?near.count():0)<<','<<p<<','<<1-pow(1-p,8)<<','<<1-pow(1-p,32)<<','<<cover/max(1ul,bad.count())<<','<<uniq<<'\n';
 }
 }
 }
}
}
