#include<bits/stdc++.h>
using namespace std;
using B=bitset<256>;using Row=array<B,12>;using S=array<unsigned char,240>;
int threshold;
struct Net{
 int d; int src[240][8];int inv[240];Row base{};S init{};
 Net(int D,mt19937&g):d(D){
 for(int j=0;j<8;j++)for(int i=0;i<256;i++)base[j][i]=(i>>j)&1;
 for(int i=0;i<12*d;i++){
 vector<int>a(i<12?8:12);iota(a.begin(),a.end(),0);shuffle(a.begin(),a.end(),g);
 copy_n(a.begin(),8,src[i]);inv[i]=g()%256;
 do init[i]=g()%256;while(__builtin_popcount(init[i])!=4);
 }}
 B cell(int i,const Row&x,int enabled){
 B once,twice,thrice;
 while(enabled){int j=__builtin_ctz(enabled);enabled&=enabled-1;
 B w=x[src[i][j]];if(inv[i]>>j&1)w.flip();if(threshold==3)thrice|=twice&w;twice|=once&w;once|=w;}
 return threshold==3?thrice:twice;
 }
 Row run(const S&s,vector<Row>&history){
 history[0]=base;for(int l=0;l<d;l++)for(int j=0;j<12;j++)history[l+1][j]=cell(12*l+j,history[l],s[12*l+j]);
 return history[d];}
 Row test(const S&s,const vector<Row>&hist,int a,int b){
 if(a>b)swap(a,b);int layer=a/12;
 Row x=hist[layer+1];x[a%12]=cell(a,hist[layer],s[a]);
 if(b/12==layer)x[b%12]=cell(b,hist[layer],s[b]);
 for(int l=layer+1;l<d;l++){
 Row y;for(int j=0;j<12;j++)y[j]=cell(l*12+j,x,s[l*12+j]);x=y;}
 return x;}
};
B err(const Row&x,const Row&y){B b;for(int j=0;j<4;j++)b|=x[j]^y[j];return b;}
void toggle(S&s,int a){s[a/8]^=1<<(a%8);}
int main(int argc,char**argv){
 threshold=atoi(argv[2]);int d=atoi(argv[1]),N=12*d;
 cout<<"d,seed,task,mode,need,fix,damage,perfect,exact,accepted,drift,trainloss,pattern_count,queries\n";
 for(int seed=2600;seed<2660;seed++){
 mt19937 rng(100000*d+seed);Net n(d,rng);vector<Row> hist(d+1);
 auto orig=n.run(n.init,hist);vector<int> idx(N),keys(256);iota(idx.begin(),idx.end(),0);iota(keys.begin(),keys.end(),0);shuffle(idx.begin(),idx.end(),rng);shuffle(keys.begin(),keys.end(),rng);
 B train;for(int i=0;i<128;i++)train.set(keys[i]);
 array<array<int,4>,4> xy;
 for(int i=0;i<4;i++){vector<int> a,b;for(int j=0;j<8;j++)((n.init[idx[i]]>>j&1)?a:b).push_back(idx[i]*8+j);
 shuffle(a.begin(),a.end(),rng);shuffle(b.begin(),b.end(),rng);xy[i]={a[0],a[1],b[0],b[1]};}
 for(int task=0;task<3;task++){
 S goal=n.init;for(int i=0;i<4;i++){int code=task==0||(task==2&&i>=2)?1:i%2*2;toggle(goal,xy[i][code]);toggle(goal,xy[i][code+1]);}
 auto teacher=n.run(goal,hist);auto bad=err(orig,teacher);
 if((bad&train).none()||(bad&~train).none())continue;
 set<int> patterns;for(int k=0;k<256;k++){int z=0;for(int j=0;j<4;j++)z|=teacher[j][k]<<j;patterns.insert(z);}
 for(string mode:{"matched"}){
 S a=n.init;int accepted=0;
 for(int r=0;r<12;r++){
 mt19937 g(995000+seed*100+r);auto base=n.run(a,hist);
 int best=(err(base,teacher)&train).count();S next=a;
 vector<pair<int,int>> candidates;
 if(mode=="matched"){
 // Four distinct incident proposals per cell, no self-pairs.
 vector<int> seq(N);iota(seq.begin(),seq.end(),0);
 set<pair<int,int>> seen;
 for(int round=0;round<4;round++){
 while(true){
 shuffle(seq.begin(),seq.end(),g);vector<pair<int,int>> fresh; bool ok=true;
 for(int j=0;j<N;j+=2){
 int a1=seq[j]*8+int(g()%8),a2=seq[j+1]*8+int(g()%8);
 if(a1>a2)swap(a1,a2);
 if(seen.count({a1,a2})){ok=false;break;}
 fresh.emplace_back(a1,a2);}
 if(ok){seen.insert(fresh.begin(),fresh.end());break;}
 }}
 candidates.assign(seen.begin(),seen.end());
 }else if(mode=="crossSwap"||mode=="crossFree"){
 set<pair<int,int>> pool;uniform_int_distribution<int> select(0,8*N-1);
 while(int(pool.size())<2*N){
 int i=select(g),j=select(g);if(i>j)swap(i,j);
 if(i/8==j/8)continue;
 if(mode=="crossSwap"&&!(((a[i/8]>>(i%8))^(a[j/8]>>(j%8)))&1))continue;
 pool.insert({i,j});}
 candidates.assign(pool.begin(),pool.end());
 }else for(int i=0;i<N;i++){
 vector<pair<int,int>> pool;
 for(int j=0;j<8;j++)for(int k=j+1;k<8;k++){
 bool opposite=((a[i]>>j)^(a[i]>>k))&1;
 if((mode=="swap"&&!opposite)||(mode=="parallel"&&opposite))continue;
 pool.push_back({8*i+j,8*i+k});}
 shuffle(pool.begin(),pool.end(),g);assert(pool.size()>=2);
 if(mode=="balanced"){
 int first=-1,second=-1;
 for(int h=0;h<int(pool.size());h++){auto [p,q]=pool[h];bool diff=((a[i]>>(p%8))^(a[i]>>(q%8)))&1;
 if(diff&&first<0)first=h;
 if(!diff&&second<0)second=h;}
 // No swap exists if all contacts are on or all off.
 if(first<0||second<0){first=0;second=1;}
 candidates.push_back(pool[first]);candidates.push_back(pool[second]);
 }else if(mode=="soft"){
 vector<double> wt;
 for(auto [p,q]:pool){int v=a[i]^(1<<(p%8))^(1<<(q%8));wt.push_back(exp(-.7*abs(__builtin_popcount(v)-4)));}
 for(int pick=0;pick<2;pick++){discrete_distribution<int> choose(wt.begin(),wt.end());int h=choose(g);candidates.push_back(pool[h]);wt[h]=0;}
 }else{candidates.push_back(pool[0]);candidates.push_back(pool[1]);}}
 shuffle(candidates.begin(),candidates.end(),g);
 assert(int(candidates.size())==2*N);
 for(auto [i,j]:candidates){
 S test=a;toggle(test,i);toggle(test,j);
 Row x=n.test(test,hist,i/8,j/8);
 int l=(err(x,teacher)&train).count();
 if(l<best){next=test;best=l;}
 }
 if(next!=a)accepted++;
 a=next;
 assert(int((err(n.run(a,hist),teacher)&train).count())==best);
 }
 int drift=0;for(int i=0;i<N;i++)drift+=abs(__builtin_popcount(a[i])-4);
 B wrong=err(n.run(a,hist),teacher);
 cout<<d<<','<<seed<<','<<task<<','<<mode<<','<<(bad&~train).count()<<','<<(bad&~train&~wrong).count()<<','<<(~bad&~train&wrong).count()<<','<<(wrong&~train).none()<<','<<(goal==a)<<','<<accepted<<','<<drift<<','<<(wrong&train).count()<<','<<patterns.size()<<','<<12*128*(1+2*N)<<'\n';
 }
 }
 }
}
