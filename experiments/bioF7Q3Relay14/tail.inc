  auto w5=move(early.w),w40=move(s.w);
  ofstream jac(to_string(seed)+".bin",ios::binary);
  for(bool match:{false,true}){
    int id=0;mt19937 tg(seed+991);
    for(int rep=0;rep<(match?8:4);rep++)for(auto&e:(match?H:K)){
      ++id;auto rn=tg();
      string group=match?"H":H[e.c[0]].c[3]==e.c[3]?"same":"diff";
      Pchan=H[e.c[0]].c[2];Bchan=e.c[2];
      auto prep=[&](const State& base,const vector<float>& w){
        State z=base;z.g.seed(rn);frozen=w.data();gate=3;lag=pulse=-1;
        external.clear();
        for(int t=-50;t<21;t++)C.step(z,t<0?0:sig(e,t,3),false,f);
        return z;
      };
      State a=prep(early,w5),b=prep(s,w40);
      assert(a.g==b.g);
      vector<float> ref;
      using Resp=array<int16_t,20>;
      auto test=[&](const State& pre,bool old,int mask=3,int delay=-1,int col=-1,float dx=0.f){
        State z=pre;frozen=old?w5.data():w40.data();
        gate=mask;lag=delay;eps=dx;external.clear();Resp y{};
        for(int t=21;t<36;t++){
          pulse=col>=0&&t==21+col%5?(col<5?Pchan:Bchan):-1;
          C.step(z,sig(e,t,3),false,f);
          if(t>=26)for(int i:f)if(i>=864&&i<960)y[t-26+10*(i/48!=e.c[3])]++;
        }
        if(ref.empty())ref=external;
        assert(external==ref&&ref.size()==144);
        return y;
      };
      auto emit=[&](string arm,Resp y){
        cout<<group<<","<<id<<","<<arm;
        for(auto v:y)cout<<","<<v;
        cout<<"\n";
      };
      auto y5=test(a,true),y40=test(b,false);
      emit("early",y5);emit("late",y40);
      emit("state",test(a,false));emit("weight",test(b,true));
      for(int mode=0;mode<9;mode++){
        State z=b;
        if(mode==0)z.v=a.v;
        if(mode==1)z.fa=a.fa;
        if(mode==2){
          z.vi=a.vi;
          for(int k=0;k<R;k++)copy_n(a.bi.begin()+((a.t+k)%R)*NI,NI,z.bi.begin()+((b.t+k)%R)*NI);
        }
        if(mode>=3)for(int k=0;k<26;k++)for(int i=0;i<C.N;i++){
          bool B=i>=384&&i<576,Y=i>=864&&i<960;
          if(mode==3||(mode==4&&B)||(mode==5&&Y)||(mode==6&&(B||Y))||(mode==7&&k<5)||(mode==8&&k>=5&&k<15))
            z.buf[((b.t+k)%R)*C.N+i]=a.buf[((a.t+k)%R)*C.N+i]*(b.G/a.G);
        }
        emit(vector<string>{"v","fa","inh","buf","toB","toY","toBY","soon","later"}[mode],test(z,false));
      }
      if(match)continue;
      emit("none",test(b,false,0));emit("P",test(b,false,1));emit("B",test(b,false,2));
      emit("lagP",test(b,false,3,1));emit("lagB",test(b,false,3,2));
      if(group!="diff")continue;
      for(bool old:{true,false})for(float h:{.02f,.01f})for(int col=0;col<10;col++)for(int sign:{1,-1}){
        auto response=test(old?a:b,old,3,-1,col,h*sign);
        jac.write((char*)response.data(),sizeof(response));
      }
    }
  }
 }catch(Burst&){return 2;}
}
