#define main train_only
#include "replay.cpp"
#undef main
struct State{
 int h[3][N]={};
 float f[N]={};
 void step(const G& net,int input){
  int out[N];
  for(int i=0;i<N;i++){
   int v0=0;
   for(int k=0;k<K;k++)v0+=net.w[i][k]*h[3-net.del[i][k]][net.src[i][k]];
   float threshold=net.th[i]+f[i];
   out[i]=(sen[i]>=0&&input>=0)?P[input][sen[i]]:v0>=threshold;
   if(sen[i]<0)f[i]=f[i]*DEC+INC*out[i];
  }
  memcpy(h[0],h[1],sizeof out);memcpy(h[1],h[2],sizeof out);memcpy(h[2],out,sizeof out);
 }
 void patch(const State& src,string group){
  for(int i=0;i<N;i++){
   if(group.find(sen[i]<0?'I':'S')!=string::npos)for(int t=0;t<3;t++)h[t][i]=src.h[t][i];
   if(group.find('F')!=string::npos)f[i]=src.f[i];
  }
 }
 string read(const G& net)const{
  State next=*this;string out;
  for(int t=0;t<3;t++){
   next.step(net,-1);
   for(int j=0;j<SN;j++)out+=char('0'+next.h[2][2*j]);
  }
  return out;
 }
};
int decode(string x){
 int top=0,idx=-1;
 for(int j=0;j<12;j++){
  int sc=0;for(int b=0;b<96;b++)sc+=P[j][b%32]*(x[b]-'0');
  if(sc>top){top=sc;idx=j;}else if(sc==top)idx=-1;
 }
 return idx;
}
using Pair=array<State,2>;
const int lengths[]={3,6,12,24,48};
int main(int argc,char**argv){
 int seed=atoi(argv[1]);D=3;rt=.0625;LV=6;
 init(base,seed);calibrate(base,X,seed);
 cout<<setprecision(14);
 for(string mode:{"W","H","C","CR"})for(int ep:{0,512}){
  z=base;
  ifstream in("states/"+to_string(seed)+"_"+mode+"_"+to_string(ep),ios::binary);
  in.read((char*)z.w,sizeof z.w);in.read((char*)z.del,sizeof z.del);assert(in&&in.peek()==EOF);
  Pair cue;State empty;
  for(int j:{0,1})for(int t=0;t<3;t++)cue[j].step(z,3*j);
  map<int,Pair> ref;
  auto stretch=[&](Pair p){
   map<int,Pair> levels;int t=0;
   for(int l:lengths){while(t<l){for(auto& h:p)h.step(z,1);t++;}levels[l]=p;}
   return levels;
  };
  ref=stretch(cue);
  map<int,array<string,2>> natural;
  auto log=[&](const Pair& p,int l,string when,string op,string group){
   int diff=0;double fatigue=0;
   for(int i=0;i<N;i++)if(sen[i]<0){
    for(int t=0;t<3;t++)diff+=p[0].h[t][i]!=p[1].h[t][i];
    fatigue+=abs(p[0].f[i]-p[1].f[i]);
   }
   cout<<seed<<','<<mode<<','<<ep<<','<<l<<','<<when<<','<<op<<','<<group<<','<<diff<<','<<fatigue/(N-SN);
   for(int j:{0,1}){
    string y=p[j].read(z);
    if(when=="base"){
     natural[l][j]=y;
     if(l==3){
      z.run(stim(X[j]),6,9);
      for(int t=0;t<3;t++)for(int k=0;k<SN;k++)assert(y[32*t+k]-'0'==z.x[t+9][2*k]);
     }
    }
    if(op=="swap"&&group=="SIF")assert(y==natural[l][1-j]);
    if(op=="swap"&&group=="S"&&when=="late")assert(y==natural[l][j]);
    if(op=="zero"&&group=="SIF")assert(!diff&&fatigue==0);
    cout<<','<<decode(y)<<','<<y;
   }
   cout<<'\n';
  };
  for(int l:lengths)log(ref[l],l,"base","none","none");
  if(!ep)continue;
  for(string op:{"zero","swap"})for(string g:{"S","I","F","SI","SIF"}){
   auto patch=[&](const Pair& p){
    Pair out=p;
    for(int j:{0,1})out[j].patch(op=="swap"?p[1-j]:empty,g);
    return out;
   };
   auto early=stretch(patch(cue));
   for(int l:lengths){
    log(early[l],l,"early",op,g);
    log(patch(ref[l]),l,"late",op,g);
   }
  }
 }
}
