   if(rule<2&&k>=2){
    string stages;
    for(int pass=0;pass<2;pass++){
     if(!pass)swapB();
     for(int row=0;row<4;row++){
      auto test=[&](const vector<int>&drop){
       for(int q:drop)d.flip(q);
       int y=d.run(row);
       for(int q:drop)d.flip(q);
       return y;
      };
      auto vote=[&](){
       int sum=0;
       for(int j=0;j<8;j++)for(int t=17;t<25;t++)
        sum+=(2*d.s.x[t][n.idx[j]]-1)*(1-2*n.pat[0][1][j]);
       return sum;
      };
      int y=test(r),v=vote();
      int old[22][N];memcpy(old,d.s.x+3,sizeof(old));
      int other=test(l),u=vote();
      bool any=memcmp(old,d.s.x+3,sizeof(old))!=0,out=false,win=false;
      for(int j=0;j<8;j++)for(int t=0;t<22;t++)
       if(old[t][n.idx[j]]!=d.s.x[t+3][n.idx[j]]){out=true;win|=t>=14;}
      int stage=!any?0:!out?1:!win?2:u==v?3:y==other?4:5;
      assert((stage==5)==bool((score(r)^score(l))&(1<<(4*pass+row))));
      stages+=char('0'+stage);
     }
     if(!pass)swapB();
    }
    logtrace<<seed<<','<<type<<','<<rev<<','<<start<<','<<"RS"[rule]<<','<<stages<<'\n';
   }
