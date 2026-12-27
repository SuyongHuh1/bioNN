 // Emit port mask, read indices, then all scenes as packed spikes.
 for(int i=0;i<N;i++)putchar(n.in[i]>=0);
 for(int i:rd){putchar(i&255);putchar(i>>8);}
 auto emit=[&](){
   for(int t=3;t<END+3;t++)for(int i=0;i<N;i+=8){
     int m=0;for(int b=0;b<8;b++)m|=z.s.x[t][i+b]<<b;
     putchar(m);
   }
 };
 for(int p=0;p<32;p++){
   stream=false;z.feel(aim(p));
   int tail[3][N];memcpy(tail,z.s.x+END,sizeof tail);
   for(int j=0;j<16;j++){
     memcpy(z.s.x+END,tail,sizeof tail);
     stream=true;z.feel(aim(j));emit();
   }
 }
 stream=false;
 for(int j=0;j<32;j++){z.feel(aim(j));emit();}
 memset(z.s.x,0,sizeof z.s.x);stream=true;
 for(int i=0;i<64;i++){z.feel(aim((i%2)*16+(i/2)%16));if(i>=32)emit();}
 return 0;
}}}
