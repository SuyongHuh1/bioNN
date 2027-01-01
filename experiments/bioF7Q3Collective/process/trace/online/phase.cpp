#define main original_main
#include "run.cpp"
#undef main
int main(int argc,char**argv){
 assert(argc==3);
 gate='K';setMode(-2);
 int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
  #include "../split/paths.inc"
  vector<Path> pool;
  for(auto t:perm)if(t[1]<t[2])pool.push_back({0,0,{t[0],t[3],t[1],t[0],t[3],t[2]}});
  Circuit m(seed,12,48,'A',.020f,joint());
  vector<Record> logs(12);array<int,12> owners{},id{};
  for(int i=0;i<12;i++){
   m.train(pool,i,i+1,logs);
   auto &r=logs[i].cnt;
   auto it=max_element(r.begin(),r.end());
   id[i]=count(r.begin(),r.end(),*it)==1?int(it-r.begin()):-1;
   if(id[i]>=0)owners[id[i]]++;
  }
  m.retain();
  for(int i=0;i<12;i++){
   Path p=pool[i];
   for(int j=0;j<6;j++)for(int L:{6,4})for(int shift:{0,1}){
    // History ending immediately before j or with the current input j.
    int endpoint=(j+shift)%6;
    m.hw.rd=Rand(seed+1200000+2000*(6*i+endpoint));
    Hist h=pastPath(p,endpoint);
    int slot=m.read(h,min(6,L+shift),-1);
    auto &r=m.slots[slot].b.run.m;
    State z=encode(pastPath(p,j),r.base.u);
    int x=p.at(j);bool ok=true;
    for(int t=1;t<=3;t++){
     x=r.step(x,0,z);
     ok&=x==p.at(j+t);
    }
    cout<<seed<<','<<i<<','<<j<<','<<L<<','<<shift<<','<<id[i]<<','<<slot<<','
        <<(id[i]==slot&&owners[slot]==1)<<','<<ok<<'\n';
   }
  }
 }
}
