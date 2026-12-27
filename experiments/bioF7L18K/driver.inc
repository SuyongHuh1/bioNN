 const string mode=getenv("MODE"),arm=getenv("ARM");
 const int limit=atoi(getenv("LIMIT"))?8:INT_MAX;
 assert(KT==8&&MD==5&&RD==32&&END==46&&GP==24&&TL==128);
 struct Pv{int q=-1,o=0;double sc=0;int n=0,on=0,el=0,ne=0;};
 int seq[2][4096];
 for(int p=0;p<2;p++){
   mt19937 gen(seed+13000000+p*100000);
   for(int k=0;k<4096;k+=16){
     iota(seq[p]+k,seq[p]+k+16,16*p);
     shuffle(seq[p]+k,seq[p]+k+16,gen);
   }
 }
 unique_ptr<Z> saved;
 for(int phase=(mode=="B"?1:0);phase<2;phase++){
   int salt=seed+phase*100000;
   mt19937 toggles(salt+14000000),gates(salt+15000000),draws(salt+16000000),filter(salt+17000000);
   vector<Pv> pv(NB);
   long nEl=0,nPr=0,nTwo=0,nOne=0,nT=0;double sT=0;
   int seen=0,hit=-1,tries=0,canceled=0,step=0;
   long W=0,err=0,rej=0;bool done=false;
   unsigned long long digest=0;
   auto header=[&](const char*tag){
     printf("%s,%d,%s,%.3f,%d,%s,%d,%d",tag,seed,arm.c_str(),PG,limit==8?8:0,mode.c_str(),phase,step);
   };
   auto evaluate=[&](Z& source,string name,bool carry,int probe){
     auto m=source;
     stream=carry;
     if(carry)memset(m.s.x,0,sizeof m.s.x);
     unsigned acc=0;double loss[2]={};string predictions;
     int output[32]={};
     for(int pos=carry?-32:0;pos<(probe?16:32);pos++){
        int k=pos+32;
        int j=carry?(k%2)*16+(k/2)%16:pos;
        int r=aim(j);copy(z.wv,z.wv+8,m.wv);
        if(probe==1||probe==2){
          int other=probe==1?(j/4+1)%4:4+j/4;
          copy(pat[other][0],pat[other][0]+8,n.pat[0][0]);
        }
        if(probe==3){
          int a=j/4,tg=1^(y[a]^(r/2)^(r%2));
          for(int q=0;q<8;q++)m.wv[q]=nx[2*a+tg][q]?1:-1;
        }
        double score=m.feel(r);
        if(pos<0)continue;
        loss[j/16]-=score/16;
        acc|=unsigned(m.lines==8)<<j;
        for(int q=0;q<8;q++)output[j]|=int(m.pl[q])<<q;
     }
     stream=false;
     header("eval");printf(",%s,%08x,%.17g,%.17g,",name.c_str(),acc,loss[0],loss[1]);
     for(int i=0;i<(probe?16:32);i++)printf("%02x",output[i]);puts("");
   };
   auto inspect=[&](){
     int pending=0;for(auto&p:pv)pending+=p.q>=0;
     assert(tries==W+rej+canceled+pending&&seen==nOne+2*nTwo&&step==nOne+nTwo);
     header("cost");printf(",%ld,%d,%d,%ld,%d,%d,%ld,%ld,%llu\n",W,hit,tries,rej,canceled,pending,nOne,nTwo,digest);
     evaluate(z,"reset",false,0);
     if(step==4096){
       evaluate(z,"stream",true,0);
       if(mode=="AB"&&phase==0){
         saved=make_unique<Z>(z);
         if(limit==INT_MAX&&PG==.001){
           evaluate(z,"recombine",false,1);evaluate(z,"shared",false,2);evaluate(z,"conflict",false,3);
         }
       }
       if(mode=="AB"&&phase==1){
         auto m=z;m.rv=saved->rv;evaluate(m,"X1R0",false,0);
         auto u=*saved;u.rv=z.rv;evaluate(u,"X0R1",false,0);
       }
     }
   };
   if(phase==0&&mode=="AB"&&arm=="R"){
     for(int j=0;j<32;j++){
       int r=aim(j);header("stim");printf(",%d,",j);
       for(int t:{1,0})for(int i=0;i<8;i++)printf("%d",pat[j/4][t][i]^(t?r/2:r%2));
       printf(",");for(int q=0;q<8;q++)printf("%d",z.wv[q]>0);puts("");
     }
   }
   inspect();
   while(step<4096){
     int b=mode=="mix"?seq[step%2][2048*phase+step/2]:seq[phase][step];
     step++;digest=digest*65537+b;
     /*LEARN*/
     if(W==limit&&step==hit)for(auto&p:pv)if(p.q>=0){p.q=-1;canceled++;}
     if(step==4096)for(auto&p:pv)if(p.q>=0){p.q=-1;canceled++;}
     if(step==128||step==512||step==1024||step==2048||step==3072||step==4096||step==hit)inspect();
   }
 }
 return 0;
}}}
