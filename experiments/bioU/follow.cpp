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
struct Net{
 vector<Cell> cell=vector<Cell>(C*P);vector<pair<int,Code>> edges;
 int time=0;const Data* data;int mode,bias; double boost;
 Net(const Data& d,int m,int b,double r):data(&d),mode(m),bias(b),boost(r){}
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
#ifndef NO_MAIN
int main(int argc,char**argv){
 int base=atoi(argv[1]),num=atoi(argv[2]),overlap=atoi(argv[3]);double boost=atof(argv[4]);int extra=atoi(argv[5]);
 cout<<"seed,overlap,boost,bias,mode,first400,old_after,new_after,all,miss,false,stable,mean_hits,concentration,edges,added_during_read,hot1,hot8,hot32,hot_stable32,rested,final,hot_added,partial\n";
 for(int s=base;s<base+num;s++){
 Data d(s,overlap);if(extra==3)for(auto& t:d.t)t.x.a[2]=t.x.a[3]=0;
 for(int bias:{0,1})for(int m=0;m<=(extra?10:4);m++){ if(extra==2 && m!=3 && m!=8 && m!=0)continue;
 Net net(d,m,bias,boost);array<Code,M> original;double pre=0;
 for(int i=0;i<M;i++){
 original[i]=net.present(d.t[i],d.t[i].y,s*100000+i).code;
 if(i==399){Net a=net;for(int k:d.order)if(k<400)pre+=a.present(d.t[k],-1,s*100000+1000+k).correct/400;}
 }
 Net b=net; double old=0,fresh=0,miss=0,fal=0,stable=0,hits=0;
 for(int k:d.order){
  auto a=b.present(d.t[k],-1,s*100000+1000+k);
  (k<400?old:fresh)+=a.correct/400;
  miss+=a.miss/800.;fal+=(a.off>0)/800.;int h=same(a.code,original[k]);hits+=h/800.;stable+=(h>=16)/800.;
 }
 Net hot=net;double r1=0,r8=0,r32=0,st=0,rest=0,end=0,partial=0;
 for(int j=0;j<20;j++){
  int k=d.order[j];for(int t=0;t<32;t++){
   auto a=hot.present(d.t[k],-1,s*100000+2000+j*32+t);
   if(t==0)r1+=a.correct/20;
   if(t==7)r8+=a.correct/20;
   if(t==31){r32+=a.correct/20;st+=(same(a.code,original[k])>=16)/20.;}
  }
 }
 int added=hot.used()-net.used();Net relaxed=hot;relaxed.time+=2048;
 for(int j=0;j<20;j++){int k=d.order[j];rest+=relaxed.present(d.t[k],-1,s*100000+3000+j).correct/20;}
 for(int k:d.order)end+=hot.present(d.t[k],-1,s*100000+1000+k).correct/800;
 if(extra!=3){Net a=net;for(int k:d.order)partial+=a.present(d.t[k],-1,s*100000+1000+k,2).correct/800;}
 cout<<s<<','<<overlap<<','<<boost<<','<<bias<<','<<m<<','<<pre<<','<<old<<','<<fresh<<','<<(old+fresh)/2<<','<<miss<<','<<fal<<','<<stable<<','<<hits<<','<<net.conc()<<','<<net.edges.size()<<','<<b.used()-net.used()<<','<<r1<<','<<r8<<','<<r32<<','<<st<<','<<rest<<','<<end<<','<<added<<','<<(extra&&extra!=3?to_string(partial):"")<<'\n';
 }
 }
}
#endif
