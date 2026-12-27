 const int layout=atoi(getenv("LAY")),fold=atoi(getenv("FOLD"));
 int before[N][8],votes[N][8]={};
 for(int i=0;i<N;i++){
   vector<int> exc;
   for(int k=0;k<8;k++){
     before[i][k]=n.e[i][k].d;
     if(n.sign[n.e[i][k].j]>0)exc.push_back(k);
   }
   if(!layout||n.in[i]>=0||exc.size()<2)continue;
   auto hop=[&](int k){return n.dist[n.e[i][k].j];};
   auto delay=[&](int k){return n.e[i][k].d;};
   auto back=[&](int k){for(auto e:n.e[n.e[i][k].j])if(e.j==i)return true;return false;};
   int a=exc[0],lo=a;
   for(int k:exc){if(hop(k)<hop(a))a=k;if(delay(k)<delay(lo))lo=k;}
   swap(n.e[i][a].d,n.e[i][lo].d);
   exc.erase(find(exc.begin(),exc.end(),a));
   int b=exc[0],hi=b;
   for(int k:exc){
     if((back(k)&&!back(b))||(!back(k)&&!back(b)&&hop(k)>hop(b)))b=k;
     if(delay(k)>delay(hi))hi=k;
   }
   swap(n.e[i][b].d,n.e[i][hi].d);
 }
 Z z(n,*bp);
 auto go=[&](int j,bool carry){
   stream=carry;input(j/4);z.run(j%4);
 };
 int history[6][N]={},tail[3][N]={};
 auto observe=[&](int j,bool carry){
   if(!carry)memset(tail,0,sizeof tail);
   go(j,carry);
   auto pre=[&](int t,int k){return t>=0?z.s.x[t+3][k]:tail[3+t][k];};
   for(int t=0;t<END;t++)for(int i=0;i<N;i++){
     if(n.in[i]>=0||!z.s.x[t+3][i]||z.s.v[t+3][i]!=z.te[t+3][i])continue;
     int list[8],count=0;bool old[8]={};
     for(int k=0;k<8;k++){
       auto e=n.e[i][k];int a=t-e.d;
       if(z.s.w[i][k]<=0||!pre(a,e.j))continue;
       list[count++]=k;
       // At a boundary, t<0 arrivals depend on six past source ticks.
       for(int q=1;q<=3;q++)old[k]|=a-q>=0?pre(a-q,e.j):carry&&history[6+a-q][e.j];
     }
     if(count==1)votes[i][list[0]]--;
     for(int k=0;k<count;k++)for(int l=0;l<count;l++){
       int a=list[k],b=list[l];
       if(old[a]!=old[b]&&n.e[i][a].d!=n.e[i][b].d){votes[i][a]++;break;}
     }
   }
   // Independent forward-arrival check. Trace bits store the last three ticks.
   static unsigned recent[N]={};
   static int check[N][8]={};
   if(!carry)memset(recent,0,sizeof recent);
   for(int t=0;t<END;t++)for(int i=0;i<N;i++)if(n.in[i]<0){
      unsigned on=0;int V=0;
      for(int k=0;k<8;k++){
        auto e=n.e[i][k];
        if(pre(t-e.d,e.j)){V+=z.s.w[i][k];if(z.s.w[i][k]>0)on|=1u<<k;}
      }
      assert(V==z.s.v[t+3][i]);
      if(z.s.x[t+3][i]&&V==z.te[t+3][i]){
        unsigned r=recent[i],past=(r|(r>>8)|(r>>16))&255,eligible=0;
        for(int k=0;k<8;k++)if(on&past&(1u<<k))
          for(int q=0;q<8;q++)if((on&~past&(1u<<q))&&n.e[i][k].d!=n.e[i][q].d)
            eligible|=(1u<<k)|(1u<<q);
        for(int k=0;k<8;k++)check[i][k]+=int((eligible>>k)&1)-int(on==(1u<<k));
      }
      recent[i]=((recent[i]<<8)|on)&0xffffff;
   }
   assert(memcmp(check,votes,sizeof check)==0);
   memcpy(tail,z.s.x+END,sizeof tail);
   memcpy(history,z.s.x+END-3,sizeof history);
 };
 for(int t=0;t<256;t++){
   int p=getchar(),j=getchar();assert(p>=0&&p<32&&j>=0&&j<16);
   observe(p,false);observe(j,true);
 }
 assert(getchar()==EOF);
 mt19937 rng(seed+fold*100000+19000000);
 int changes[N][4];
 for(int i=0;i<N;i++){
   int *c=changes[i];fill(c,c+4,-1);
   vector<int> exc;
   for(int k=0;k<8;k++)if(z.s.w[i][k]>0)exc.push_back(k);
   if(exc.size()<2)continue;
   int a=exc[0],b=a;
   for(int k:exc){if(votes[i][k]>votes[i][a])a=k;if(votes[i][k]<votes[i][b])b=k;}
   if(votes[i][a]>0&&votes[i][a]>votes[i][b]){
     shuffle(exc.begin(),exc.end(),rng);
     c[0]=a;c[1]=b;c[2]=exc[0];c[3]=exc[1];
   }
 }
 // Fixed-width integer records, little endian on the specified host.
 auto put=[](int x){fwrite(&x,4,1,stdout);};
 for(int i=0;i<N;i++){
   put(n.in[i]);put(n.sign[i]);put(z.th[i]);put(n.dist[i]);
   for(int k=0;k<8;k++){put(n.e[i][k].j);put(before[i][k]);put(n.e[i][k].d);put(votes[i][k]);}
   for(int v:changes[i])put(v);
 }
 for(int i:rd)put(i);
 FILE *tim=fopen(getenv("TIM"),"wb");assert(tim);
 unsigned raster[16][46];
 for(int mode=0;mode<3;mode++){
   for(int i=0;i<N;i++){
     for(int k=0;k<8;k++)z.s.w[i][k]=n.sign[n.e[i][k].j];
     if(mode&&changes[i][0]>=0){
       z.s.w[i][changes[i][2*mode-2]]=2;
       z.s.w[i][changes[i][2*mode-1]]=0;
     }
   }
   for(int p=0;p<32;p++){
     go(p,false);memcpy(tail,z.s.x+END,sizeof tail);
     for(int j=0;j<16;j++){
       memcpy(z.s.x+END,tail,sizeof tail);go(j,true);
       for(int t=0;t<46;t++){
         unsigned m=0;for(int k=0;k<32;k++)m|=unsigned(z.s.x[3+t][rd[k]])<<k;
         raster[j][t]=m;
       }
       for(int i:rd){int c=0;for(int t=END-8;t<END;t++)c+=z.s.x[t+3][i];putchar(c);}
       for(int t=0;t<END;t++){int c=0;for(int i:rd)c+=z.s.x[t+3][i];putchar(c);}
     }
     for(int bit:{2,1})for(int j=0;j<16;j++)if(!(j&bit)){
       int start=bit==2?0:28,first=46,last=0,div=0;
       for(int t=0;t<46;t++){
          unsigned v=raster[j][t]^raster[j^bit][t];
          if(v){assert(t>=start);first=min(first,t);last=t;if(t>=38)div+=__builtin_popcount(v);}
       }
       fputc(first,tim);fputc(last,tim);fputc(div&255,tim);fputc(div>>8,tim);
     }
   }
 }
 fclose(tim);
 return 0;
}}
