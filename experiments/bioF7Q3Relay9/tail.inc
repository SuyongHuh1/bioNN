  State early;
  s.g.seed(seed+16430);mt19937 o(seed+9341);auto Z=H;
  for(int r=1;r<=40;r++){
    shuffle(Z.begin(),Z.end(),o);
    for(auto&e:Z){int L=T[3]+30+o()%60;for(int t=0;t<L;t++)C.step(s,sig(e,t,4),true,f);}
    if(r==5)early=s;
  }
  State late=s;
  auto probe=[&](string tag){
    for(int cont:{-1,0}){
      P["CONT"]=cont;
      test(W,(tag+",W").c_str(),4);
      test(H,(tag+",H").c_str(),8);
      test(Q,(tag+",Q").c_str(),30);
    }
  };
  probe("late");s=early;probe("early");
  auto change=[&](string tag,int mask,bool cut,bool before=false){
    s=before?early:late;
    for(int j=0;j<C.N*C.N;j++){
      int a=j/C.N/C.SZ,b=j%C.N/C.SZ;
      bool A=a<8,B=a>=8&&a<12,g=a==12||a==13,Y=b==18||b==19,toB=b>=8&&b<12;
      int group=A&&toB?1:A&&Y?2:g&&toB?4:B&&Y?8:g&&Y?16:32;
      if(mask&group)s.w[j]=cut?0:early.w[j];
    }
    probe(tag);
  };
  change("earlyCut",3,true,true);
  change("cutAB",1,true);change("cutAY",2,true);change("cutBoth",3,true);
  change("oldAB",1,false);change("oldAY",2,false);change("oldBoth",3,false);
  change("oldgB",4,false);change("oldBY",8,false);change("oldgY",16,false);
  change("oldShared",28,false);change("oldAll",63,false);
  for(string arm:{"rest","relearn","naive"}){
    s=arm=="naive"?C.s0:late;
    if(arm=="naive")for(int t=0;t<200;t++)C.step(s,0,true,f);
    s.g.seed(seed+38119);mt19937 order(seed+8353);auto D=W;
    shuffle(D.begin(),D.end(),order);
    for(auto&e:D){int L=T[3]+30+order()%60;for(int t=0;t<L;t++)C.step(s,arm=="rest"?0:sig(e,t,4),true,f);}
    probe(arm);
  }
 }catch(Burst&){return 2;}
}
