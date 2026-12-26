  cout<<"stats,"<<setprecision(12)<<countAll<<","<<sumE/countAll<<","<<countMix/countAll<<"\n";
  auto probe=[&](string tag,int r,const vector<Ep>&target,bool all){
    for(int cont:{-1,0}){
      P["CONT"]=cont;
      string prefix=tag+","+to_string(r)+",";
      if(all)test(W,(prefix+"W").c_str(),4);
      test(target,(prefix+"H").c_str(),8);
      if(all)test(Q,(prefix+"Q").c_str(),30);
    }
  };
  probe("T",0,H,true);
  if(exchangeE)return 0;
  State learned=s;
  for(string tag:{"T","X","N"}){
    auto Y=H;
    if(tag=="X")for(auto&e:Y)e.c[3]=37-e.c[3];
    s=tag=="N"?C.s0:learned;
    if(tag=="N")for(int j=0;j<200;j++)C.step(s,0,true,f);
    if(tag!="T")probe(tag,0,Y,tag!="N");
    s.g.seed(seed+16430);mt19937 o(seed+9341);auto Z=Y;
    for(int r=1;r<=40;r++){
      shuffle(Z.begin(),Z.end(),o);
      for(auto&e:Z){int L=T[3]+30+o()%60;for(int t=0;t<L;t++)C.step(s,sig(e,t,4),true,f);}
      if(r==5||r==40)probe(tag,r,Y,tag!="N");
    }
  }
 }catch(Burst&){cout<<"burst\n";return 2;}
}
