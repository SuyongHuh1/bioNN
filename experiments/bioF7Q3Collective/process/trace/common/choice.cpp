// After common.cpp (without main). No change to observe(), arrive() or the Q3 cell.
// Slots with a response at the same address need not be compatible.
struct Multiple{
 Task t;
 Four states{0,1,2,3};
 Multiple(int s):t(s){mt19937 gen(s+600152);shuffle(states.begin(),states.end(),gen);}
 bool shown(int x)const{return x==states[0]||x==states[1];}
 int matched(int x,int side)const{return (t.target[POST][x]+side*t.delta)%4;}
 vector<Stimulus> batch(bool teachC,int side,int r)const{
   vector<Stimulus> v;
   for(int x:states){
     if(!teachC)for(int j:{0,1})v.push_back({t.h[j],x,t.op[POST],matched(x,j)});
     else if(shown(x))v.push_back({t.h[2],x,t.op[POST],matched(x,side)});
   }
   mt19937 gen(t.seed+701862+teachC*100+r);
   shuffle(v.begin(),v.end(),gen);
   return v;
 }
};
void part(NetStudy&m,const vector<Stimulus>&items,int r,History&group){
  History now;
  for(auto sample:items){
    auto ref=m.before(sample.cue,sample.x,sample.g);
    m.arrive(ref,sample.cue,sample.x,sample.g,sample.y,r>6,now);
  }
  accumulateHistory(m.cost,now);accumulateHistory(group,now);
  if(r==6||(r>6&&r%2==0)){m.consolidate(group,r);group={};}
  assert(m.recorded+m.cost.skipped==m.cost.items);
}
struct Reader{
 NetStudy &m;
 bool compare;
 int probes=0,lookups=0,ties=0,other=0;
 int zero(int j,int x,int g){
   probes++;
   if(m.arm=='H')return m.table[j].out[x][g];
   State z{};return m.slots[j].b.run.m.step(x,g,z);
 }
 // No schedule, outcome, representative, group, hidden state list or task is an argument.
 int pick(int j,int x,int g){
   if(!compare||m.support(j,x,g))return m.source(j,x,g);
   array<int,CAP> candidates{};
   int n=0;
   for(int k=0;k<m.active;k++)if(m.support(k,x,g))candidates[n++]=k;
   if(n<2)return n?candidates[0]:j;
   lookups++;
   int best=-4,src=-1,count=0;
   for(int a=0;a<n;a++){
     int k=candidates[a],score=0;
     for(int u=0;u<4;u++)if(u!=x&&m.support(j,u,g)&&m.support(k,u,g)){
       int left=zero(j,u,g),right=zero(k,u,g);
       score+=left==right?1:-1;
     }
     if(score>best){best=score;src=k;count=1;}
     else if(score==best)count++;
   }
   ties+=count>1;
   return src;
 }
 int step(int home,int x,int g,NetStudy::Q&q){
   int j=pick(home,x,g);other+=j!=home;
   if(m.arm=='H')return max(0,m.table[j].out[x][g]);
   int y=m.slots[j].b.run.m.step(x,g,q[j]);
   for(int k=0;k<m.active;k++)if(k!=j){
     auto &a=m.slots[k].b.run.m;
     for(int d=0;d<DIM;d++)q[k][d]=a.dead[d]?0:.5f*q[k][d]+a.base.u[DIM*x+d];
   }
   return y;
 }
};
void measure(NetStudy m,const Multiple&w,int side,int n){
 if(m.arm!='H')ageAll(m);
 auto&t=w.t;int g=t.op[POST];
 int home[3];for(int i=0;i<3;i++)home[i]=m.selectTest(t.h[i],false);
 for(bool ranking:{false,true}){
   Reader a{m,ranking};
   int seen=0,novel=0,reverse=0,old=0,saved=0;
   for(int x=0;x<4;x++){
     for(int i:{0,1}){
        NetStudy::Q z{};old+=a.step(home[i],x,g,z)==w.matched(x,i);
     }
     NetStudy::Q q{};
     int ans=a.step(home[2],x,g,q);
     if(w.shown(x)){seen+=ans==w.matched(x,side);saved+=m.support(home[2],x,g);}
     else{novel+=ans==w.matched(x,side);reverse+=ans==w.matched(x,1-side);}
   }
   assert(novel+reverse<=2);
   for(int l:{2,3}){
     Reader b{m,ranking};
     int length=delays[l],total=0,common=0,chain=0,last=0,inv=0,invlast=0;
     for(int col=0;col<16;col++)for(int start=0;start<4;start++){
        int path=4*col;bool joint=true;
        for(int i=0;i<3;i++){
          int x=start,p=start;bool good=true;
          NetStudy::Q q{};
          auto advance=[&](int k){
             p=b.step(home[i],p,t.op[k],q);
             x=t.next(i,x,k,false);good&=p==x;
          };
          for(int j=0;j<length;j++)advance(t.cmd[l][path][j]);
          advance(BR);joint&=good;
          advance(t.cmd[l][path][length]);
          p=b.step(home[i],p,g,q);
          if(i==2&&!w.shown(x)){
             total++;
             bool exact=p==w.matched(x,side),opposite=p==w.matched(x,1-side);
             chain+=good&&exact;last+=exact;inv+=good&&opposite;invlast+=opposite;
          }
        }
        common+=joint;
     }
     assert(total==32&&chain+inv<=32&&last+invlast<=32);
     cout<<t.seed<<','<<m.arm<<','<<ranking<<','<<side<<','<<n<<','<<length
       <<','<<m.active<<','<<m.recorded<<','<<home[0]<<','<<home[1]<<','<<home[2]
       <<','<<saved<<','<<old<<','<<seen<<','<<novel<<','<<reverse<<','<<common
       <<','<<chain<<','<<last<<','<<inv<<','<<invlast<<','<<a.probes<<','<<a.lookups<<','<<a.ties
       <<','<<b.probes<<','<<b.lookups<<','<<b.ties<<','<<b.other<<'\n';
   }
 }
}
int main(int argc,char**argv){
 assert(argc==3);gate='K';setMode(-2);
 int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
   Multiple w(seed);
   for(char rule:string("SDH")){
     NetStudy m(seed,rule);
     for(int p=0;p<3;p++){
       History group;
       for(int r=1;r<=86;r++)part(m,p<2?w.t.lessons(p,false,r):w.batch(false,0,r),r,group);
     }
     assert(m.cost.items==29*86);
     for(int side:{0,1}){
       NetStudy fork=m;History group;
       measure(fork,w,side,0);
       for(int r=1;r<=86;r++){
         part(fork,w.batch(true,side,r),r,group);
         if(r==1||r==6||r==86)measure(fork,w,side,r);
       }
       assert(fork.cost.items==31*86);
     }
   }
 }
}
