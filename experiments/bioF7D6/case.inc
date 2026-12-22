static int base[8][22][512],pred[8][22][512];
for(int mask=0;mask<128;mask++){
 for(int k=0;k<7;k++)if(mask>>k&1)flip(changed[k]);
 cout<<"X,"<<mask;swapB();
 for(int h=0;h<8;h++){
  if(h==4)swapB();
  b.run(h%4);int first[2]={-1,-1};
  if(mask==0||__builtin_popcount(mask)==1||mask==127)
  for(int t=0;t<22;t++)for(int i=0;i<512;i++){
   int y=b.x[t+3][i],&v=pred[h][t][i],z=b.out[i]>=0;
   if(!mask)v=base[h][t][i]=y;
   else if(mask!=127)v+=y-base[h][t][i];
   else if(v!=y&&first[z]<0&&b.in[i]<0)first[z]=512*t+i;
  }
  cout<<','<<b.score(0,256)<<':'<<b.score(256,512)<<':'<<first[0]<<':'<<first[1];
 }
 cout<<'\n';
 for(int k=0;k<7;k++)if(mask>>k&1)flip(changed[k]);
}
