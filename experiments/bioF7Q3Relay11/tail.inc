  State orig=s;
  for(string tag:{"T","X"}){
    s=orig;auto Y=H;
    if(tag=="X")for(auto&e:Y)e.c[3]=37-e.c[3];
    s.g.seed(seed+16430);mt19937 o(seed+9341);auto Z=Y;
    for(int r=0;r<=40;r++){
      if(r){shuffle(Z.begin(),Z.end(),o);
        for(auto&e:Z){int L=T[3]+30+o()%60;for(int t=0;t<L;t++)C.step(s,sig(e,t,4),true,f);}
      }
      if(r!=40&&(tag=="X"||(r!=0&&r!=5)))continue;
      for(int c:{-1,0}){
        P["CONT"]=c;auto p=tag+","+to_string(r)+",";
        test(W,(p+"W").c_str(),4);test(Y,(p+"H").c_str(),8);test(Q,(p+"Q").c_str(),30);test(K,(p+"K").c_str(),4);
      }
    }
  }
 }catch(Burst&){cout<<"burst\n";return 2;}
}
