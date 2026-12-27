 protectedTick=cm;
 for(int g:{0,1})for(auto [q,o]:group[g]){
   auto trial=snapshot;
   trial.bump(q,o);
   int diffs[2]={},first[2]={-1,-1};
   for(int mode:{0,1}){
     reference=mode?snapshot.s.x:nullptr;
     trial.feel(aim(b));
     for(int t=0;t<END;t++)if(cm[t])for(int i=0;i<N;i++)
       if(!trial.forced(t,i)&&trial.s.x[t+3][i]!=snapshot.s.x[t+3][i]){
          if(first[mode]<0)first[mode]=t;
          diffs[mode]++;
       }
   }
   printf("time,%d,%d,%d,%d,%d,%d,%d,%d\n",seed,g,q,o,diffs[0],diffs[1],first[0],first[1]);
 }
 reference=nullptr;
