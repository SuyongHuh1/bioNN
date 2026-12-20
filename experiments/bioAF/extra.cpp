#include "net.hpp"
using S=array<Cut,21>;
void flip(S &s,int i){s[1+i/36].flip(i%36);}
int main(int argc,char**argv){
 int start=atoi(argv[1]),count=atoi(argv[2]),d=atoi(argv[3]),K=36*d;
 cout<<"depth,seed,b,k,ag,need,fix,damage,exact,possible,positive,top,chosen_gain,max_gain,probes,flips\n";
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
 for(int b:{32})for(int k:{2})for(int ag:{1,4,5,6}){
 long long toggles=0;S a{};int hit=0,chosen=0,top=0;
 for(int r=0;r<3;r++){
 B old=err(a);vector<int>score(K);vector<B> elig(K);
 if(ag&&ag!=3){
 L x=n.base;
 for(int l=1;l<=d;l++){
 auto y=n.layer(x,l,a[l]);
 for(int j=0;j<36;j++){
 Cut test=a[l];test.flip(j);
 auto wire=[&](int i){return n.inv[l][i]?~x[n.p[l][i]]:x[n.p[l][i]];};
 int u=j/3*3;B other;
 for(int q=u;q<u+3;q++)if(q!=j&&!a[l][q])other^=wire(q);
 B local=wire(j)&other;
 assert(local==(y[j/3]^n.layer(x,l,test)[j/3]));
 elig[(l-1)*36+j]=ag==2?wire(j):local;}
 x=y;}}
 mt19937 gen(123456+seed*100+r);vector<int>order=idx;
 for(int t=0;t<k*b/8;t++){
 B m=masks[r][t%16];shuffle(order.begin(),order.end(),gen);
 vector<int> bins(K/2); if(ag==6)for(int j=0;j<K;j++)bins[gen()%(K/2)]++;
 int pos=0;
 for(int h=0;h<K;h+=k){
 S test=a;vector<int> group;
 if(ag==4){
 geometric_distribution<int> skip(2./K);
 for(int id=skip(gen);id<K;id+=1+skip(gen))group.push_back(id);
 }else if(ag==5){
 int i=gen()%K,j=gen()%(K-1);group={i,j+(j>=i)};
 }else if(ag==6){
 for(int q=0;q<bins[h/2];q++)group.push_back(order[pos++]);
 }else for(int j=h;j<h+k;j++)group.push_back(order[j]);
 if(ag==3)m=masks[r][(t+idx[order[h]])%16];
 for(int id:group)flip(test,id);
 toggles+=8*group.size();
 B after=err(test);B changed=m&(old^after);
 for(int id:group){B used=ag&&ag!=3?(changed&elig[id]):changed;
 score[id]+=int((old&used).count())-int((after&used).count());}
 }}
 int w=-1;for(int i:tie[r])if(score[i]>0&&(w<0||score[i]>score[w]))w=i;
 if(w>=0&& (old&train).any()){flip(a,w);if(!r){chosen=truth[w];hit=chosen>0;top=chosen==mx&&mx>0;}}
 if(!r&&b==128)assert(chosen==mx);
 }
 B wrong=err(a);cout<<d<<','<<seed<<','<<b<<','<<k<<','<<ag<<','<<(bad&~train).count()<<','<<(bad&~train&~wrong).count()<<','<<(~bad&~train&wrong).count()<<','<<(a==goal)<<','<<(mx>0)<<','<<hit<<','<<top<<','<<chosen<<','<<mx<<','<<3*(128+K*b)<<','<<toggles<<'\n';
 }
 }
}
