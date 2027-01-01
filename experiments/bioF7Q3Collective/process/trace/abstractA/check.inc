 int votes[5][4][4]{},single[4][4]{};
 for(int i:train)for(int j=0;j<4;j++){
    int a=dig(i,j),prev=j?dig(i,j-1):4,y=dig(2*i,j);
    votes[prev][a][y]++;single[a][y]++;
 }
 for(int mode=0;mode<4;mode++){
   auto pred=[&](int i){
    State z{};int out=0;
    for(int j=0;j<4;j++){
        int a=dig(i,j),prev=j?dig(i,j-1):4,v;
        if(mode<2){
            if(mode==1&&j)copy_n(&b.m.base.u[48*prev],48,z.begin());
            v=b.m.step(a,0,z);
        }else{
            int *p=votes[prev][a];
            if(mode==2||*max_element(p,p+4)==0)p=single[a];
            v=max_element(p,p+4)-p;
        }
        out+=v<<(2*j);
    }
    return out;
   };
   int mask=0,n=0,fin=0,all=0,nine=0;
   for(int i:test)mask|=(pred(i)==i*2)<<n++;
   for(int i:{9,11,13,15}){
      int x=i;bool ok=true;
      for(int j=1;j<=3;j++){
        x=pred(x);ok&=x==(i<<j);
      }
      fin+=x==8*i;all+=ok;if(i==9)nine=ok;
   }
   cout<<seed<<','<<kind<<','<<mode<<','<<mask<<','<<fin<<','<<all<<','<<nine;
   for(int i:{9,18,36}){
      int y=pred(i),j=0;while(j<4&&dig(y,j)==dig(2*i,j))j++;
      cout<<','<<j;
   }
   cout<<'\n';
 }
 return;
