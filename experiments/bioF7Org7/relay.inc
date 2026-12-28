 int target[32],bg[32],dest[7][32]={};
 bool busy[N]={};
 mt19937 draw(seed+26000000);
 for(int k=0;k<32;k++){
   target[k]=probe[(k/2+1)%16][2+k%2][0];
   vector<int> cand;
   for(int pass=0;pass<2&&cand.empty();pass++)
     for(int i=0;i<N;i++)if(!held[i]&&!busy[i]&&n.in[i]<0&&
        n.sign[i]==n.sign[recv[k]]&&(pass||i/32==k/2))cand.push_back(i);
   assert(!cand.empty());
   bg[k]=cand[uniform_int_distribution<int>(0,cand.size()-1)(draw)];
   busy[bg[k]]=true;
   dest[3][k]=k%2;dest[5][k]=draw()%2;
   for(int a:{1,3,5})dest[a+1][k]=1-dest[a][k];
   for(int v:{target[k],bg[k],n.sign[bg[k]],dest[5][k]})put(v);
 }
 for(int i:rd)put(i);
 auto bits=[&](int t,int *ids){
    unsigned v=0;
    for(int k=0;k<32;k++)v|=unsigned(z.s.x[t+3][ids[k]])<<k;
    fwrite(&v,4,1,stdout);
 };
