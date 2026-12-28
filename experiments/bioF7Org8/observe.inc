 // Record emitted spikes; analysis delays them by three ticks across scenes.
 auto emit=[&](){
   for(int t=0;t<46;t++){
     bits(t,recv);bits(t,bg);bits(t,target);
     unsigned plus=0,minus=0;
     for(int k=0;k<32;k++){
       int i=target[k],b=i/32*32,v=z.s.v[t+3][i];
       assert(n.in[i]<0&&n.out[i]<0);
       int key=(v-z.th[i])*1024+z.tie[i];
       auto wins=[&](int delta){
         if(v+delta<1)return false;
#ifdef QUEUE
         vector<int> rank;
         for(int j=b;j<b+32;j++)if(n.out[j]<0&&(t>=34||n.in[j]<0))
           rank.push_back((z.s.v[t+3][j]+(i==j?delta:0)-z.th[j])*1024+z.tie[j]);
         sort(rank.rbegin(),rank.rend());
         return key+1024*delta>=rank.at(2);
#else
         int higher=0;
         for(int j=b;j<b+32;j++)if(i!=j&&n.out[j]<0&&(t>=34||n.in[j]<0))
           higher+=(z.s.v[t+3][j]-z.th[j])*1024+z.tie[j]>key+1024*delta;
         return higher<3;
#endif
       };
       assert(wins(0)==bool(z.s.x[t+3][i]));
       plus|=unsigned(wins(1))<<k;minus|=unsigned(wins(-1))<<k;
     }
     fwrite(&plus,4,1,stdout);fwrite(&minus,4,1,stdout);
   }
 };
 for(int p=0;p<32;p++){
    go(p,false);emit();
    for(int j=0;j<16;j++){go(p,false);go(j,true);emit();}
 }
 return 0;
}}
