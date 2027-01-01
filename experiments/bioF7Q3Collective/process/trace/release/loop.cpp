// Concatenated after release.cpp without main. Same physical Run, no hidden bank.
constexpr int lags[]={0,2,3,8,15,16,31,32};
using Sequence=vector<int>;
Task world(int seed,char prior){
 Task t(seed,0);
 auto order=t.sym;
 mt19937 r(seed+45621);shuffle(order.begin(),order.end(),r);
 for(int i=0;i<4;i++){
   t.rule[3][order[i]]=order[(i+1)%4];
   t.rule[4][order[i]]=order[(i+2)%4];
 }
 if(prior!='N'){
   t.out={t.sym[2],t.sym[1],t.sym[0],t.sym[3]};
   if(prior=='B')swap(t.out[0],t.out[1]);
 }
 return t;
}
vector<Sequence> makeCommands(int seed,int L){
 mt19937 r(seed+130219+L);
 vector<Sequence> trials;
 for(int j=0;j<8;j++){
   Sequence v(L);
   for(;;){
     int sum=0;
     for(int&k:v){k=3+r()%2;sum+=k-2;}
     if(sum%4==0&&(L<8||find(trials.begin(),trials.end(),v)==trials.end()))break;
   }
   trials.push_back(v);
 }
 return trials;
}
struct SequenceLog{
 int changes=0,diff=0,first=-1,second=-1;
};
// Only the shared x,z and command enter each common tick. p is overwritten inside the tick.
int advanceLoop(Model&m,Arrived &at,int c,int f,int move,int merge,char mode){
 int pulse=-1;
 if(mode!='P')pulse=m.step(c,f,at.z);
 at.x=m.step(at.x,move,at.z);
 if(mode!='P')m.step(mode=='Y'?c:pulse,merge,at.z);
 return pulse;
}
// Interventions and correctness logs only. The two streams have independent fast states.
Pair walkPair(Model&m,const Task&t,const Sequence&cmd,char mode,char mid='N',SequenceLog*log=nullptr){
 auto p=pairAt(m,t,false);
 int ref=t.sym[3],prev[2]={-1,-1};
 for(size_t k=0;k<cmd.size();k++){
   if(k==cmd.size()/2){
     if(mid=='Z')p[0].z=p[1].z=State{};
     if(mid=='X')swap(p[0].z,p[1].z);
   }
   ref=t.rule[cmd[k]][ref];
   int pulse[2];
   for(int i:{0,1}){
     pulse[i]=advanceLoop(m,p[i],t.sym[3],t.g[FORK],t.g[cmd[k]],t.g[MERGE],mode);
     p[i].ok&=p[i].x==ref;
     if(log&&k>0)log->changes+=prev[i]!=pulse[i];
     prev[i]=pulse[i];
   }
   if(log){
     log->diff+=pulse[0]!=pulse[1];
     if(k==0){log->first=pulse[0];log->second=pulse[1];}
   }
 }
 assert(ref==t.target);
 return p;
}
bool readBoth(Model&m,const Task&t,const Pair&p,bool exchange=false){
 bool a=true;
 for(int i:{0,1})a&=probe(m,t,p,i,FORK,t.out[exchange?1-i:i],'N').all();
 return a;
}
void emitRead(Run& r,const Task&t,char prior,int ab){
 Model m=r.m;if(ab)age(m,t.seed);
 for(int lag:lags){
   auto cmds=makeCommands(t.seed,lag);
   for(char policy:string("PRY")){
     for(int j=0;j<8;j++){
       auto&cmd=cmds[j];SequenceLog log;
       Pair p=walkPair(m,t,cmd,policy,'N',&log);
       int hit=0,full=0,last=0;
       for(int i:{0,1}){
         auto a=probe(m,t,p,i,FORK,t.out[i],'N');hit+=a.branch;full+=a.whole;last+=a.end;
       }
       bool clear=false,swapOK=false;
       int oldG=1;for(int i:{0,1})oldG&=probe(m,t,p,i,CHANGE,t.out[2],'N').all();
       int opposite=readBoth(m,t,p,true);
       if(lag>0){
          clear=readBoth(m,t,walkPair(m,t,cmd,policy,'Z'));
          swapOK=readBoth(m,t,walkPair(m,t,cmd,policy,'X'),true);
          assert(!clear);
       }
       cout<<t.seed<<','<<prior<<','<<ab<<','<<lag<<','<<j<<','<<policy<<",F,N,"
           <<(p[0].ok&&p[1].ok)<<','<<hit<<','<<full<<','<<last<<','<<(full==16)
           <<','<<swapOK<<','<<clear<<','<<log.changes<<','<<log.diff<<','<<distanceZ(p[0].z,p[1].z)
           <<",0,0,0,0,"<<oldG<<','<<opposite<<'\n';
     }
   }
 }
}
void emitG(Twin&tw,const Task&t,char prior,char policy,char kind,char how){
 auto cmds=makeCommands(t.seed,32);
 for(int ab:{0,1}){
   array<Model,2> both{tw.left.m,tw.right.m};
   if(ab)for(auto& m:both)age(m,t.seed);
   for(int j=0;j<8;j++){
     int pre=1,ok=1,old=1,zero=1,reverse=1,chosen=0,spared=0,hit=0,full=0,end=0;
     for(int side:{0,1}){
       Model&m=both[side];auto p=walkPair(m,t,cmds[j],policy);
       pre&=p[0].ok&&p[1].ok;
       old&=readBoth(m,t,p);
       for(int i:{0,1}){
         int y=t.out[i==side?3:2];
         auto a=probe(m,t,p,i,CHANGE,y,'N');
         hit+=a.branch;full+=a.whole;end+=a.end;
         ok&=a.all();
         zero&=probe(m,t,p,i,CHANGE,y,'Z').all();
         reverse&=probe(m,t,p,i,CHANGE,t.out[i==side?2:3],'N').all();
         if(i==side)chosen+=a.all();else spared+=a.all();
       }
     }
     assert(!zero);
     if(how=='Z')assert(!ok&&!reverse);
     cout<<t.seed<<','<<prior<<','<<ab<<",32,"<<j<<','<<policy<<','<<kind<<','<<how<<','
         <<pre<<','<<hit<<','<<full<<','<<end<<','<<(old&&ok)<<','<<(old&&reverse)<<','<<zero
         <<",0,0,0,"<<chosen<<','<<spared<<','<<old<<','<<ok<<",0,0\n";
   }
 }
}
void learnLater(Run& origin,const Task&t,char prior,char policy){
 auto input=makeCommands(t.seed,32).front();
 // G never participates in the common computation. Share a fresh upstream rollout
 // across paired counterfactuals, whose U,W and all other heads must be identical.
 for(char kind:string("IR")){
   Twin actual(origin),erase(origin),crossed(origin);
   mt19937 r(t.seed+35354);
   int reps=kind=='I'?6:640;
   for(int n=0;n<reps;n++){
     int first=r()%2;
     for(int s=0;s<(kind=='I'?1:2);s++){
       int isnew=kind=='I'||s==first;
       int observation=t.out[2+isnew];
       auto pair=walkPair(origin.m,t,input,policy);
       for(int i:{0,1})assert(pair[i].ok&&pair[i].x==t.target);
       for(int side:{0,1}){
         int j=isnew?side:1-side;
         // Same terminal external observation at the actual input. Only z is intervened on.
         auto z=pair[j].z,other=pair[1-j].z;State blank{};
         actual.at(side).teach(pair[j].x,t.g[CHANGE],observation,z);
         erase.at(side).teach(pair[j].x,t.g[CHANGE],observation,blank);
         crossed.at(side).teach(pair[j].x,t.g[CHANGE],observation,other);
       }
     }
   }
   for(auto* u:{&actual,&erase,&crossed})for(int i:{0,1}){
     Model&a=u->at(i).m;
     assert(a.base.u==origin.m.base.u&&a.base.W==origin.m.base.W);
     for(int g=0;g<7;g++)if(g!=t.g[CHANGE])assert(a.h[g].R==origin.m.h[g].R&&a.h[g].b==origin.m.h[g].b);
   }
   emitG(actual,t,prior,policy,kind,'N');
   emitG(erase,t,prior,policy,kind,'Z');
   emitG(crossed,t,prior,policy,kind,'X');
 }
}
int main(int argc,char**argv){
 assert(argc==3);gate='K';setMode(-2);
 int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);cout<<setprecision(11);
 for(int s=atoi(argv[1]);s<=atoi(argv[2]);s++)for(char prior:string("NAB")){
   auto t=world(s,prior);auto r=initial(t);
   for(int ab:{0,1})emitRead(r,t,prior,ab);
   for(char policy:string("PR"))learnLater(r,t,prior,policy);
 }
}
