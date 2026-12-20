#include "net.hpp"
int main(int argc,char**argv){
int d=atoi(argv[1]),N=d*12;
cout<<"depth,seed,lesion,mode,need,fix,damage,edits,bystanders,restored,accuracy\n";
for(int seed=3200;seed<3280;seed++){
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
 for(string m:{"AW","rate","b4","b8","b16","b32","b64"}){
 int block=m[0]=='b'?stoi(m.substr(1)):0;
 vector<B> masks;
 vector<array<int,8>> store;
 if(block)for(int j=0;j<64;j+=block){
   B w;for(int q=j;q<j+block;q++)w.set(keys[q]);masks.push_back(w);
   for(int i=0;i<N;i++){
    array<int,8> rec{};
    for(int k=0;k<8;k++){
     B x=ref[i/12][n.src[i][k]];if(n.inv[i]>>k&1)x.flip();
     rec[k]=(x&w&activity(ref,i)).count();
    }
    store.push_back(rec);
   }
 }
 bool strict=false,cell=m=="cell"||m=="cellStrict";
 double tau=m=="syn8"?8.:64.;
 auto trace=[&](const B &bits,bool rev=false){
   if(m=="synMean"||m=="AWStrict")return (bits&mask).count()/64.;
   double z=0,w=0,decay=exp(-1/tau);
   for(int j=0;j<64;j++){z=decay*z+bits[keys[rev?63-j:j]];w=decay*w+1;}
   return z/w;
 };
 vector<array<double,8>> old(N),cache(N);
 vector<int> last(N,-1);
 vector<double> mean(N);
 for(int i=0;i<N;i++){
   if(m=="rate"||cell)mean[i]=trace(activity(ref,i));
   if(strict&&!cell&&m!="AWStrict")for(int k=0;k<8;k++){
     B x=ref[i/12][n.src[i][k]];if(n.inv[i]>>k&1)x.flip();
     old[i][k]=trace(x&activity(ref,i));
   }
 }
 S a=damaged;int edits=0;
 mt19937 g(700000+d*1000+seed);uniform_real_distribution<double> u;
 for(int r=0;r<64;r++){
   n.run(a,history);
   for(int i=0;i<N;i++){
     int l=i/12; B valid=mask,y=activity(history,i);
     for(int k=0;k<8;k++){int j=n.src[i][k];valid&=~(history[l][j]^ref[l][j]);}
     double dr=m=="rate"?mean[i]-trace(y):0;
     bool ok=strict?valid==mask:valid.any();
     // For strict match, present inputs equal the original inputs on every replay cue.
     bool update=ok&&(!strict||last[i]!=a[i]);
     if(update)last[i]=a[i];
     for(int k=0;k<8;k++){
       double draw=u(g);if(!ok)continue;
       if(update){
         B x=history[l][n.src[i][k]];if(n.inv[i]>>k&1)x.flip();x&=valid;
         if(block){
           int total=0;
           for(int b=0;b<(int)masks.size();b++)if((valid&masks[b])==masks[b])
             total+=store[b*N+i][k]-int((x&y&masks[b]).count());
           cache[i][k]=total/64.;
         }else if(m=="rate")cache[i][k]=dr*x.count()/64.;
         else if(cell)cache[i][k]=(mean[i]*x.count()-(x&y).count())/64.;
         else if(m=="AW"||m=="AWStrict")cache[i][k]=(double((x&activity(ref,i)).count())-(x&y).count())/64.;
         else cache[i][k]=old[i][k]-trace(x&y,m=="reverse");
       }
       double delta=cache[i][k];
       if(draw<.12*abs(delta)&&bool((a[i]>>k)&1)!=(delta>0)){toggle(a,i*8+k);edits++;}
     }
   }
 }
 B wrong=err(n.run(a,history),orig);int by=0,rest=0;
 for(int i=0;i<N;i++){by+=a[i]!=damaged[i]&&damaged[i]==n.init[i];rest+=damaged[i]!=n.init[i]&&a[i]==n.init[i];}
 cout<<d<<','<<seed<<','<<lesion<<','<<m<<','<<(bad&~tr).count()<<','<<(bad&~wrong&~tr).count()<<','<<(wrong&~bad&~tr).count()<<','<<edits<<','<<by<<','<<rest<<','<<1-(wrong&~tr).count()/128.<<'\n';
 }
 }
}
}
