// Appended after the frozen trajectory selector, ageAll, predict and observe.
using Four=array<int,4>;
constexpr int reps=64;
constexpr int U0=0,V0=1,BR=2,POST=3; // experimenter only
struct Stimulus { Hist cue; int x,g,y; };
struct Task{
 int seed;
 array<Hist,3> h{};
 Four op{0,1,2,3}, target[4], offset{0,1,2,3};
 int pivot,delta;
 int cmd[4][reps][33]{};
 Task(int s):seed(s){
   mt19937 r(s+192004);
   auto perm=[&](){Four a{0,1,2,3};shuffle(a.begin(),a.end(),r);return a;};
   auto a=perm();
   array<Four,3> ord{{Four{0,1,2,3},Four{1,2,0,3},Four{2,0,1,3}}};
   shuffle(ord.begin(),ord.end(),r);
   int u=r()%4,v=r()%4;
   for(int i=0;i<3;i++)h[i]={a[ord[i][0]],a[ord[i][1]],a[ord[i][2]],a[3],u,v};
   op=perm();offset=perm();for(auto& f:target)f=perm();
   pivot=r()%4;delta=1+r()%3;
   mt19937 c(s+310023);
   for(auto& length:cmd)for(auto& path:length)for(int&g:path)g=c()%2;
 }
 int next(int id,int x,int k,bool minus)const{
   int add=(k==BR?offset[id]:(minus&&id==2&&k==POST?delta:0));
   return (target[k][x]+add)%4;
 }
 Stimulus item(int id,int x,int k,bool minus)const{
   return {h[id],x,op[k],next(id,x,k,minus)};
 }
 vector<Stimulus> lessons(int phase,bool minus,int round)const{
   mt19937 gen(seed+291774+123*phase+round);
   vector<Stimulus> batch;
   auto add=[&](int i,int k){for(int x=0;x<4;x++)batch.push_back(item(i,x,k,minus));};
   if(phase==0){add(0,U0);add(1,V0);add(0,BR);add(1,BR);}
   if(phase==1)add(2,BR);
   if(phase==2)add(0,POST);
   if(phase==3)add(2,POST);
   shuffle(batch.begin(),batch.end(),gen);
   if(phase==1)batch.insert(batch.begin(),item(2,pivot,U0,minus));
   return batch;
 }
};
struct History{
 long long items=0,ok=0,keyWrites=0,borrow=0,skipped=0,reads=0;
 array<int,CAP> taught{}; int initial=-1;
};
// H stores only observed pairs. No path IDs or future values in any controller.
struct Lookup{
 Hist key{};
 int out[4][4]{};
 Lookup(){for(auto& a:out)fill_n(a,4,-1);}
};
struct NetStudy:Selector{
 array<Lookup,CAP> table{};
 History cost;
 long long recorded=0;
 NetStudy(int s,char rule):Selector(s,'T',.030f,48,joint()){
   arm=rule;
   if(arm=='X')active=1;
 }
 int digital(const Hist& h,bool exact)const{
   int w=-1,best=7;
   for(int j=0;j<active;j++){
     int d=0;for(int i=0;i<6;i++)d+=h[i]!=table[j].key[i];
     if(d<best){w=j;best=d;}
   }
   return exact&&best!=0?-1:w;
 }
 bool linked()const{return arm=='D'||arm=='S'||arm=='C';}
 bool support(int j,int x,int g)const{
   if(j<0||j>=active)return false;
   if(arm=='H')return table[j].out[x][g]>=0;
   auto &b=slots[j].b.run.m.base;
   const auto &m=b.m[x*7+g];
   float top=*max_element(m.c,m.c+4);
   return top>b.k.theta||(arm!='C'&&m.gone);
 }
 int source(int home,int x,int g,bool cut=false)const{
   if(cut||(!linked()&&arm!='H')||support(home,x,g))return home;
   for(int j=0;j<active;j++)if(support(j,x,g))return j;
   return home;
 }
 int selectTest(const Hist& h,bool rotate){
    bool fresh,req;
    int j=arm=='X'?0:arm=='H'?digital(h,false):match(h,false,false,fresh,req);
    assert(j>=0&&j<active);
    return rotate?(j+1)%active:j;
 }
 // q[j] is always driven by the joint output, including at unselected banks.
 using Q=array<State,CAP>;
 int emit(int j,int x,int g,Q &q,bool cut=false,int *ext=nullptr){
   int src=source(j,x,g,cut);
   if(ext)*ext+=src>=0&&src!=j;
   if(arm=='H'){
     if(src<0)return 0;
     return max(0,table[src].out[x][g]);
   }
   if(src<0)return -1;
   int answer=slots[src].b.run.m.step(x,g,q[src]);
   if(linked()&&!cut)for(int k=0;k<active;k++)if(k!=src){
     auto &m=slots[k].b.run.m;
     for(int d=0;d<DIM;d++)q[k][d]=m.dead[d]?0:.5f*q[k][d]+m.base.u[DIM*x+d];
   }
   return answer;
 }
 struct Ticket{int home,src,guess; bool far;};
 Ticket before(const Hist& h,int x,int g){
   if(arm=='P'||arm=='T'){
     auto a=predict(*this,h,x,g);
     return {a.j,a.j,a.answer,a.far};
   }
   int j=-1;
   if(arm=='H'){
     j=digital(h,true);
     int query=digital(h,false);Q q{};
     return {j,source(query,x,g),emit(query,x,g,q),j<0};
   }
   if(arm=='X')j=0;
   else if(active){
     bool fresh,far;j=match(h,false,false,fresh,far);comparisons+=6LL*active*d;
     if(far)j=-1;
   }
   int k=source(j,x,g);
   State z{};
   return {j,k,k<0?-1:slots[k].b.run.m.step(x,g,z),j<0};
 }
 // y is consumed only after a frozen prediction. No task object, role or slot label.
 void arrive(Ticket t,const Hist& h,int x,int g,int y,bool read,History &batch){
   if(batch.items==0)batch.initial=t.guess==y;
   batch.items++;batch.ok+=t.guess==y;batch.borrow+=t.src>=0&&t.src!=t.home;
   int j=t.home;
   if(arm=='P'||arm=='T'){
     Totals unused;
     int at=observe(*this,arm,Choice{j,t.guess,t.far},h,x,g,y,read,unused);
     if(at<0){batch.skipped++;return;}
     if(read)batch.reads++;
     batch.keyWrites++;batch.taught[at]++;recorded++;return;
   }
   bool borrowed=t.src>=0&&t.src!=j;
   if(t.far){
     assert(active<CAP);j=active++;
   }
   if(arm=='H'){
     if(t.far)table[j].key=h;
     table[j].out[x][g]=y;
     batch.keyWrites+=t.far;batch.taught[j]++;recorded++;return;
   }
   auto &slot=slots[j];
   if(arm!='X'){
     auto key=trace(h);
     for(int a=0;a<6;a++)for(int d=0;d<48;d++){
       auto&w=slot.b.key[a][d];
       w=hw.update(w,key[a][d],slot.gain[a][d],t.far,keyChanges);
     }
     batch.keyWrites++;
   }
   if((arm=='S'||arm=='C')&&borrowed&&t.guess==y){batch.skipped++;return;}
   State z{};
   if(read){slot.b.run.teach(x,g,y,z);batch.reads++;}
   else slot.b.run.m.base.see(x,g,y);
   batch.taught[j]++;recorded++;
 }
 void consolidate(const History& batch,int round){
   if(arm=='H')return;
   for(int j=0;j<active;j++)if(batch.taught[j]){
     if(round==6)slots[j].b.run.rest();
     if(round>6&&(round-6)%20==0)slots[j].b.run.prune(0,0);
   }
 }
};
void accumulateHistory(History &a,const History& b){
   a.items+=b.items;a.ok+=b.ok;a.keyWrites+=b.keyWrites;a.borrow+=b.borrow;
   a.skipped+=b.skipped;a.reads+=b.reads;
   for(int j=0;j<CAP;j++)a.taught[j]+=b.taught[j];
}
constexpr int delays[]={0,2,8,32};
// At most three items per snapshot, except fragmentation in historical P/T.
struct Metric{
 int uv=0,hidden=0,branch=0,post=0,other=0,pcode=0;
 int pre=0,fork=0,through=0,chain=0,end=0,borrowed=0;
};
int nz(const Run&r){
 int count=0;
 for(auto& head:r.m.h){
   for(float x:head.b)count+=x!=0;
   for(auto& row:head.R)for(float v:row)count+=v!=0;
 }
 return count;
}
void test(NetStudy m,const Task&t,int phase,int round,int world,History phaseCost,
          History first,History latest,char label,int foreign){
 int heads=0,flags=0,supports=0,direct=0;
 for(int j=0;j<m.active;j++){
   auto&r=m.slots[j].b.run;
   heads+=nz(r);
   for(int x=0;x<4;x++)for(int g=0;g<4;g++){
     auto &q=r.m.base.m[x*7+g];
     flags+=q.gone;supports+=m.support(j,x,g);
     direct+=*max_element(q.c,q.c+4)>r.m.base.k.theta;
   }
 }
 if(m.arm!='H')ageAll(m);
 bool cut=label=='L',rotate=label=='J',minus=world<0;
 int home[3];
 for(int i=0;i<3;i++)home[i]=m.selectTest(t.h[i],rotate);
 for(int l=0;l<4;l++){
   Metric mtr[3];
   int pair=0;
   for(int i=0;i<3;i++){
     auto &a=mtr[i];
     int j=home[i];
     for(int x=0;x<4;x++)for(int k=0;k<4;k++){
       NetStudy::Q q{};
       int y=m.emit(j,x,t.op[k],q,cut,&a.other);
       bool ok=y==t.next(i,x,k,minus);
       if(k<=1){
         a.uv+=ok;
         if(i<2?k!=i:(k!=0||x!=t.pivot))a.hidden+=ok;
       }
       if(k==BR)a.branch+=ok;
       if(k==POST){a.post+=ok;a.pcode|=y<<(2*x);}
     }
   }
   for(int path=0;path<reps;path++){
     bool all=true;
     for(int i=0;i<3;i++){
       Metric& a=mtr[i];
       int x=path%4,y=x;bool good=true;
       NetStudy::Q q{};
       auto tick=[&](int k){
         y=m.emit(home[i],y,t.op[k],q,cut,&a.borrowed);
         x=t.next(i,x,k,minus);
         good&=x==y;
       };
       for(int s=0;s<delays[l];s++)tick(t.cmd[l][path][s]);
       a.pre+=good;
       tick(BR);a.fork+=good;
       if(phase>0||i<2)all&=good;
       tick(t.cmd[l][path][delays[l]]);a.through+=good;
       tick(POST);a.chain+=good;a.end+=x==y;
     }
     pair+=all;
   }
   for(int i=0;i<3;i++){
     auto &a=mtr[i];
     cout<<t.seed<<','<<label<<','<<phase<<','<<round<<','<<world<<','<<delays[l]<<','<<i
      <<','<<home[i]<<','<<m.active<<','<<m.miss<<','<<m.recorded<<','<<m.cost.keyWrites<<','<<m.keyChanges
      <<','<<heads<<','<<supports<<','<<direct<<','<<flags<<','<<foreign
      <<','<<phaseCost.items<<','<<phaseCost.ok<<','<<phaseCost.borrow<<','<<phaseCost.skipped<<','<<phaseCost.reads
      <<','<<first.initial<<','<<first.ok<<','<<latest.ok
      <<','<<a.uv<<','<<a.hidden<<','<<a.branch<<','<<a.post<<','<<a.pcode<<','<<a.other
      <<','<<a.pre<<','<<a.fork<<','<<pair<<','<<a.through<<','<<a.chain<<','<<a.end<<','<<a.borrowed<<'\n';
   }
 }
}
bool sameOperand(const Slot& a,const Slot& b){
 auto& x=a.b.run.m;auto& y=b.b.run.m;
 if(a.b.key!=b.b.key||x.base.u!=y.base.u||x.base.W!=y.base.W||x.base.now!=y.base.now)return false;
 for(int g=0;g<7;g++)if(x.h[g].R!=y.h[g].R||x.h[g].b!=y.h[g].b)return false;
 for(int k=0;k<84;k++){
   auto &p=x.base.m[k];auto &q=y.base.m[k];
   if(!equal(p.c,p.c+4,q.c)||p.gone!=q.gone)return false;
 }
 return true;
}
void trainStage(NetStudy &m,const Task&t,int phase,int world=1){
 auto snapshot=m;
 int aHome=-1;
 if(phase==2)aHome=snapshot.selectTest(t.h[0],false);
 History stage,first,rested;
 for(int r=1;r<=86;r++){
   History now;
   for(auto sample:t.lessons(phase,world<0,r)){
     auto prior=m.before(sample.cue,sample.x,sample.g);
     m.arrive(prior,sample.cue,sample.x,sample.g,sample.y,r>6,now);
   }
   if(r==1)first=now;
   accumulateHistory(stage,now);accumulateHistory(m.cost,now);
   assert(m.recorded+m.cost.skipped==m.cost.items);
   accumulateHistory(rested,now);
   if(r==6||(r>6&&r%2==0)){
     m.consolidate(rested,r);rested={};
   }
   if(r==86||((phase==1||phase==3)&&(r==1||r==2||r==6||r==16))){
     int foreign=0;
     if(phase==2){
       for(int j=0;j<m.active;j++)if(j!=aHome){
         foreign+=stage.taught[j];
         if(j<snapshot.active&&stage.taught[j]==0&&m.arm!='H'&&!sameOperand(snapshot.slots[j],m.slots[j]))foreign++;
       }
     }
     for(int w:{1,-1})if(phase==3?w==world:true){
       for(char label:m.arm=='S'?string("SLJ"):string(1,m.arm))
         test(m,t,phase,r,w,stage,first,now,label,foreign);
     }
   }
 }
}
int main(int argc,char**argv){
 assert(argc==3);gate='K';setMode(-2);
 int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
   Task t(seed);
   for(char arm:string("TPXSDCH")){
     NetStudy net(seed,arm);
     for(int p=0;p<3;p++)trainStage(net,t,p);
     assert(net.cost.items==25*86);
     for(int w:{1,-1}){
        auto copy=net;trainStage(copy,t,3,w);assert(copy.cost.items==29*86);
     }
   }
 }
}
