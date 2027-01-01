#include "base.inc"
using Hist=array<int,6>;
using Feature=array<double,DIM>;
void number(Run&src,int seed,vector<int> train){
#include "number.inc"
}
void path(Run&b,Path p){
 for(int j=0;j<1152;j++)b.m.base.see(p.at(j),0,p.at(j+1));
 b.rest();
 for(int e=1;e<=40;e++){
  for(int t=0;t<32;t++){State z{};for(int j=0;j<12;j++)b.teach(p.at(j),0,p.at(j+1),z);}
  if(e%10==0)b.prune(0,0);
 }
}
bool conflict(Run&b,Path p,bool num,vector<int> train,int seed){
 mt19937 r(seed+332);shuffle(train.begin(),train.end(),r);
 int miss[2]={};State z{};
 for(int j=0;j<12;j++){
  if(num&&j%4==0)z={};
  int a=num?dig(train[j/4],j%4):p.at(j);
  int y=num?dig(2*train[j/4],j%4):p.at(j+1);
  if(b.m.step(a,0,z)!=y)miss[j/6]|=1<<a;
 }
 return __builtin_popcount(miss[0]&miss[1])>=2;
}
Hist pastPath(Path p,int start){
 Hist h;for(int j=0;j<6;j++)h[j]=p.at(start+j);return h;
}
Hist pastNum(int a,int b){return {dig(a,2),dig(a,3),dig(b,0),dig(b,1),dig(b,2),dig(b,3)};}
int main(int argc,char**argv){
 gate='K';setMode(-2);int q;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;assert(q==50);
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
  #include "../split/paths.inc"
  Path p=*find_if(tasks.begin(),tasks.end(),[](auto p){return p.c==0&&p.g==0;});
  vector<int> train,test;set<int> omit;
  for(int i=1;i<16;i+=2)for(int j=0;j<4;j++){omit.insert(i<<j);if(j<3)test.push_back(i<<j);}
  for(int i=0;i<128;i++)if(!omit.count(i))train.push_back(i);
  for(int rev:{0,1}){
   Analog a(seed,settings(),3),b(seed+7919,settings(),3);
   Run first(a,seed),second(b,seed+7919);
   if(rev){path(first,p);number(second,seed,train);}
   else{number(first,seed,train);path(second,p);}
   Run both=first;
   bool block=conflict(first,p,rev,train,seed);
   if(rev)number(both,seed,train);else path(both,p);
   Run &N=rev?second:first,&P=rev?first:second;
   for(char arm:string("WGOZCLSH")){
    mt19937 r(seed+13383);
    auto feat=[&](Hist h){
     Feature f{};
     if(arm=='L')f[h.back()]=1;
     else for(int i:h)for(int d=0;d<DIM;d++)f[d]=.5*f[d]+first.m.base.u[i*DIM+d];
     return f;
    };
    Feature cn{},cp=feat(pastPath(p,0));
    for(int t=0;t<96;t++){
     auto v=feat(pastNum(train[(t+95)%96],train[t]));
     for(int d=0;d<DIM;d++)cn[d]+=v[d]/96;
    }
    auto select=[&](Hist h,bool truth)->Run*{
     if(arm=='W')return &both;
     if(arm=='G')return block?&first:&both;
     if(arm=='O')return truth?&P:&N;
     if(arm=='C')h=pastPath(p,0);
     if(arm=='S')shuffle(h.begin(),h.end(),r);
     auto f=arm=='Z'?Feature{}:feat(h);
     double score=0;
     for(int d=0;d<DIM;d++)score+=(f[d]-(cp[d]+cn[d])*.5)*(cp[d]-cn[d]);
     return score>0?&P:&N;
    };
    int num=0,matched=0,hits=0,all=0;
    mt19937 prior(seed+23317);
    int mn=N.score(test),mp=P.score(test);
    for(int j=0;j<24;j++){
     int x=prior()%128,y=prior()%128;
     auto u=select(pastNum(x,y),false);
     if(dig(test[j],0)==p.at(0)){matched++;hits+=u==&N;}
     all+=u==&N;
     if(u==&N||u==&P)num+=((u==&N?mn:mp)>>j)&1;
    }
    if(arm=='W'||arm=='G')num=__builtin_popcount(select({},false)->score(test));
    auto t=select(pastPath(p,0),true);
    State z{};int ev=0;
    for(int j=0;j<6;j++)ev+=t->m.step(p.at(j),0,z)==p.at(j+1);
    int rel=select(pastPath(p,2),true)->walk(p,2,3)&&select(pastPath(p,5),true)->walk(p,5,3);
    int x=p.at(0);z={};for(int j=0;j<3;j++)x=t->m.step(x,0,z);
    cout<<seed<<','<<rev<<','<<arm<<','<<block<<','<<num<<','<<ev<<','<<rel<<','<<(x==p.at(3))<<','<<t->walk(p,0,120)<<','<<all<<','<<matched<<','<<hits<<','<<(t==&P)<<'\n';
   }
  }
 }
}
