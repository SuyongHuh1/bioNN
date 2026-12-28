 Z z(n,*bp);
 auto go=[&](int j,bool carry){stream=carry;input(j/4);z.run(j%4);};
 static uint64_t logs[512][92];
 static int first[512][64];
 int sums[2][64]={},d[64]={},until[64],diff[64];
 int id,half,on,effective;
 char mode='T';
 assert(END==46);
 hook=[&](int t,int*Y,int*post){
   int t0=t+stream*46;
   for(int k=0;k<64;k++){
     int *r=probe[k/4][k%4],i=r[0];
     if(post){
       int event=diff[k]*post[i];
       if(mode=='T')sums[half][k]+=event;
       else if(event*d[k]==1){
         if(mode=='F')first[id][k]=min(first[id][k],t0+1);
         if(mode=='G')until[k]=t0+4;
       }
       continue;
     }
     auto bit=[&](int slot){
       E e=n.e[i][slot];int u=t-e.d;
       return u<0&&!stream?0:z.s.x[3+u+(u<0?46:0)][e.j];
     };
     int a0=bit(r[1]),b0=bit(r[2]);
     diff[k]=a0-b0;
     bool active=false;
     if(mode=='W')active=d[k]!=0;
     if(mode=='E'||mode=='H')active=t0>=first[id][k]&&(mode=='H'||t0<first[id][k]+3);
     if(mode=='G'){
       active=t0<until[k];
       if(active)logs[id][t0]|=1ULL<<k;
     }
     if(mode=='S')active=(logs[id^51][t0]>>k)&1;
     if(active){
       assert(d[k]&&z.s.w[i][r[1]]==1&&z.s.w[i][r[2]]==1);
       on++;effective+=diff[k]!=0;
#ifdef SELECTOR
       Y[i]+=(d[k]>0?2*a0:2*b0)-(a0+b0);
#else
       Y[i]+=d[k]*diff[k];
#endif
     }
   }
 };
 for(int h=0;h<256;h++){
   int p=getchar(),j=getchar();assert(p>=0&&j>=0);half=h/128;go(p,false);go(j,true);
 }
 for(int k=0;k<64;k++){
   auto signum=[](int v){return (v>0)-(v<0);};
   int x=signum(sums[0][k]),y=signum(sums[1][k]);
   d[k]=x==y?x:0;
   for(int a:probe[k/4][k%4])put(a);
   put(sums[0][k]);put(sums[1][k]);put(d[k]);
 }
 for(char m:string("FEHWGS")){
   mode=m;
   for(id=0;id<512;id++){
     if(m=='F')fill_n(first[id],64,92);
     fill_n(until,64,0);on=effective=0;
     go(id/16,false);go(id%16,true);
     put(on);put(effective);
     for(int i:rd){
       int c=0;for(int t=38;t<46;t++)c+=z.s.x[t+3][i];
       putchar(c);
     }
   }
 }
 for(auto &row:first)for(int v:row)putchar(v);
 fwrite(logs,1,sizeof logs,stdout);
 return 0;
}}
