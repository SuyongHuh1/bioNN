#include "net.hpp"
#include "memory.hpp"
using S=array<Cut,21>;
void flip(S &s,int i){s[1+i/36].flip(i%36);}
int main(int argc,char**argv){
 int faultsN=max(3,atoi(argv[4]));int start=atoi(argv[1]),count=atoi(argv[2]),d=atoi(argv[3]),K=36*d;
 cout<<"depth,seed,f,steps,loss,stall,local_gain,random_gain,local_eval,random_eval,local_n,random_n,local_strict,random_strict\n";
 for(int seed=start;seed<start+count;seed++){
 mt19937 g(870000+seed+1000*d);Net n(d,g);
 vector<int> idx(K),keys(256);iota(idx.begin(),idx.end(),0);iota(keys.begin(),keys.end(),0);
 shuffle(keys.begin(),keys.end(),g);shuffle(idx.begin(),idx.end(),g);
 S goal{};for(int f=0;f<atoi(argv[4]);f++)flip(goal,idx[f]);
 auto run=[&](const S&s){L x=n.base;for(int l=1;l<=d;l++)x=n.layer(x,l,s[l]);return x;};
 auto teacher=run(goal);auto err=[&](const S&s){return diff(run(s),teacher,4);};
 B train;for(int i=0;i<128;i++)train.set(keys[i]);B bad=err({});
 if((bad&train).none()||(bad&~train).none())continue;

 S a{};
 auto loss=[&](const S&v){return int((err(v)&train).count());};
 int step=0,stall=0; vector<int> delta(K);
 for(;step<faultsN+8&&loss(a)>0;step++){
 int base=loss(a),w=-1;
 shuffle(idx.begin(),idx.end(),g);
 for(int i:idx){S v=a;flip(v,i);delta[i]=base-loss(v);if(delta[i]>0&&(w<0||delta[i]>delta[w]))w=i;}
 if(w<0){stall=1;break;}flip(a,w);}
 int best[2]={},valid[2]={},hits[2]={},strict[2]={};
 if(stall){
 int base=loss(a);
 for(int t=0;t<2;t++){
 vector<pair<int,int>> pool;
 if(t==0){for(int i=0;i<K;i++)for(int j=i+1;j<(i/3+1)*3;j++)pool.push_back({i,j});}
 else {set<pair<int,int>> seen;uniform_int_distribution<int> dist(0,K-1);
 while(pool.size()<size_t(K)){int i=dist(g),j=dist(g);if(i>j)swap(i,j);if(i/3!=j/3&&seen.insert({i,j}).second)pool.push_back({i,j});}}
 assert(pool.size()==size_t(K));shuffle(pool.begin(),pool.end(),g);
 for(auto [i,j]:pool){S v=a;flip(v,i);flip(v,j);int gain=base-loss(v);
 if(gain>0){hits[t]++;if(delta[i]<0&&delta[j]<0)strict[t]++;}
 if(t==0&&gain>0){for(int m=0;m<4;m++){
 S b=a;if(m&1)flip(b,i);if(m&2)flip(b,j);
 cerr<<i<<','<<j<<','<<a[1+i/36][i%36]<<','<<a[1+j/36][j%36]<<','<<m<<','<<loss(b)<<','<<(err(b)&~train).count()<<'\n';}}
 if(gain>best[t]){best[t]=gain;valid[t]=int((err(a)&~train).count())-int((err(v)&~train).count());}}
 }}
 cout<<d<<','<<seed<<','<<faultsN<<','<<step<<','<<loss(a)<<','<<stall;
 for(auto x:{best,valid,hits,strict})cout<<','<<x[0]<<','<<x[1];cout<<'\n';
 }}
