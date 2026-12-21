 ++step;
 int sum=0;
 for(int j=0;j<8;j++)for(int t=17;t<25;t++)sum+=(2*z.s.x[t][n.idx[j]]-1)*(1-2*n.pat[0][1][j]);
 assert(good==((sum>0)==((seed%2)^(r/2)^(r%2))));
 cout<<"T,"<<step<<','<<r<<','<<good<<','<<sum<<'\n';
 for(int start=max(1,step-4);start<step;start++){
  int bit=1<<(step-start-1);
  if(good)correct[start]|=bit;
  for(auto &o:events[start]){
   if(o.stop)continue;
   if(z.weight(o.q)!=o.w){o.stop=step-start-1;continue;}
   int i=o.q/8;auto e=n.e[i][o.q%8];
   for(int t=e.d+3;t<25;t++)if(z.s.x[t-e.d][e.j]){
    o.arr|=bit;
    if((z.s.v[t][i]+3*n.sign[e.j]-2*o.w>=z.th[i])!=bool(z.s.x[t][i]))o.f|=bit;
   }
  }
 }
 if(step>=5&&events[step-4].size()>=2){
  int start=step-4,ok=correct[start];
  auto &obs=events[start];
  Learner d=z;
  map<vector<int>,int> cache;
  auto score=[&](vector<int> drop){
   sort(drop.begin(),drop.end());drop.erase(unique(drop.begin(),drop.end()),drop.end());
   if(cache.count(drop))return cache.at(drop);
   for(int q:drop)d.flip(q);
   int b=d.check(seed%2);swapB();int a=d.check(rev);swapB();
   for(int q:drop)d.flip(q);
   return cache[drop]=a+16*b;
  };
  for(int rule=0;rule<3;rule++){
   map<int,array<vector<int>,2>> strata;
   for(auto o:obs)if(!o.stop){
    int f=__builtin_popcount(o.f),g=__builtin_popcount(o.f&ok);
    if(rule==0&&g)strata[o.arr][g==1].push_back(o.q);
    if(rule==1&&f)strata[16*f+o.arr][2*g<=f].push_back(o.q);
    if(rule==2&&__builtin_popcount(o.arr&ok)>=2){
     if(g>=2)strata[0][0].push_back(o.q);
     strata[0][1].push_back(o.q);
    }
   }
   vector<int> left,right;
   for(auto &entry:strata){
    auto &a=entry.second[0],&b=entry.second[1];
    if(rule==2&&a.size()==b.size())continue;
    shuffle(a.begin(),a.end(),diag);shuffle(b.begin(),b.end(),diag);
    int k=min(a.size(),b.size());
    left.insert(left.end(),a.begin(),a.begin()+k);
    right.insert(right.end(),b.begin(),b.begin()+k);
   }
   int k=left.size();if(!k)continue;
   int ix=uniform_int_distribution<int>(0,k-1)(diag);
   cout<<"D,"<<start<<','<<"RSU"[rule]<<','<<k<<','<<ix;
   for(int i=0;i<k;i++)cout<<','<<left[i]<<','<<right[i];
   int base=score({});assert((base&15)==prev);
   cout<<','<<base<<','<<score({right[ix]})<<','<<score({left[ix]})<<','<<score({left[ix],right[ix]});
   vector<int> l,r,both=left;both.insert(both.end(),right.begin(),right.end());
   for(int q:left)if(find(right.begin(),right.end(),q)==right.end())l.push_back(q);
   for(int q:right)if(find(left.begin(),left.end(),q)==left.end())r.push_back(q);
   cout<<','<<score(r)<<','<<score(l)<<','<<score(both)<<'\n';
  }
 }
