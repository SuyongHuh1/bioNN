// Includes the frozen trial selector plus Scenario and ageAll from reuse.cpp.
struct Life{
 Scenario s;
 int y[4][4][4]{};
 explicit Life(int seed):s(seed){
  mt19937 gen(seed+50170);
  for(int g=0;g<4;g++){
    int shift=(s.dest[1][g][0]-s.dest[0][g][0]+4)%4;
    vector<int> v;
    for(int d=1;d<4;d++)if(d!=shift)v.push_back(d);
    shuffle(v.begin(),v.end(),gen);
    for(int x=0;x<4;x++){
      for(int r:{0,1})y[r][g][x]=s.dest[r][g][x];
      for(int r:{2,3})y[r][g][x]=(s.dest[0][g][x]+v[r-2])%4;
      set<int> seen;for(int r=0;r<4;r++)seen.insert(y[r][g][x]);
      assert(seen.size()==4);
    }
  }
 }
 Hist cue(int r,int k)const{
   Hist h=s.cue(r%2,k);
   if(r>=2)swap(h[4],h[5]);
   return h;
 }
};
struct Totals{int count=0,correct=0,far=0,skip=0,badskip=0;};
struct Choice{int j,answer;bool far;};
Choice predict(Selector&m,Hist h,int x,int g){
 if(!m.active)return {-1,-1,true};
 bool fresh=false,far=false;
 int j=m.match(h,false,false,fresh,far);
 m.comparisons+=6LL*m.active*m.d;
 State z{};
 return {j,m.slots[j].b.run.m.step(x,g,z),far};
}
// No identity, world, branch, phase of life, or future sequence in this function.
int observe(Selector&m,char rule,Choice prediction,Hist h,int x,int g,int observed,
            bool readPhase,Totals& cnt){
 int j=prediction.j;
 bool fresh=false;
 cnt.count++;cnt.correct+=prediction.answer==observed;cnt.far+=prediction.far;
 if(prediction.far){
    if(j>=0&&(rule=='N'||(rule=='P'&&prediction.answer==observed))){
       cnt.skip++;cnt.badskip+=prediction.answer!=observed;return -1;
    }
    if(m.active<CAP){j=m.active++;fresh=true;}else m.miss++;
 }
 assert(j>=0);
 auto& slot=m.slots[j];Keys z=m.trace(h);
 for(int a=0;a<6;a++)for(int b=0;b<m.d;b++){
    auto& w=slot.b.key[a][b];
    w=m.hw.update(w,z[a][b],slot.gain[a][b],fresh,m.keyChanges);
 }
 State q{};
 if(!readPhase)slot.b.run.m.base.see(x,g,observed);
 else slot.b.run.teach(x,g,observed,q);
 m.writes++;
 return j;
}
Totals phase(Selector&m,const Life&s,int stage,char policy){
 Totals count;
 bool varied=stage%2;
 mt19937 gen(m.seed+373173+stage);
 int from=stage==2?2:0,to=stage<2?2:4;
 for(int e=0;e<=(varied?0:40);e++){
    vector<Item> items;
    for(int i=from;i<to;i++)for(int k=varied?1:0;k<=(varied?15:0);k++)
     for(int g=0;g<4;g++)for(int x=0;x<4;x++)
      for(int r=0;r<(varied?1:e?2:6);r++)items.push_back({i,k,g,x});
    shuffle(items.begin(),items.end(),gen);
    array<bool,CAP> touched{};
    char rule=(policy=='F')?(stage==0?'T':'N'):policy;
    for(auto [i,k,g,x]:items){
      Hist h=s.cue(i,k);
      auto before=predict(m,h,x,g);
      int observed=s.y[i][g][x];
      int j=observe(m,rule,before,h,x,g,observed,e!=0,count);
      if(j>=0)touched[j]=true;
    }
    for(int j=0;j<m.active;j++)if(varied||touched[j]){
      if(e==0)m.slots[j].b.run.rest();
      else if(e%10==0)m.slots[j].b.run.prune(0,0);
    }
 }
 return count;
}
void assess(Selector m,const Life&s,int stage,char rule,Totals cnt){
 ageAll(m);
 for(int i=0;i<(stage<2?2:4);i++)for(int k=0;k<16;k++){
   bool fresh,req;
   int j=m.match(s.cue(i,k),false,false,fresh,req);
   auto &q=m.slots[j].b.run.m;
   int single=0,whole=0,last=0,both=0,tot=0;
   for(int x=0;x<4;x++)for(int g=0;g<4;g++){
     State init{};single+=q.step(x,g,init)==s.y[i][g][x];
     for(int h=0;h<4;h++)for(int l=0;l<4;l++){
       auto chain=[&](int a,int b){
         State z{};int p=x,r=x;bool ok=true;
         for(int op:{a,b,l}){
           p=q.step(p,op,z);r=s.y[i][op][r];ok&=p==r;
         }
         return array<int,3>{p,r,ok};
       };
       auto v=chain(g,h);whole+=v[2];last+=v[0]==v[1];
       if(g<h){
         auto u=chain(h,g);
         if(u[1]!=v[1]){tot++;both+=u[0]==u[1]&&v[0]==v[1];}
       }
     }
   }
   cout<<m.seed<<','<<rule<<','<<stage<<','<<i<<','<<k<<','<<j<<','<<single<<','<<whole<<','<<last<<','
       <<both<<','<<tot<<','<<m.active<<','<<m.miss<<','<<m.writes<<','<<m.keyChanges<<','<<cnt.count
       <<','<<cnt.correct<<','<<cnt.far<<','<<cnt.skip<<','<<cnt.badskip<<'\n';
 }
}
int main(int argc,char**argv){
 assert(argc==3);gate='K';setMode(-2);
 int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
   Life life(seed);
   for(char a:string("TPNF")){
     Selector m(seed,'T',.030f,48,joint());
     int exposures=0,discarded=0;
     for(int stage=0;stage<4;stage++){
       auto count=phase(m,life,stage,a);
       exposures+=count.count;discarded+=count.skip;
       assert(m.writes==exposures-discarded);
       assess(m,life,stage,a,count);
     }
     assert(exposures==6944);
   }
 }
}
