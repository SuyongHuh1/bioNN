 ++step;
 if(good && z.pending.size()>=2 && !taken[(step-1)/32]){
  taken[(step-1)/32]=true;
  Learner d=z;
  vector<int> pool=z.pending, sel[3];
  int m=pool.size();
  for(int q:pool){
   int i=q/8,h=z.th[i];
   auto e=n.e[i][q%8];
   bool arr=false,near=false,flip=false;
   for(int t=e.d;t<z.end;t++)if(z.s.x[t+3-e.d][e.j]){
    int v=z.s.v[t+3][i],delta=3*n.sign[e.j]-2*z.weight(q);
    arr=true;near|=v==h-1||v==h;
    flip|=(v+delta>=h)!=(v>=h);
   }
   assert(arr==z.active(q) && (!flip||near));
   if(arr)sel[0].push_back(q);
   if(near)sel[1].push_back(q);
   if(flip)sel[2].push_back(q);
  }
  map<vector<int>,int> cache;
  auto mask=[&](vector<int> keep){
   sort(keep.begin(),keep.end());
   if(cache.count(keep))return cache.at(keep);
   for(int q:pool)if(!binary_search(keep.begin(),keep.end(),q))d.flip(q);
   int b=d.check(seed%2);swapB();int a=d.check(rev);swapB();
   for(int q:pool)assert(z.weight(q)==d.weight(q)||!binary_search(keep.begin(),keep.end(),q));
   for(int q:pool)d.weight(q)=z.weight(q);
   return cache[keep]=a+16*b;
  };
  int all=mask(pool);assert(all&(16<<r));
  cout<<"D,"<<seed<<','<<type<<','<<rev<<','<<step<<','<<r<<','<<m<<','<<mask({})<<','<<all;
  for(int q:pool){
   vector<int> rest=pool;
   rest.erase(find(rest.begin(),rest.end(),q));
   int level=0;for(auto &v:sel)level+=count(v.begin(),v.end(),q);
   cout<<','<<q<<','<<level<<','<<mask({q})<<','<<mask(rest);
  }
  vector<int> perm[8];mt19937 draw(10000000u+seed*2048+type*256+rev*128+step);
  for(auto &v:perm){v=pool;shuffle(v.begin(),v.end(),draw);}
  for(auto &s:sel){
   cout<<','<<mask(s);
   for(auto &v:perm)cout<<','<<mask(vector<int>(v.begin(),v.begin()+s.size()));
  }
  cout<<'\n';
 }
