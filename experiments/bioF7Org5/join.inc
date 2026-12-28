 Z z(n,*bp);
 auto go=[&](int j,bool carry){stream=carry;input(j/4);z.run(j%4);};
 vector<int> ports;
 for(int i=0;i<N;i++)if(n.in[i]>=0)ports.push_back(i);
 assert(ports.size()==8&&END==46);
 mt19937 port_rng(seed+25000000);
 int recv[32],src[64],lag[64];
 for(int g=0;g<16;g++){
   shuffle(ports.begin(),ports.end(),port_rng);
   for(int k=0;k<4;k++){
     int e=g*4+k,i=probe[g][k/2][0];
     recv[e/2]=i;src[e]=ports[k];
     put(i);put(src[e]);put(n.sign[src[e]]);
   }
 }
 static int buf[64][30];
 for(int m=0;m<5;m++){
   for(int e=0;e<64;e++){
     bool slow=m%2==1?(e%4>=2):(e%2==1);
     lag[e]=slow?(m<=2?21:29):1;
   }
   hook=[&](int t,int*Y){
     if(!m)return;
     for(int e=0;e<64;e++){
       int j=src[e],l=lag[e],v;
#ifdef QUEUE
       int clock=t+46*stream;
       if(clock==0)fill_n(buf[e],30,0);
       if(clock)buf[e][(clock-1)%30]=z.s.x[t?t+2:48][j];
       v=buf[e][(clock+30-l)%30];
#else
       int u=t-l;
       v=u<0&&!stream?0:z.s.x[3+u+(u<0?46:0)][j];
#endif
       Y[recv[e/2]]+=n.sign[j]*v;
     }
   };
   for(int p=0;p<32;p++)for(int j=0;j<16;j++){
     go(p,false);go(j,true);
     for(int t=25;t<=32;t++){
       unsigned v=0;
       for(int k=0;k<32;k++)v|=unsigned(z.s.x[t+3][recv[k]])<<k;
       fwrite(&v,4,1,stdout);
     }
     for(int i:rd){
       int c=0;for(int t=38;t<46;t++)c+=z.s.x[t+3][i];
       putchar(c);
     }
   }
 }
 return 0;
}}
