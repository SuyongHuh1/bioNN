#include "net.hpp"
int main(int argc,char**argv){
int d=atoi(argv[1]),N=d*12;
cout<<"depth,seed,lesion,kind,power,common,ay,az,newsignal,ayhit,azhit,cells\n";
for(int seed=3600;seed<3680;seed++){
 mt19937 rng(100000*d+seed);Net n(d,rng);vector<Row> history(d+1),ref(d+1);
 Row orig=n.run(n.init,ref);vector<int>idx(N),keys(256);iota(idx.begin(),idx.end(),0);iota(keys.begin(),keys.end(),0);shuffle(idx.begin(),idx.end(),rng);shuffle(keys.begin(),keys.end(),rng);
 B tr;for(int i=0;i<128;i++)tr.set(keys[i]);vector<double> goal(N),shuffled;
 auto activity=[&](const vector<Row>&h,int i){return h[1+i/12][i%12];};
 for(int i=0;i<N;i++)goal[i]=(activity(ref,i)&tr).count()/128.;
 shuffled=goal;for(int i=0;i<N;i+=12)shuffle(shuffled.begin()+i,shuffled.begin()+i+12,rng);
 for(int lesion=0;lesion<2;lesion++){
 S damaged=n.init;
 for(int j=0;j<4;j++){
 int id=idx[j];vector<int> on,off;for(int k=0;k<8;k++)((n.init[id]>>k&1)?on:off).push_back(id*8+k);
 shuffle(on.begin(),on.end(),rng);shuffle(off.begin(),off.end(),rng);
 toggle(damaged,lesion&&j%2?off[1]:on[0]);toggle(damaged,lesion&&j%2==0?on[1]:off[0]);}
 if(lesion==2)damaged=n.init;
 Row altered=n.run(damaged,history);B bad=err(orig,altered);
 B mask;for(int j=0;j<64;j++)mask.set(keys[j]);
 double stats[2][8]={};
 for(int i=0;i<N;i++){
 int hit=damaged[i]!=n.init[i];auto &p=stats[hit];p[7]++;
 double m=0,v[8];
 for(int k=0;k<8;k++){
 int j=n.src[i][k];B x0=ref[i/12][j],x1=history[i/12][j];
 if(n.inv[i]>>k&1){x0.flip();x1.flip();}
 v[k]=(int((mask&x0&activity(ref,i)).count())-int((mask&x1&activity(history,i)).count()))/64.;
 m+=v[k]/8;p[0]+=v[k]*v[k];
 }
 p[1]+=8*m*m;
 for(int k=0;k<8;k++){
 double sign=damaged[i]>>k&1?-1:1;
 double a0=max(0.,sign*v[k]),a1=max(0.,sign*(v[k]-m));
 p[2]+=a0;p[3]+=a1;if(v[k]==0)p[4]+=a1;
 if((damaged[i]^n.init[i])>>k&1){p[5]+=a0;p[6]+=a1;}
 }
 }
 for(int h=0;h<2;h++){
 cout<<d<<','<<seed<<','<<lesion<<','<<h;for(auto v:stats[h])cout<<','<<setprecision(14)<<v;cout<<'\n';
 }
 }
}
}
