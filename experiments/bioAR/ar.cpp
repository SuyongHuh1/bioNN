#include "net.hpp"
using S=array<Cut,21>;
void flip(S &s,int i){s[1+i/36].flip(i%36);}
int main(int argc,char**argv){
 int faultsN=max(3,atoi(argv[4]));int start=atoi(argv[1]),count=atoi(argv[2]),d=atoi(argv[3]),K=36*d;
 cout<<"d,seed,f,stall,loss,kind,pool,hit,strict,off2,on2,matched,gain,testgain,within,within_hit,within_fit,within_eval\n";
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
 if(!stall){cout<<d<<','<<seed<<','<<faultsN<<",0,"<<loss(a)<<",na,0,0,0,0,0,0,0,0,0,0,0,0\n";continue;}
 struct Move{int gain,test;};vector<Move> pool[2],same[2];int hit[2]={},strict[2]={},off[2]={},on[2]={};
 int base=loss(a),eval=(err(a)&~train).count();
 for(int i=0;i<K;i+=3){
 vector<Move> loc[2];
 for(int j=i;j<i+3;j++)for(int k=j+1;k<i+3;k++){
 int ncut=int(a[1+j/36][j%36])+int(a[1+k/36][k%36]);int t=ncut==1;
 S v=a;flip(v,j);flip(v,k);auto b=err(v);
 Move m{base-int((b&train).count()),eval-int((b&~train).count())};
 pool[t].push_back(m);loc[t].push_back(m);
 if(m.gain>0){hit[t]++;strict[t]+=delta[j]<0&&delta[k]<0;off[t]+=ncut==0;on[t]+=ncut==2;}
 }
 if(!loc[1].empty())for(int t=0;t<2;t++)same[t].push_back(loc[t][g()%loc[t].size()]);
 }
 int size=min(pool[0].size(),pool[1].size());
 for(int t=0;t<2;t++){
 shuffle(pool[t].begin(),pool[t].end(),g);shuffle(same[t].begin(),same[t].end(),g);
 Move best{},w{};int wh=0;
 for(int i=0;i<size;i++)if(pool[t][i].gain>best.gain)best=pool[t][i];
 for(auto m:same[t]){wh+=m.gain>0;if(m.gain>w.gain)w=m;}
 cout<<d<<','<<seed<<','<<faultsN<<",1,"<<base<<','<<(t?"swap":"parallel")<<','<<pool[t].size()<<','<<hit[t]<<','<<strict[t]<<','<<off[t]<<','<<on[t]<<','<<size<<','<<best.gain<<','<<best.test<<','<<same[t].size()<<','<<wh<<','<<w.gain<<','<<w.test<<'\n';
 }
 }}
