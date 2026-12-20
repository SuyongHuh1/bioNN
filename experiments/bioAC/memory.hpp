#include <algorithm>
#include <array>
#include <vector>
#include <random>
#include <iostream>
#include <cmath>
#include <numeric>
#include <string>
using namespace std;
constexpr int M=800,C=8,N=20,P=200;
using Code=array<int,N>;
struct Input { array<unsigned long long,4> a{}; };
template<int n> array<int,n> draw(int size,mt19937& g){
 vector<int> v(size);iota(v.begin(),v.end(),0);shuffle(v.begin(),v.end(),g);array<int,n> w;copy_n(v.begin(),n,w.begin());return w;
}
struct Trial{Input x;Code cols;int y;};
struct Data{
 array<Trial,M> t; array<int,P> fav;array<int,M> order;
 Data(int seed,int overlap){
  mt19937 g(seed);
  array<Input,80> inp{};
  for(int i=0;i<80;i++)for(int j:draw<8>(128,g))inp[i].a[i/40*2+j/64]|=1ULL<<(j%64);
  array<Code,40> col;
  for(auto &x:col)x=draw<N>(P,g);
  for(auto &v:fav)v=g()%C;
  auto pairs=draw<M>(1600,g);
  mt19937 h(seed+10000);
  if(overlap)for(int i=0;i<40;i+=4){
   auto common=draw<12>(200,h);
   for(int j=i;j<i+4;j++){
    Code q;copy(common.begin(),common.end(),q.begin());int k=12;
    for(int z:col[j])if(find(common.begin(),common.end(),z)==common.end() && k<N)q[k++]=z;
    col[j]=q;
   }
  }
  for(int i=0;i<M;i++){int a=pairs[i]/40,b=pairs[i]%40;Input x=inp[a];for(int k=2;k<4;k++)x.a[k]=inp[40+b].a[k];t[i]={x,col[b],int(g()%16)};}
  iota(order.begin(),order.end(),0);shuffle(order.begin(),order.end(),g);
 }
};
struct Cell{double h=0;int last=0;vector<Input> branches;};
struct Answer{Code code;double correct;int off,miss;};
struct Memory{
 vector<Cell> cell=vector<Cell>(C*P);vector<pair<int,Code>> edges;
 int time=0;const Data* data;int mode,bias; double boost;
 Memory(const Data& d,int m,int b,double r):data(&d),mode(m),bias(b),boost(r){}
 Answer present(const Trial& t,int ext,int rngseed,int remove=0){
  mt19937 gen(rngseed);
  extreme_value_distribution<double> noise;
  ++time;Code w;array<bool,P*C> on{};
  Input x=t.x;
  for(int k=0;k<remove;k++){
   int s=2*k%4; if(!x.a[s])s++; if(x.a[s])x.a[s]&=x.a[s]-1;
  }
  for(int i=0;i<N;i++){
   int col=t.cols[i];double best=-1e30;int win=-1;bool match=false,plateau=false;
   for(int j=0;j<C;j++){
    int id=col*C+j;auto& u=cell[id];bool hit=false;
    for(const Input& v:u.branches){
     int h=0;for(int k=0;k<4;k++) h+=__builtin_popcountll(x.a[k]&v.a[k]);
     if(h>=((x.a[2]|x.a[3])?14:7)){hit=true;break;}
    }
    plateau|=hit;double tau=(mode==2?32.:512.);
    u.h*=exp(-(time-u.last)/tau);u.last=time;
    double cost=.3*u.h;
    if(mode==4)cost=min(cost,3.);
    if(mode==5)cost=3.*(1-exp(-.1*u.h));
    if(hit && (mode==6||mode==8))cost=0; double val=noise(gen)+(data->fav[col]==j && bias?log(9.):0)+(hit?boost:0)-cost;
    if(val>best){best=val;win=id;match=hit;}
   }
   auto& u=cell[win];w[i]=win;on[win]=1;
   if(!match && !(plateau && (mode==7||mode==8)) && !(ext<0 && (mode==9||mode==10)))u.branches.push_back(x);
   if(mode && mode!=10 && (mode!=1||!match))u.h++;
  }
  array<bool,16> active{};
  for(auto &e:edges){int cnt=0;for(int z:e.second)cnt+=on[z];if(cnt>=16)active[e.first]=1;}
  int count=accumulate(active.begin(),active.end(),0);
  Answer a{w,active[t.y]?1./count:0.,count-active[t.y],!active[t.y]};
  if(ext>=0 && !active[ext])edges.push_back({ext,w});
  return a;
 }
 int used()const{int n=0;for(auto&u:cell)n+=u.branches.size();return n;}
 double conc()const{double total=0,top=0;for(int i=0;i<P;i++){int m=0;for(int j=0;j<C;j++){int c=cell[i*C+j].branches.size();m=max(c,m);total+=c;}top+=m;}return top/total;}
};
int same(Code a,Code b){int z=0;for(int i=0;i<N;i++)z+=a[i]==b[i];return z;}
