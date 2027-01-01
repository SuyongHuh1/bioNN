#include "scaled.hpp"
float cut[4];
struct Path{int c,g;array<int,6>p;int at(int j)const{return p[j%6];} int a(int j)const{return 4*c+at(j);}};
struct Run{
 Model m;
 bool hu[12*DIM]{},hw[28*DIM]{},hc[84]{},hr[7][4][DIM+1]{};
 bool lock=false;
 float orig[4*DIM]{};
 Run(Analog& a,int seed):m(a,'H',seed,1,0){}
 void protect(){if(lock)copy_n(orig,4*DIM,m.base.u.begin());}
 void rest(){for(int i=0;i<5;i++){m.base.rest();protect();}}
 void teach(int a,int g,int y,State&z){
  State past=z;int v=m.step(a,g,z,y);int i=a*7+g;
  if(m.base.m[i].best()==v)hc[i]=1;
  hr[g][v][DIM]=1;
  for(int d=0;d<DIM;d++){
   float u=m.base.u[a*DIM+d];
   if(u>.2f){hu[a*DIM+d]=1;hw[(4*g+v)*DIM+d]=1;}
   if(abs(readX(d,u,past[d]))>.2f)hr[g][v][d]=1;
  }
 }
 void prune(int c,int g){
  auto clear=[](float&w,bool&h,int k){if(abs(w)<=cut[k]*(h?.5f:1.f))w=0;h=false;};
  for(int i=0;i<12*DIM;i++)clear(m.base.u[i],hu[i],0);
  for(int i=0;i<28*DIM;i++)clear(m.base.W[i],hw[i],1);
  for(int i=28*c+g;i<28*(c+1);i+=7){
   auto&q=m.base.m[i];int v=q.best();
   if(v>=0&&q.c[v]>.2f&&q.c[v]<=cut[2]*(hc[i]?.5f:1.f))fill_n(q.c,4,0.f);
   hc[i]=false;
  }
  for(int j=0;j<7;j++)for(int v=0;v<4;v++){
   for(int d=0;d<DIM;d++)clear(m.h[j].R[v][d],hr[j][v][d],3);
   clear(m.h[j].b[v],hr[j][v][DIM],3);
  }
  protect();
 }
 void train(Path p){
  for(int j=0;j<96;j++){m.base.see(p.a(j),p.g,p.at(j+1));protect();}
  rest();
  for(int e=1;e<=40;e++){
   State z{};for(int j=0;j<12;j++)teach(p.a(j),p.g,p.at(j+1),z);
   if(e%10==0)prune(p.c,p.g);
  }
 }
 bool walk(Path p,int start,int n){
  int x=p.at(start);State z{};
  for(int j=start;j<start+n;j++)if((x=m.step(4*p.c+x,p.g,z))!=p.at(j+1))return false;
  return true;
 }
 int score(const vector<int>&test){
  int mask=0,n=0;
  for(int i:test){State z{};int y=0;
   for(int j=0;j<4;j++)y+=m.step((i>>(2*j))&3,0,z)<<(2*j);
   mask|=(y==2*i)<<n++;}
  return mask;
 }
};
int dig(int i,int j){return (i>>(2*j))&3;}
int main(int argc,char**argv){
 gate='K';setMode(-2);int q;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
  Analog a0(seed,settings(),3);Run src(a0,seed);
  vector<int> train,test;set<int> omit;
  for(int i:{1,3,5,7,9,11,13,15})for(int j=0;j<4;j++){omit.insert(i<<j);if(j<3)test.push_back(i<<j);}
  for(int i=0;i<128;i++)if(!omit.count(i))train.push_back(i);
  mt19937 r(seed+332);
  for(int e=0;e<3;e++){
   shuffle(train.begin(),train.end(),r);
   for(int i:train)for(int j=0;j<4;j++)src.m.base.see(dig(i,j),0,dig(2*i,j));
  }
  src.rest();
  for(int e=1;e<=40;e++){
   shuffle(train.begin(),train.end(),r);
   for(int i:train){State z{};for(int j=0;j<4;j++)src.teach(dig(i,j),0,dig(2*i,j),z);}
   if(e%10==0)src.prune(0,0);
  }
  int before=src.score(test);
  #include "../split/paths.inc"
  for(int n:{21,18}){
   if(n==18)tasks.erase(remove_if(tasks.begin(),tasks.end(),[](auto&p){return !p.g;}),tasks.end());
   for(int arm=0;arm<(DIM==48?3:1);arm++){
    Run b=arm==2?Run(a0,seed):src;
    if(arm==1){b.lock=true;copy_n(b.m.base.u.begin(),4*DIM,b.orig);}
    for(int lap=0;lap<2;lap++)for(auto p:tasks)b.train(p);
    int ev=0,rel=0,fin=0,mask=0,i=0;
    for(auto p:tasks){
     State z{};for(int j=0;j<6;j++)ev+=b.m.step(p.a(j),p.g,z)==p.at(j+1);
     rel+=b.walk(p,2,3)&&b.walk(p,5,3);
     z={};int x=p.at(0);for(int j=0;j<3;j++)x=b.m.step(4*p.c+x,p.g,z);
     fin+=x==p.at(3);mask|=b.walk(p,0,120)<<i++;
    }
    cout<<seed<<','<<DIM<<','<<arm<<','<<n<<','<<before<<','<<(arm==2?src:b).score(test)<<','<<ev<<','<<rel<<','<<fin<<','<<mask<<'\n';
   }
  }
 }
}
