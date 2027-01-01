// Compiled after trial.cpp excluding main. Same selector and Run.
struct Scenario{
 vector<Episode> pairs;
 int dest[2][4][4]{},observed[2][4][4]{};
 Scenario(int s):pairs(finitePair(s)){
   mt19937 rng(s+91822);
   {
     for(int g=0;g<4;g++){
       array<int,4> p{0,1,2,3};shuffle(p.begin(),p.end(),rng);
       int shift=1+rng()%3;
       for(int x=0;x<4;x++){dest[0][g][x]=p[x];dest[1][g][x]=(p[x]+shift)%4;}
     }
   }
 }
 Hist cue(int id,int k)const{
    Hist h=pairs[id].cue;
    int j=(4*h[0]+h[1]+k)%16;h[0]=j/4;h[1]=j%4;return h;
 }
 int hamming(Hist h)const{
   int low=9,who=-1;
   for(int i:{0,1}){int v=0;for(int k=0;k<6;k++)v+=pairs[i].cue[k]!=h[k];
     if(v<low){low=v;who=i;}}
   return who;
 }
};
struct Item{int i,k,g,x;};
void learnPart(Selector&m,Scenario&s,bool variants){
  mt19937 gen(m.seed+373173+variants);
  for(int epoch=0;epoch<=(variants?0:40);epoch++){
    vector<Item> items;
    for(int i:{0,1})for(int k=variants?1:0;k<=(variants?15:0);k++)
      for(int g=0;g<4;g++)for(int x=0;x<4;x++)
       for(int r=0;r<(variants?1:epoch?2:6);r++)items.push_back({i,k,g,x});
    shuffle(items.begin(),items.end(),gen);
    array<bool,CAP> received{};
    for(auto [i,k,g,x]:items){
       Hist h=s.cue(i,k);bool fresh=false,req=false;
       int j=m.arm=='O'?i:m.match(h,true,false,fresh,req);
       auto &slot=m.slots[j];
       if(m.arm!='O'){
         Keys z=m.trace(h);
         for(int a=0;a<6;a++)for(int b=0;b<m.d;b++){
            auto& w=slot.b.key[a][b];
            w=m.hw.update(w,z[a][b],slot.gain[a][b],fresh,m.keyChanges);
         }
       }
       received[j]=true;
       m.logbook[i][j]++;m.writes++;
       // First and only observed transition. No composition enters training.
       int y=s.dest[i][g][x];State state{};
       if(!variants&&!epoch)s.observed[i][g][x]=y;
       if(epoch==0)slot.b.run.m.base.see(x,g,y);
       else slot.b.run.teach(x,g,y,state);
    }
    for(int j=0;j<m.active;j++)if(received[j]){
       if(!epoch)m.slots[j].b.run.rest();
       else if(epoch%10==0)m.slots[j].b.run.prune(0,0);
    }
  }
}
void ageAll(Selector&m){
   m.retain(); // original M handles all keys, U and g=0
   for(int j=0;j<m.active;j++)for(int g=1;g<4;g++){
     Noise n(4,m.seed+400000*(g+1)+j);
     auto &a=m.slots[j].b.run.m;
     auto w=a.base.W.begin()+4*DIM*g;
     float peak=1e-6;for(int k=0;k<4*DIM;k++)peak=max(peak,abs(w[k]));
     for(int k=0;k<4*DIM;k++)w[k]=n.transfer(w[k],peak,true);
     peak=1e-6;
     for(auto &v:a.h[g].R)for(float e:v)peak=max(peak,abs(e));
     for(auto &v:a.h[g].R)for(float &e:v)e=n.transfer(e,peak,true);
   }
}
void testComposition(Selector m,const Scenario&s,bool after){
 ageAll(m);
 for(string name: (m.arm=='O'?vector<string>{"O"}:vector<string>{"T","random","table"})){
  for(int k=0;k<=15;k++)for(int i:{0,1}){
    Hist h=s.cue(i,k);bool fresh=false,req=false;
    int j;
    if(name=="O")j=i;
    else if(name=="random")j=uniform_int_distribution<int>(0,m.active-1)(m.pick);
    else if(name=="table")j=s.hamming(h);
    else j=m.match(h,false,false,fresh,req);
    // The same retrieved block is probed for all start states and operator sequences.
    auto step=[&](int x,int g,State&z){
      if(name=="table")return s.observed[j][g][x];
      return m.slots[j].b.run.m.step(x,g,z);
    };
    int single=0,whole=0,last=0,sameOrder=0,total=0;
    for(int x=0;x<4;x++)for(int g=0;g<4;g++){
      State z{};
      single+=step(x,g,z)==s.dest[i][g][x];
      for(int l=0;l<4;l++)for(int r=0;r<4;r++){
        auto roll=[&](int a,int b){
          int ref=x,pred=x;State charge{};bool ok=true;
          for(int a0:{a,b,r}){
             pred=step(pred,a0,charge); // no intermediate answers
             ref=s.dest[i][a0][ref];ok&=pred==ref;
          }
          return array<int,3>{ref,pred,ok};
        };
        auto v=roll(g,l);whole+=v[2];last+=v[0]==v[1];
        if(g<l){
          auto u=roll(l,g);
          if(u[0]!=v[0]){total++;sameOrder+=u[0]==u[1]&&v[0]==v[1];}
        }
      }
    }
    int assigned=0;for(int b=0;b<m.active;b++)assigned+=m.logbook[i][b]>0;
    cout<<m.seed<<','<<name<<','<<after<<','<<k<<','<<i<<','<<m.active<<','<<m.miss<<','
      <<assigned<<','<<j<<','<<single<<','<<whole<<','<<last<<','<<sameOrder<<','<<total<<'\n';
  }
 }
}
int main(int argc,char**argv){
 assert(argc==3);gate='K';setMode(-2);
 int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
    Scenario s(seed);
    for(char c:{'T','O'}){
       Selector m(seed,c,.030f,48,joint());
       if(c=='O')m.active=2;
       for(bool add:{false,true}){
         learnPart(m,s,add);assert(m.writes==(add?3232:2752));
         testComposition(m,s,add);
       }
    }
 }
}
