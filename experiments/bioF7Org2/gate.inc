 int J[N]={},U[N]={},L[N]={};
 unsigned last[N]={};
 auto screen=[&](int j,bool carry){
   if(!carry){memset(history,0,sizeof history);memset(last,0,sizeof last);}
   go(j,carry);
   for(int t=0;t<END;t++)for(int i=0;i<N;i++){
     int a=changes[i][0],b=changes[i][1];
     if(a<0)continue;
     auto active=[&](int k,int lag){
       auto e=n.e[i][k];int u=t-e.d-lag;
       return u>=0?z.s.x[3+u][e.j]:history[6+u][e.j];
     };
     unsigned on=0;int v=0;
     for(int k=0;k<8;k++)if(active(k,0)){
        v+=z.s.w[i][k];if(z.s.w[i][k]>0)on|=1u<<k;
     }
     int h=z.te[t+3][i],y=z.s.x[t+3][i];
     assert(v==z.s.v[t+3][i]&&y==(v>=h));
     int shift=active(a,0)-active(b,0),post=v+shift;
     bool gain=(v==h-1&&shift==1),loss=(v==h&&shift==-1);
     assert(gain==(!y&&post>=h)&&loss==(y&&post<h));
     if(gain){
       unsigned r=last[i],past=(r|(r>>8)|(r>>16))&255;
       auto marked=[&](int k){return int(past>>k)&1;};
       bool joint=false;
       for(int k=0;k<8;k++){
          assert(marked(k)==bool(active(k,1)||active(k,2)||active(k,3))||z.s.w[i][k]<0);
          if((on>>k&1)&&n.e[i][k].d!=n.e[i][a].d&&marked(k)!=marked(a)){
             assert(k!=b&&post-1<h&&post-2<h);joint=true;
          }
       }
       if(joint)J[i]++;else U[i]++;
     }
     L[i]+=loss;last[i]=((last[i]<<8)|on)&0xffffff;
   }
   memcpy(history,z.s.x+END-3,sizeof history);
 };
 for(int t=0;t<256;t++){
   int p=getchar(),j=getchar();assert(p>=0&&p<32&&j>=0&&j<16);
   screen(p,false);screen(j,true);
 }
 assert(getchar()==EOF);
 mt19937 coin(seed+fold*100000+21000000),control(seed+fold*100000+22000000);
 vector<int> pool;
 bool use[7][N]={};int budget=0;
 for(int i=0;i<N;i++){
   bool thin=coin()%8==0;
   if(changes[i][0]<0)continue;
   pool.push_back(i);
   bool gate=J[i]>U[i]+L[i];
   use[1][i]=true;use[2][i]=thin;use[3][i]=gate;
   use[4][i]=use[6][i]=thin&&gate;budget+=use[4][i];
 }
 shuffle(pool.begin(),pool.end(),control);
 for(int u=0;u<budget;u++)use[5][pool[u]]=true;
 auto put=[](int x){fwrite(&x,4,1,stdout);};
 for(int i=0;i<N;i++){
   for(int v:changes[i])put(v);
   put(J[i]);put(U[i]);put(L[i]);
   for(int mode=0;mode<7;mode++)put(use[mode][i]);
 }
 for(int mode=0;mode<7;mode++){
   for(int i=0;i<N;i++){
     for(int k=0;k<8;k++)z.s.w[i][k]=n.sign[n.e[i][k].j];
     if(use[mode][i]){
        int k=mode==6?2:0;
        z.s.w[i][changes[i][k]]=2;
        z.s.w[i][changes[i][k+1]]=0;
     }
   }
   for(int p=0;p<32;p++){
     go(p,false);memcpy(tail,z.s.x+END,sizeof tail);
     for(int j=0;j<16;j++){
       memcpy(z.s.x+END,tail,sizeof tail);go(j,true);
       for(int i:rd){int c=0;for(int t=END-8;t<END;t++)c+=z.s.x[t+3][i];putchar(c);}
     }
   }
 }
 return 0;
}}
