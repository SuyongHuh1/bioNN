  cout<<setprecision(10);
  auto inspect=[&](int r){
    for(string a:{"match","same","diff"}){
      mt19937 tg(seed+991);double x[2][7]={};int m=0;
      for(int rep=0;rep<(a=="match"?8:4);rep++)for(auto&e:(a=="match"?H:K)){
        State z=s;z.g.seed(tg());auto guess=H[e.c[0]];
        if(a!="match"&&((guess.c[3]==e.c[3])!=(a=="same")))continue;
        m++;for(int j=0;j<50;j++)C.step(z,0,false,f);
        for(int t=0;t<26;t++){
          C.step(z,sig(e,t,3),false,f);
          auto b=x[t>=21];
          for(int i:f){b[0]+=i/48==guess.c[2];b[1]+=i/48==e.c[2];}
          b[6]+=inh;
          if(t==20||t==25)for(int j=0;j<48;j++){
            int i=guess.c[2]*48+j,k=e.c[2]*48+j;
            b[2]+=z.v[i]/48;b[3]+=z.v[k]/48;b[4]+=z.fa[i]/48;b[5]+=z.fa[k]/48;
          }
        }
      }
      cout<<"trace,"<<r<<","<<a<<","<<m;
      for(auto&b:x)for(double v:b)cout<<","<<v;cout<<"\n";
    }
  };
  P["CONT"]=-1;s.g.seed(seed+16430);mt19937 o(seed+9341);auto Z=H;
  auto train=[&](int r){
    shuffle(Z.begin(),Z.end(),o);
    for(auto&e:Z){int L=T[3]+30+o()%60;for(int t=0;t<L;t++)C.step(s,sig(e,t,4),true,f);}
    if(mode==1&&r%5==0){
      cout<<"mass,"<<r;
      for(int g=0;g<2;g++){cout<<","<<plusW[g]<<","<<minusW[g];plusW[g]=minusW[g]=0;}
      cout<<"\n";
    }
  };
  mode=1;for(int r=1;r<=5;r++)train(r);
  inspect(5);State early=s;auto oo=o;auto ZZ=Z;
  vector<Ep> same,diff;
  for(auto&e:K)(H[e.c[0]].c[3]==e.c[3]?same:diff).push_back(e);
  for(int m:{1,2,3}){
    mode=m;s=early;o=oo;Z=ZZ;
    try{
      for(int r=6;r<=40;r++)train(r);
      if(m==1)inspect(40);
      for(int j=0;j<(m==1?4:1);j++){
        cut=j;auto p="probe,"+to_string(m)+","+to_string(j)+",";
        test(K,(p+"K").c_str(),4);test(H,(p+"H").c_str(),8);
        test(same,(p+"same").c_str(),4);test(diff,(p+"diff").c_str(),4);
      }
      cut=0;
    }catch(Burst&){cout<<"failed,"<<m<<"\n";cut=0;}
  }
 }catch(Burst&){cout<<"burst\n";return 2;}
}
