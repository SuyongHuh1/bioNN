  vector<Ep> J=H,K;
  mt19937 gen(seed+87232);
  for(int g:{12,13}){
    vector<int> ids;
    for(int a=0;a<8;a++)if(H[a].c[1]==g)ids.push_back(a);
    auto other=ids;
    do{shuffle(other.begin(),other.end(),gen);ok=true;
      for(int i=0;i<4;i++)if(pb[ids[i]]==pb[other[i]])ok=false;
    }while(!ok);
    for(int i=0;i<4;i++)for(int k:{2,3})J[ids[i]].c[k]=H[other[i]].c[k];
  }
  for(auto&e:W)if(e.c[2]!=J[e.c[0]].c[2])K.push_back(e);
  assert(K.size()==16);
  State orig=s;
  cout<<setprecision(10);
  for(string tag:{"F0","F1","M0","M1","L0","L1"}){
    s=orig;s.g.seed(seed+16430);mt19937 o(seed+9341);auto Z=H;
    auto last=s.w;double multY=0,nY=0,zero=0;
    for(int r=1;r<=40;r++){
      bool j=(tag[1]=='1')^(tag[0]=='M'?(r%2==0):tag[0]=='L'&&r>20);
      shuffle(Z.begin(),Z.end(),o);
      for(auto&z:Z){
        auto&e=j?J[z.c[0]]:z;
        int L=T[3]+30+o()%60;
        for(int t=0;t<L;t++){
          C.step(s,sig(e,t,4),true,f);
          if(t>=26&&t<36)for(int i:f)if(i/C.SZ==e.c[3]){
            multY+=mult[i];nY++;zero+=mult[i]==0;
          }
        }
      }
      if(r%5)continue;
      string key=tag+","+to_string(r)+",";
      if(r==40||tag=="F0"){
        for(int cont:{-1,0}){
          if(r!=40&&r!=5&&cont==0)continue;
          P["CONT"]=cont;string p="test,"+key;
          test(K,(p+"K").c_str(),4);test(H,(p+"H").c_str(),8);
          if(r==40||r==5){
            test(J,(p+"J").c_str(),8);test(Q,(p+"Q").c_str(),30);
            if(tag=="F0")test(W,(p+"W").c_str(),4);
          }
        }
      }
      if(tag=="F0"){
        double ab=0,shared=0,na=0,ns=0;
        for(int i=0;i<C.N*C.N;i++){
          int a=i/C.N/C.SZ,b=i%C.N/C.SZ;
          bool B=b>=8&&b<12,g=a==12||a==13,Y=b==18||b==19;
          double d=abs(s.w[i]-last[i]);
          if(a<8&&B)ab+=d,na++;
          if((g&&(B||Y))||(a>=8&&a<12&&Y))shared+=d,ns++;
        }
        last=s.w;
        double pre[2]={},omit[2]={},v[2]={};mt19937 tg(seed+991);
        for(int rep=0;rep<8;rep++)for(auto&e:H){
          State x=s;x.g.seed(tg());
          for(int t=0;t<50;t++)C.step(x,0,false,f);
          for(int t=0;t<26;t++){
            C.step(x,sig(e,t,2),false,f);
            for(int i:f)if(i/C.SZ>=8&&i/C.SZ<12)(t<21?pre:omit)[i/C.SZ!=e.c[2]]++;
            if(t==20)for(int i=8*C.SZ;i<12*C.SZ;i++)v[i/C.SZ!=e.c[2]]+=x.v[i];
          }
        }
        cout<<"trace,"<<key<<ab/na<<","<<shared/ns<<","<<nY<<","<<multY<<","<<zero;
        for(int i=0;i<2;i++){
          double n=64*(i?3:1);
          cout<<","<<pre[i]/n<<","<<omit[i]/n<<","<<v[i]/n/C.SZ;
        }
        cout<<"\n";multY=nY=zero=0;
      }
    }
  }
 }catch(Burst&){return 2;}
}
