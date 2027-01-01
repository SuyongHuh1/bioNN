// Standalone study. Reuse the actual upstream cell, device and WTA implementation.
#define main upstream_main
#include "../online/run.cpp"
#undef main
constexpr int CAP=16;
struct Episode{
 Hist cue;
 Path p; // only first four entries used for finite episodes
 bool finite;
 int value(int i)const{return finite?p.p.at(i):p.at(i);}
};
using Log=array<int,CAP>;
struct Selector:Circuit{
 vector<Log> logbook;
 Selector(int seed,char rule,float limit,int width,Config env):
   Circuit(seed,CAP,width,rule,limit,env),logbook(12){
   if(rule=='L')hw.decay.fill(0);
   if(rule=='X')active=1;
 }
 Keys trace(const Hist& h,int shift=0)const{
   Keys k{};State z{};
   for(int i=0;i<6;i++){z=hw.advance(z,h[(i+shift)%6],f);k[i]=z;}
   return k;
 }
 // Selection has no access to the target trajectory, current label or logs.
 int match(const Hist& h,bool write,bool rotations,bool &fresh,bool &would_open){
   fresh=false;would_open=false;
   if(arm=='X')return 0;
   if(arm=='A'||arm=='K'){
     State z=hw.encodeCue(h,6,f);
     if(arm=='K')return nearest(z,write?1:6,lastdist);
     if(!write&&!rotations)return nearest(z,1,lastdist); // finite A: only the observed onset key
     return select(z,write,fresh);
   }
   int n=rotations?6:1;
   array<Keys,6> z;
   for(int s=0;s<n;s++)z[s]=trace(h,s);
   int best=-1;float low=1e9;
   if(write)comparisons+=6LL*active*d;
   for(int j=0;j<active;j++){
     const auto &u=slots[j].b.key;
     Keys sensed;
     for(int i=0;i<6;i++)for(int k=0;k<d;k++)sensed[i][k]=hw.sense(u[i][k]);
     for(int s=0;s<n;s++){
       float total=0;
       for(int i=0;i<6;i++)for(int k=0;k<d;k++)total+=abs(z[s][i][k]-sensed[i][k]);
       float distance=total/(6*d);
       if(distance<low){low=distance;best=j;}
     }
   }
   would_open=best<0||low>slots[best].threshold;
   if(write&&would_open){
     if(active<cap){fresh=true;return active++;}
     miss++;
   }
   return best;
 }
 float lastdist=0;
 void expose(const Episode&e,int epoch,int i){
   bool fresh=false,req=false;calls++;
   int j=arm=='O'?i:match(e.cue,true,false,fresh,req);
   assert(j>=0&&j<active);
   logbook[i][j]++;writes++;
   auto&slot=slots[j];auto&b=slot.b;
   if(arm!='O'&&arm!='K'&&arm!='X'){
     Keys z;
     if(arm=='A'){
       z[0]=hw.encodeCue(e.cue,6,f);
       if(!e.finite)for(int k=1;k<6;k++)z[k]=hw.advance(z[k-1],e.value(k-1),f);
     }else z=trace(e.cue);
     for(int k=0;k<((arm=='A'&&e.finite)?1:6);k++)for(int l=0;l<d;l++)
       b.key[k][l]=hw.update(b.key[k][l],z[k][l],slot.gain[k][l],fresh,keyChanges);
   }
   State q{};
   for(int k=0;k<(e.finite?3:12);k++){
     if(!epoch)b.run.m.base.see(e.value(k),0,e.value(k+1));
     else b.run.teach(e.value(k),0,e.value(k+1),q);
   }
 }
 void learn(const vector<Episode>&p,int first,int stop){
   mt19937 mix(seed+341+first);
   for(int ep=0;ep<=40;ep++){
     vector<int> order;
     for(int i=first;i<stop;i++)order.insert(order.end(),ep?32:96,i);
     if(stop-first>1)shuffle(order.begin(),order.end(),mix);
     for(int i:order)expose(p[i],ep,i);
     for(int j=0;j<active;j++){
       bool touched=false;for(int i=first;i<stop;i++)touched|=logbook[i][j]>0;
       if(touched){
         if(!ep)slots[j].b.run.rest();
         else if(ep%10==0)slots[j].b.run.prune(0,0);
       }
     }
   }
 }
};
struct Map{
 int owner[CAP]{},used[12]{},top[12]{},id[12]{};
 bool clean=true;
 Map(const Selector&m,int n){
   clean=m.active==n&&m.miss==0;
   for(int i=0;i<n;i++){
     auto&r=m.logbook[i];assert(accumulate(r.begin(),r.end(),0)==1376);
     used[i]=count_if(r.begin(),r.end(),[](int k){return k>0;});
     top[i]=*max_element(r.begin(),r.end());
     id[i]=count(r.begin(),r.end(),top[i])==1?int(max_element(r.begin(),r.end())-r.begin()):-1;
     if(id[i]>=0)owner[id[i]]++;
     if(used[i]!=1||id[i]<0||owner[id[i]]>1)clean=false;
   }
 }
 bool good(int i,int slot)const{return slot==id[i]&&owner[slot]==1;}
};
void record(const Selector&m,const Map&map,string task,string model,int n,int i,int pos,int variant,
            int slot,bool req,int first,int seq,int final,int full,int ev,int middle,int short3){
 cout<<m.seed<<','<<task<<','<<model<<','<<m.hw.c.name<<','<<m.d<<','<<n<<','<<i<<','<<pos<<','<<variant
     <<','<<m.active<<','<<m.miss<<','<<m.comparisons<<','<<m.keyChanges<<','<<map.clean<<','<<map.used[i]
     <<','<<map.top[i]<<','<<map.id[i]<<','<<slot<<','<<map.good(i,slot)<<','<<req<<','<<first<<','<<seq
     <<','<<final<<','<<full<<','<<ev<<','<<middle<<','<<short3<<'\n';
}
void cyclic(Selector m,const vector<Episode>&p,int n,string task,string model){
 m.retain();Map map(m,n);
 for(int i=0;i<n;i++)for(int j=0;j<6;j++){
   m.hw.rd=Rand(m.seed+1200000+2000*(6*i+j));
   Path q=p[i].p;Hist h=pastPath(q,j);bool fresh,req=false;
   int slot=m.arm=='O'?i:m.match(h,false,true,fresh,req);
   auto&r=m.slots[slot].b.run.m;
   State z=encode(h,r.base.u);
   int x=q.at(j),ev=0,full=-1,first=-1,final=-1;bool ok=true;
   for(int k=0;k<3;k++){
      x=r.step(x,0,z);ok&=x==q.at(j+k+1);
      if(!k)first=ok;
      if(k==2)final=x==q.at(j+k+1);
   }
   if(!j){
     z={};x=q.at(0);full=1;
     for(int k=0;k<120;k++){x=r.step(x,0,z);full&=x==q.at(k+1);}
   }
   z=encode(h,r.base.u);
   for(int k=0;k<3;k++)ev+=r.step(q.at(j+k),0,z)==q.at(j+k+1);
   record(m,map,task,model,n,i,j,0,slot,req,first,ok,final,full,ev,-1,-1);
 }
}
void finiteTest(Selector m,const vector<Episode>&p,string name){
 m.retain();Map map(m,2);
 for(int k=0;k<16;k++)for(int i=0;i<2;i++){
   auto&e=p[i];Hist h=e.cue;int base=4*h[0]+h[1],v=(base+k)%16;
   h[0]=v/4;h[1]=v%4;
   // Same label-free observation channel at each probe. Only O receives i.
   m.hw.rd=Rand(m.seed+990173+17*k+2*i);
   bool fresh=false,req=false;
   int slot;
   if(name=="O")slot=i;
   else if(name=="random")slot=uniform_int_distribution<int>(0,m.active-1)(m.pick);
   else if(name=="zero")slot=m.nearest(State{},6,m.lastdist);
   else slot=m.match(h,false,false,fresh,req);
   auto&r=m.slots[slot].b.run.m;
   State z{};int x=e.value(0),first=0,final=0,ev=0,mid=0;bool ok=true;
   for(int t=1;t<=3;t++){
     x=r.step(x,0,z);ok&=x==e.value(t);
     if(t==1)first=ok;
     if(t==3)final=x==e.value(t);
   }
   z={};for(int t=1;t<=3;t++)ev+=r.step(e.value(t-1),0,z)==e.value(t);
   for(int start:{1,2}){
     z={};for(int t=0;t<start;t++)r.step(e.value(t),0,z);
     x=e.value(start);bool cont=true;
     for(int t=start+1;t<=3;t++){x=r.step(x,0,z);cont&=x==e.value(t);}
     mid+=cont;
   }
   // Externally indexed Hamming reference. 2 = no exact hit, ties prefer 0.
   int best=7,guess=0;
   for(int u:{0,1}){
      int dist=0;for(int t=0;t<6;t++)dist+=p[u].cue[t]!=h[t];
      if(dist<best){best=dist;guess=u;}
   }
   assert(guess==i && (best==0)==(k==0));
   record(m,map,"open",name,2,i,0,k,slot,req,first,ok,final,ok,ev,mid,guess==i);
 }
}
vector<Episode> finitePair(int seed){
 mt19937 gen(seed+337901);array<int,4> in{0,1,2,3};
 shuffle(in.begin(),in.end(),gen);int u=gen()%4,v=gen()%4;
 array<int,4> out{0,1,2,3};shuffle(out.begin(),out.end(),gen);
 // Independent random permutations of 3 remaining symbols with distinct first and last.
 array<int,4> pair=out;do{shuffle(pair.begin()+1,pair.end(),gen);}
 while(out[1]==pair[1]||out[3]==pair[3]);
 vector<Episode> p;
 for(int i:{0,1}){
   auto q=i?pair:out;
   p.push_back({{u,v,in[i],in[1-i],in[2],in[3]},Path{0,0,{q[0],q[1],q[2],q[3],0,0}},true});
 }
 return p;
}
void run(int seed,string task,const vector<Episode>&p,string name,Config c,int width=48){
 char arm=name[0]=='A'?'A':name[0];
 float th=name=="A3"?.003f:name=="A20"?.020f:.030f;
 Selector m(seed,arm,th,width,c);
 if(task=="seq"){
   for(int i=0;i<12;i++){
     m.learn(p,i,i+1);
     if(i==2||i==5||i==11)cyclic(m,p,i+1,task,name);
   }
 }else{
   m.learn(p,0,p.size());
   if(task=="open"){
     finiteTest(m,p,name);
     if(name=="T"&&width==48){finiteTest(m,p,"random");finiteTest(m,p,"zero");}
   }else cyclic(m,p,p.size(),task,name);
 }
}
int main(int argc,char**argv){
 assert(argc==3);gate='K';setMode(-2);
 int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
   #include "../split/paths.inc"
   Path p=*find_if(tasks.begin(),tasks.end(),[](auto p){return p.c==0&&p.g==0;});
   int a0=p.at(0),d=p.at(1),b=p.at(2),c=p.at(5);
   Path linked{0,0,{a0,b,d,a0,d,c}};
   vector<Episode> hard={{pastPath(p,0),p,false},{pastPath(linked,0),linked,false}},pool;
   for(auto t:perm)if(t[1]<t[2]){
     Path u{0,0,{t[0],t[3],t[1],t[0],t[3],t[2]}};
     pool.push_back({pastPath(u,0),u,false});
   }
   assert(pool.size()==12);
   auto open=finitePair(seed);
   for(auto cfg:{Config("I"),joint()}){
     for(string s:{"T","A3","A20","O"}){
       run(seed,"hard",hard,s,cfg);run(seed,"open",open,s,cfg);
     }
     run(seed,"seq",pool,"T",cfg);run(seed,"mix",pool,"T",cfg);
     run(seed,"seq",pool,"A20",cfg);
     for(string s:{"X","K"})run(seed,"open",open,s,cfg);
   }
   for(string s:{"T","L"}){
     int dim=s=="T"?8:48;
     run(seed,"hard",hard,s,joint(),dim);
     run(seed,"open",open,s,joint(),dim);
     run(seed,"seq",pool,s,joint(),dim);
   }
   run(seed,"seq",pool,"O",joint());
 }
}
