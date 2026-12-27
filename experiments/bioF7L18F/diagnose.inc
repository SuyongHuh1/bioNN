{
 using Edge=pair<int,int>;
 struct Result{array<double,8> y;double loss[29];bool right;int count[32];};
 auto snap=z;
 auto eval=[&](Edge e,Edge h,bool full){
    auto trial=snap;
    if(e.first>=0)trial.bump(e.first,e.second);
    if(h.first>=0)trial.bump(h.first,h.second);
    Result res{};
    res.loss[0]=-trial.feel(aim(b));
    copy(trial.R,trial.R+8,res.y.begin());
    res.right=trial.lines==8;
    for(int j=0;j<32;j++)res.count[j]=int(8*trial.da[j]);
    if(full){
      int j=1;
      for(int a=0;a<32;a++)if(a/4!=b/4){
        int r=aim(a);
        copy(z.wv,z.wv+8,trial.wv);
        res.loss[j++]=-trial.feel(r);
      }
      aim(b);
    }
    return res;
 };
 Edge none={-1,0};
 auto base=eval(none,none,true);
 assert(!base.right && base.loss[0]==-r1 && !memcmp(base.y.data(),z.R,64));
 auto risk=[&](const Result& x){double R=0;for(int j=1;j<=28;j++)R+=max(0.,x.loss[j]-base.loss[j]);return R/28;};
 auto silent=[&](const Result& x){return !memcmp(base.y.data(),x.y.data(),64);};
 vector<Edge> edges;
 vector<Result> single;
#ifdef FIXED
 bool cm[T];z.calm(cm);
 for(int q:z.valid){
    int i=q/8;
    if(pv[i*NB/N].q>=0)continue;
    float u=z.mag(q)>=HI?0:z.up[q],d=z.mag(q)<=LO?0:z.dn[q];
    if(max(u,d)<=0)continue;
    int o=u>=d?1:-1;
    if(z.stir(q,o))continue;
    edges.push_back({q,o});
    auto e=n.e[i][q%8];int dv=n.sign[e.j]*o;
    int lag=99;bool ext=false;
    for(int t=0;t<10+GP;t++){
       int p=t+3-e.d;
       if(p<3||!z.s.x[p][e.j]||z.forced(t,i))continue;
       if((z.s.v[t+3][i]+dv>=z.te[t+3][i])==z.s.x[t+3][i])continue;
       ext=true;
       for(int l=t;l<END;l++)if(cm[l])lag=min(lag,l-t);
    }
    assert(lag>0);
    printf("lag,%d,%d,%d,%d\n",seed,q,lag,int(ext));
 }
#else
 for(int g=0;g<NB;g++)if(pv[g].q<0&&nw[g].q>=0){
    edges.emplace_back(nw[g].q,nw[g].o);
    origin[g]=step;
 }
#endif
 for(auto e:edges){
   auto v=eval(e,none,step>0); single.push_back(v);
   printf("single,%d,%.3f,%d,%d,%d,%d,%d,%d,%.17g,%.17g,%d\n",seed,PG,PRT,step,b,e.first,e.second,silent(v),base.loss[0]-v.loss[0],step?risk(v):-1.,v.right);
 }
 auto pairTest=[&](int i,int j,char group){
    auto v=eval(edges[i],edges[j],true);
    double c=0;
    for(int l=0;l<8;l++){
      double a=(v.y[l]-base.y[l])-(single[i].y[l]-base.y[l])-(single[j].y[l]-base.y[l]);
      c+=a*a;
    }
    int delta2=0;
    for(int k=0;k<32;k++){
      int diff=v.count[k]+base.count[k]-single[i].count[k]-single[j].count[k];
      delta2+=diff*diff;
    }
    array<double,8> linear;
    int ix[8];iota(ix,ix+8,0);
    for(int k=0;k<8;k++)linear[k]=single[i].y[k]+single[j].y[k]-base.y[k];
    stable_sort(ix,ix+8,[&](int x,int y){return linear[x]>linear[y];});
    bool linearRight=linear[ix[0]]!=linear[ix[7]];
    for(int k=0;k<8;k++)linearRight&=(z.wv[ix[k]]>0)==(k<4);
    fprintf(stderr,"extra,%d,%.3f,%d,%d,%c,%d,%d,%d,%d,%.17g\n",seed,PG,PRT,step,group,edges[i].first,edges[j].first,delta2,linearRight,linear[ix[3]]-linear[ix[4]]);
    printf("pair,%d,%.3f,%d,%d,%d,%c,%d,%d,%d,%.17g,%.17g,%.17g,%d\n",seed,PG,PRT,step,b,group,edges[i].first,edges[j].first,silent(v),base.loss[0]-v.loss[0],risk(v),c,v.right);
 };
#ifdef FIXED
 mt19937 rng(seed+182700);
 vector<int> rank(edges.size());iota(rank.begin(),rank.end(),0);
 stable_sort(rank.begin(),rank.end(),[&](int a,int b){return abs(base.loss[0]-single[a].loss[0])>abs(base.loss[0]-single[b].loss[0]);});
 set<int> high(rank.begin(),rank.begin()+(rank.size()+3)/4);
 for(char group:string("ZAH")){
    vector<pair<int,int>> combos;
    for(int i=0;i<edges.size();i++)for(int j=i+1;j<edges.size();j++){
       if(edges[i].first/256==edges[j].first/256)continue;
       if(group=='Z'&&(!silent(single[i])||!silent(single[j])))continue;
       if(group=='H'&&(!high.count(i)||!high.count(j)))continue;
       combos.emplace_back(i,j);
    }
    shuffle(combos.begin(),combos.end(),rng);
    if(combos.size()>128)combos.resize(128);
    for(auto [i,j]:combos)pairTest(i,j,group);
 }
 exit(0);
#else
 for(int i=0;i<edges.size();i++)for(int j=i+1;j<edges.size();j++)pairTest(i,j,'T');
 aim(b);
#endif
}
