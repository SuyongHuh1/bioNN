#include "net.hpp"
using S=array<Cut,21>;
void flip(S &s,int i){s[1+i/36].flip(i%36);}
int main(int argc,char**argv){
 int start=atoi(argv[1]),count=atoi(argv[2]),d=atoi(argv[3]),K=36*d;
 cout<<"depth,seed,mode,blocks,need,fix,damage,exact,top,harm,exposure,occupancy,events,flips,queries\n";
 for(int seed=start;seed<start+count;seed++){
 mt19937 g(870000+seed+1000*d);Net n(d,g);
 vector<int> idx(K),keys(256);iota(idx.begin(),idx.end(),0);iota(keys.begin(),keys.end(),0);
 shuffle(keys.begin(),keys.end(),g);shuffle(idx.begin(),idx.end(),g);
 S goal{};flip(goal,idx[0]);flip(goal,idx[1]);
 auto run=[&](const S&s){L x=n.base;for(int l=1;l<=d;l++)x=n.layer(x,l,s[l]);return x;};
 auto teacher=run(goal);auto err=[&](const S&s){return diff(run(s),teacher,4);};
 B train;for(int i=0;i<128;i++)train.set(keys[i]);B bad=err({});
 if((bad&train).none()||(bad&~train).none())continue;
 vector<int> truth(K);int mx=0;
 for(int i=0;i<K;i++){S v{};flip(v,i);truth[i]=int((bad&train).count())-int((err(v)&train).count());mx=max(mx,truth[i]);}
 vector<vector<int>> tie(3,idx);array<array<B,16>,3> masks{};
 for(int r=0;r<3;r++){shuffle(tie[r].begin(),tie[r].end(),g);shuffle(keys.begin(),keys.begin()+128,g);for(int i=0;i<128;i++)masks[r][i/8].set(keys[i]);}
 int H=K/2;
 auto weights=[&](double p,int ref,bool trace){
 vector<double> v;double rest=1;
 for(int t=1;t<=H*50&&rest>1e-14;t++){
 double hazard=t<=ref?0:p*(trace?exp(-6*exp(-double(t)/H)):1.);
 v.push_back(rest);rest*=1-hazard;}
 return v;};
 auto table=[&](string kind){
 int ref=kind=="half"?H/2:kind=="long"?H*4/5:kind=="fixed"?H-1:0;
 double p=1./(H-ref);
 if(kind=="adapt"){
 double lo=0,hi=1;
 for(int i=0;i<45;i++){p=(lo+hi)/2;auto v=weights(p,0,true);
 if(accumulate(v.begin(),v.end(),0.)>H)lo=p;else hi=p;}}
 return weights(p,ref,kind=="adapt");};
 vector<string> modes={"iid","balanced","adapt","half","long","fixed"};
 for(auto mode:modes){
 string kind=mode;int blocks=8;
 auto surv=table(kind);vector<double>mass=surv;
 for(int i=0;i+1<int(mass.size());i++)mass[i]-=mass[i+1];
 assert(abs(accumulate(surv.begin(),surv.end(),0.)-H)<1.e-6);
 discrete_distribution<int> gap(mass.begin(),mass.end()),residual(surv.begin(),surv.end());
 mt19937 gen(120000+seed*30+d);
 vector<vector<int>> slots(3*blocks*H);
 for(int i=0;i<K;i++){
 if(kind=="balanced"){for(int t=0;t<3*blocks;t++)slots[t*H+gen()%H].push_back(i);}
 else for(int j=residual(gen);j<int(slots.size());j+=gap(gen)+1)slots[j].push_back(i);}
 S a{};int top=0,harm=0,exposed=0,busy=0,events=0,flips=0;
 for(int r=0;r<3;r++){
 B old=err(a);vector<double>score(K);vector<B>elig(K);
 L x=n.base;
 for(int l=1;l<=d;l++){
 auto y=n.layer(x,l,a[l]);
 for(int j=0;j<36;j++){
 auto wire=[&](int i){return n.inv[l][i]?~x[n.p[l][i]]:x[n.p[l][i]];};
 int u=j/3*3;B other;
 for(int q=u;q<u+3;q++)if(q!=j&&!a[l][q])other^=wire(q);
 elig[(l-1)*36+j]=wire(j)&other;}
 x=y;}
 for(int t=0;t<blocks;t++){
 B m=masks[r][t];vector<int> seen(K);
 for(int h=0;h<H;h++){
 auto &group=slots[(r*blocks+t)*H+h];S test=a;
 events+=group.size();busy+=!group.empty();
 for(int i:group){seen[i]=1;flip(test,i);}
 B after=group.empty()?old:err(test);
 flips+=8*group.size();
 B changed=m&(old^after);
 for(int i:group){
 B used=changed&elig[i];int gain=int((old&used).count())-int((after&used).count());
 score[i]+=gain;}
 }exposed+=accumulate(seen.begin(),seen.end(),0);}
 int w=-1;for(int i:tie[r])if(score[i]>0&&(w<0||score[i]>score[w]))w=i;
 if(w>=0&&(old&train).any()){flip(a,w);if(r==0){top=truth[w]==mx&&mx>0;harm=truth[w]<0;}}
 }
 B wrong=err(a);cout<<d<<','<<seed<<','<<mode<<','<<blocks<<','<<(bad&~train).count()<<','<<(bad&~train&~wrong).count()<<','<<(~bad&~train&wrong).count()<<','<<(a==goal)<<','<<top<<','<<harm<<','<<double(exposed)/(3*K*blocks)<<','<<double(busy)/(3*blocks*H)<<','<<events<<','<<flips<<','<<3*(128+8*H*blocks)<<'\n';
 }
 }
}
