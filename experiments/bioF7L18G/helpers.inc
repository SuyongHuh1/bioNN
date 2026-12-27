struct Test{double loss=0;int correct=0;array<array<double,8>,32> y;bool right[32];string counts;};
auto test=[&](Z& model){
 Test a;
 for(int j=0;j<32;j++){
   int r=aim(j);copy(z.wv,z.wv+8,model.wv);
   a.loss-=model.feel(r)/32;
   a.correct+=(a.right[j]=model.lines==8);
   copy(model.R,model.R+8,a.y[j].begin());
   for(int l=0;l<32;l++)a.counts+=char('0'+int(model.da[l]*8));
 }
 return a;
};
auto effect=[&](int j,int q,int o,int start,int step,int stage){
 auto a=z,b=z;b.bump(q,o);
 double G=0,R=0;bool silent=false;
 for(int k=0;k<32;k++)if(k==j||k/4!=j/4){
    int r=aim(k);copy(z.wv,z.wv+8,a.wv);copy(z.wv,z.wv+8,b.wv);
    double u=a.feel(r),v=b.feel(r);
    if(k==j)G=v-u,silent=!memcmp(a.R,b.R,64);
    else R+=max(0.,u-v)/28;
 }
 printf("effect,%d,%.3f,%d,%d,%d,%d,%d,%d,%d,%d,%.17g,%.17g\n",seed,PG,policy,stage,start,step,j,q,o,silent,G,R);
};
auto delayed=[&](int q,int o,int f,int h,int step,mt19937 future){
 if(q==f||z.mag(f)+h<LO||z.mag(f)+h>HI){printf("exclude,%d,%.3f,%d,%d,%d,%d\n",seed,PG,policy,step,q,f);return;}
 auto absent=z,present=z;present.bump(q,o);
 for(int d=0;d<=128;d++){
   if(d==0||d==32||d==128){
     auto af=absent,pf=present;af.bump(f,h);pf.bump(f,h);
     Test x=test(absent),y=test(af),u=test(present),v=test(pf);
     int joint=0,lost=0,plus=0,minus=0;
     for(int j=0;j<32;j++){
       joint+=!u.right[j]&&!y.right[j]&&v.right[j];
       lost+=u.right[j]&&y.right[j]&&!v.right[j];
       aim(j);double lin[8];int ix[8];iota(ix,ix+8,0);
       for(int k=0;k<8;k++)lin[k]=u.y[j][k]+y.y[j][k]-x.y[j][k];
       stable_sort(ix,ix+8,[&](int a,int b){return lin[a]>lin[b];});
       bool ok=lin[ix[0]]!=lin[ix[7]];
       for(int k=0;k<8;k++)ok&=(z.wv[ix[k]]>0)==(k<4);
       plus+=!ok&&v.right[j];minus+=ok&&!v.right[j];
     }
     printf("delay,%d,%.3f,%d,%d,%d,%d,%d,%.17g,%.17g,%.17g,%.17g,%d,%d,%d,%d\n",seed,PG,policy,step,q,f,d,x.loss,y.loss,u.loss,v.loss,joint,lost,plus,minus);
   }
   if(d<128){
     int r=aim(future()%32);
     for(Z* m:{&absent,&present}){
       copy(z.wv,z.wv+8,m->wv);m->feel(r);m->learnRead(m->da.data(),m->R);
     }
   }
 }
};
