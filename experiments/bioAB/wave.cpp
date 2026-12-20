#include "net.hpp"
struct Mode{string name; double sd,delay;};
vector<Mode> modes={{"central",0,0},{"ideal",0,0},{"delay01",.05,.1},{"layer",.05,-3},{"wave001",.05,.01},{"wave005",.05,.05},{"wave01",.05,.1},{"wave05",.05,.5}};
int main(int argc,char**argv){
bool deep=atoi(argv[1]);ofstream o("wave.csv");
o<<"depth,seed,budget,K,mode,needed,fix,damage,exact,events,multi,first_count,first_best,first_loss,first_harm,probes\n";
for(int d:{4,8,12,20})for(int seed=deep?1100:800;seed<(deep?1200:1000);seed++){
 mt19937 g(870000+seed+1000*d);Net n(d,g);int K=deep?36*d:36;
 vector<int> keys(256),idx(K);iota(keys.begin(),keys.end(),0);shuffle(keys.begin(),keys.end(),g);
 iota(idx.begin(),idx.end(),0);shuffle(idx.begin(),idx.end(),g);
 using State=array<Cut,21>;State goal{};auto toggle=[](State &s,int i){s[1+i/36].flip(i%36);};
 toggle(goal,idx[0]);toggle(goal,idx[1]);
 auto run=[&](const State&s){auto x=n.base;for(int l=1;l<=d;l++)x=n.layer(x,l,s[l]);return x;};
 auto teacher=run(goal);auto err=[&](const State&s){return diff(run(s),teacher,4);};
 B train;for(int i=0;i<128;i++)train.set(keys[i]);B bad=err({});
 if((bad&train).none()||(bad&~train).none())continue;
 vector<double>noise(K);normal_distribution<double> gauss;for(auto&z:noise)z=gauss(g);
 vector<vector<int>> order(3,idx);for(auto&v:order)shuffle(v.begin(),v.end(),g);
 for(int budget:{32,128}){
 if(deep&&budget==32)continue;
 B mask;for(int i=0;i<budget;i++)mask.set(keys[i]);
 vector<State> ref(3);map<vector<unsigned long long>,vector<int>> cache;
 for(auto m:modes){
 State a{};int events=0,multi=0,first=0,match=0,loss=0,harm=0;
 for(int r=0;r<3;r++){
 int baseline=(err(a)&mask).count();
 vector<unsigned long long> key;for(auto v:a)key.push_back(v.to_ullong());auto &gain=cache[key];
 if(gain.empty()){
 gain.resize(K);for(int i=0;i<K;i++){State v=a;toggle(v,i);gain[i]=baseline-int((err(v)&mask).count());}}
 int best=-1,w=-1;vector<double> times(K,INFINITY);
 for(int i:order[r])if(gain[i]>0){
 if(best<0||gain[i]>gain[best])best=i;
 times[i]=budget*exp(m.sd*noise[i])/gain[i];
 if(w<0||times[i]<times[w])w=i;}
 vector<int> fire;
 if(best>=0){
 if(m.name=="central")fire={best};
 else if(m.delay==0)fire={w};
 else if(m.name=="layer"||m.name.substr(0,4)=="wave"){
 // Earliest layer pulse travels one hop in m.delay, then local inhibition takes 0.1.
 vector<double> arrival(d,INFINITY);
 for(int i=0;i<K;i++)arrival[i/36]=min(arrival[i/36],times[i]);
 if(m.delay>0){
 for(int l=1;l<d;l++)arrival[l]=min(arrival[l],arrival[l-1]+m.delay);
 for(int l=d-2;l>=0;l--)arrival[l]=min(arrival[l],arrival[l+1]+m.delay);
 }
 for(int i=0;i<K;i++)if(times[i]<arrival[i/36]+.1)fire.push_back(i);
 }
 else if(m.delay==-1){
 vector<int> local(K/3,-1);for(int i:order[r])if(gain[i]>0){int&j=local[i/3];if(j<0||times[i]<times[j])j=i;}
 for(int i:local)if(i>=0)fire.push_back(i);
 }else for(int i:order[r])if(gain[i]>0&&(m.delay==-2||times[i]<times[w]+m.delay))fire.push_back(i);
 }
 for(int i:fire)toggle(a,i);
 events+=fire.size();multi+=fire.size()>1;
 if(!r){first=fire.size();match=best>=0&&gain[w]==gain[best];loss=best<0?0:gain[best]-gain[w];harm=int((err(a)&mask).count())>baseline;}
 if(m.name=="central")ref[r]=a;if(m.name=="ideal")assert(a==ref[r]);
 }
 B wrong=err(a);
 o<<d<<','<<seed<<','<<budget<<','<<K<<','<<m.name<<','<<(bad&~train).count()<<','<<(bad&~train&~wrong).count()<<','<<(~bad&~train&wrong).count()<<','<<(a==goal)<<','<<events<<','<<multi<<','<<first<<','<<match<<','<<loss<<','<<harm<<','<<3*(K+1)*budget<<'\n';
 }
 }
}
}
