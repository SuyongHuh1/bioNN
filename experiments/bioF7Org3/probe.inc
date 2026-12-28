 int which=atoi(getenv("ARM3"));assert(which>=0&&which<4);
 auto put=[](int v){assert(fwrite(&v,4,1,stdout)==1);};
 mt19937 lock(seed+23000000),wiring(seed+24000000);
 int probe[16][4][3];bool held[N]={};
 for(int g=0;g<16;g++){
   vector<int> pool;
   for(int i=g*32;i<(g+1)*32;i++){
     int pos=0;for(auto e:n.e[i])pos+=n.sign[e.j]>0;
     if(n.in[i]<0&&pos>=2)pool.push_back(i);
   }
   shuffle(pool.begin(),pool.end(),lock);assert(pool.size()>=4);
   for(int q=0;q<4;q++){
     int i=pool[q];held[i]=true;vector<int> exc;
     for(int k=0;k<8;k++)if(n.sign[n.e[i][k].j]>0)exc.push_back(k);
     shuffle(exc.begin(),exc.end(),lock);
     probe[g][q][0]=i;probe[g][q][1]=exc[0];probe[g][q][2]=exc[1];
   }
 }
 Net graphs[3]={n,n,n};bool used[3][N*8]={};
 for(int g=0;g<16;g++)for(int step=0;step<8;step++){
   array<int,2> chosen[3];bool valid=true;
   for(int h=0;h<3;h++){
     auto &gr=graphs[h];int cross[N]={};vector<int> inside,outside;
     for(int i=g*32;i<(g+1)*32;i++)for(int k=0;k<8;k++){
       int slot=8*i+k;bool ext=gr.e[i][k].j/32!=g;cross[i]+=ext;
       if(!used[h][slot]&&!held[i]&&n.in[i]<0)(ext?outside:inside).push_back(slot);
     }
     vector<array<int,2>> options;int best=0;
     for(int u:outside)for(int v:inside){
       int i=u/8,j=v/8;auto a=gr.e[i][u%8],b=gr.e[j][v%8];
       if(i==j||b.j==i||a.d!=b.d||n.sign[a.j]!=n.sign[b.j])continue;
       int score=h==2?1:(h==0?1:-1)*(cross[j]-cross[i]+1);
       if(score<best||score<=0)continue;
       bool ok=true;
       for(auto e:gr.e[i])if(e.j==b.j)ok=false;
       for(auto e:gr.e[j])if(e.j==a.j)ok=false;
       if(!ok)continue;
       if(score>best){best=score;options.clear();}
       options.push_back({u,v});
     }
     if(options.empty()){valid=false;break;}
     chosen[h]=options[uniform_int_distribution<int>(0,options.size()-1)(wiring)];
   }
   if(!valid)break;
   for(int h=0;h<3;h++){
     auto [u,v]=chosen[h];used[h][u]=used[h][v]=true;
     swap(graphs[h].e[u/8][u%8].j,graphs[h].e[v/8][v%8].j);
   }
 }
 if(which)n=graphs[which-1];
 Z z(n,*bp);
 for(int i=0;i<N;i++){
   put(n.in[i]);put(n.sign[i]);put(z.th[i]);
   for(auto e:n.e[i]){put(e.j);put(e.d);}
 }
 for(int i:rd)put(i);
 for(auto &g:probe)for(auto &r:g)for(int v:r)put(v);
 auto go=[&](int j,bool carry){stream=carry;input(j/4);z.run(j%4);};
 static unsigned orig[512][46][16];
 static unsigned char ref[512][32];
 static int tail[3][N],tc[46][2],sp[16];
 auto pack=[](int *row){unsigned b=0;for(int k=0;k<32;k++)b|=unsigned(row[k])<<k;return b;};
 for(int m=-1;m<32;m++){
   int g=m%16;
   if(m>=0)for(auto &r:probe[g]){
     z.s.w[r[0]][r[1]]=m<16?2:1;z.s.w[r[0]][r[2]]=m<16?0:1;
   }
   memset(tc,0,sizeof tc);memset(sp,0,sizeof sp);
   for(int p=0;p<32;p++){
     go(p,false);memcpy(tail,z.s.x+END,sizeof tail);
     if(m>=16)tail[2][probe[g][0][0]]^=1;
     for(int j=0;j<16;j++){
       memcpy(z.s.x+END,tail,sizeof tail);go(j,true);int id=p*16+j;
       int diff[2]={},num=0;
       for(int t=0;t<46;t++)for(int b=0;b<16;b++){
          unsigned x=pack(z.s.x[t+3]+32*b);
          if(m<0)orig[id][t][b]=x;
          else {int d=__builtin_popcount(x^orig[id][t][b]);diff[b!=g]+=d;tc[t][b!=g]+=d;sp[b]+=d;}
       }
       for(int k=0;k<32;k++){
         int c=0;for(int t=38;t<46;t++)c+=z.s.x[t+3][rd[k]];
         if(m<0){ref[id][k]=c;putchar(c);}else num+=c!=ref[id][k];
       }
       if(m>=0){for(int d:diff){putchar(d&255);putchar(d>>8);}putchar(num);}
     }
   }
   if(m>=0){
     for(auto &r:probe[g])z.s.w[r[0]][r[1]]=z.s.w[r[0]][r[2]]=1;
     for(auto &r:tc)for(int v:r)put(v);
     for(int v:sp)put(v);
   }
 }
 return 0;
}}
