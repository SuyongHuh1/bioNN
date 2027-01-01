#include "start.inc"
  for(int n:{21,18}){
   if(n==18)tasks.erase(remove_if(tasks.begin(),tasks.end(),[](auto&p){return !p.g;}),tasks.end());
   for(char mode:string(DIM==48?"FBAPQT":"F")){
    // F shared, B unconditional, A automatic, P protected, Q extra pruning, T three blocks
    int cap=mode=='F'?1:mode=='T'?3:2;
    bool guard=mode=='P'||mode=='Q'||mode=='T';
    vector<Run> bank;bank.reserve(cap);bank.push_back(src);
    int loc[21];fill_n(loc,21,-1);loc[0]=0;
    int sat=0,skips=0,first=0,probes=0,removed=0,skip0=0,step=0;
    auto id=[](Path p){return p.c*7+p.g;};
    for(int lap=0;lap<2;lap++)for(auto p:tasks){
     ++step;
     int &slot=loc[id(p)];
     bool fresh=slot<0;
     int j=fresh?int(bank.size())-1:slot;
     bool conflict=false;
     if(mode!='F'&&mode!='B'&&(fresh||guard)){
      State z{};int misses[2]={};
      for(int k=0;k<12;k++){
       if(bank[j].m.step(p.a(k),p.g,z)!=p.at(k+1))misses[k/6]|=1<<p.at(k);
      }
      probes+=12;conflict=__builtin_popcount(misses[0]&misses[1])>=2;
     }
     if(fresh){
      if(mode=='B'||conflict){
       if(int(bank.size())<cap){
        if(!first)first=step;
        j=bank.size();
        Analog init(seed+7919*j,settings(),3);
        bank.emplace_back(init,seed+7919*j);
       }else if(conflict){
        sat++;
        if(mode=='Q'){
         auto drop=[&](float&x,int k){if(x!=0&&abs(x)<=high[k]){x=0;removed++;}};
         auto&m=bank[j].m;
         for(auto &x:m.base.u)drop(x,0);
         for(auto &x:m.base.W)drop(x,1);
         for(auto &h:m.h)for(auto &v:h.R)for(auto&x:v)drop(x,3);
        }
       }
      }
      slot=j;
     }else if(guard&&conflict){skips++;skip0+=id(p)==0;continue;}
     bank[slot].train(p);
    }
    int ev=0,rel=0,fin=0,mask=0,i=0,over=-1;
    for(auto p:tasks){
     auto&b=bank.at(loc[id(p)]);
     State z{};for(int j=0;j<6;j++)ev+=b.m.step(p.a(j),p.g,z)==p.at(j+1);
     rel+=b.walk(p,2,3)&&b.walk(p,5,3);
     z={};int x=p.at(0);for(int j=0;j<3;j++)x=b.m.step(4*p.c+x,p.g,z);
     fin+=x==p.at(3);int ok=b.walk(p,0,120);mask|=ok<<i++;
     if(id(p)==0)over=ok;
    }
    int nz=0,nc=0,used=0;
    for(auto &b:bank){
     auto&m=b.m;
     for(int d=0;d<DIM;d++){
      bool u=false,w=false;
      for(int k=0;k<12;k++)if(m.base.u[k*DIM+d]!=0){nz++;u=true;}
      for(int k=0;k<28;k++){
       if(m.base.W[k*DIM+d]!=0){nz++;w=true;}
       if(m.h[k/4].R[k%4][d]!=0){nz++;w=true;}
      }
      used+=u&&w;
     }
     for(auto &q:m.base.m)for(auto x:q.c)nc+=x!=0;
    }
    cout<<seed<<','<<n<<','<<mode<<DIM<<','<<before<<','<<bank[0].score(test)<<','<<ev<<','<<rel<<','<<fin<<','<<mask<<','<<over<<','<<bank.size()*DIM<<','<<used<<','<<nz<<','<<nc<<','<<first<<','<<sat<<','<<skips<<','<<skip0<<','<<probes<<','<<removed<<'\n';
   }
  }
 }
}
