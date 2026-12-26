  ofstream bin(to_string(seed)+".bin",ios::binary);
  for(const State* z:{&early,&s})for(int i=384;i<576;i++)
    bin.write((char*)&z->w[i*C.N+864],96*sizeof(float));
  for(int i=384;i<576;i++)bin.write((char*)&C.d[i*C.N+864],96);
  for(bool match:{false,true}){
    mt19937 tg(seed+991);int id=0;
    for(int rep=0;rep<(match?8:4);rep++)for(auto&e:(match?H:K)){
      string g=match?"H":H[e.c[0]].c[3]==e.c[3]?"same":"diff";
      auto rn=tg();++id;
      b0=e.c[2]*48;Raster past;
      for(int r:{5,40}){
        State start=r==5?early:s;
        start.g.seed(rn);
        for(int j=0;j<50;j++)C.step(start,0,false,f);
        for(int t=0;t<21;t++)C.step(start,sig(e,t,3),false,f);
        Raster now;unsigned char features[5][192]={};
        auto trial=[&](const Raster* x,bool old){
          State z=start;array<int,2> n{};
          for(int t=21;t<36;t++){
            events=x&&t<26?&(*x)[t-21]:nullptr;
            prior=old?early.w.data():nullptr;
            C.step(z,sig(e,t,3),false,f);
            for(int i:f){
              if(!x&&t<26){
                if(i>=384&&i<576)features[t-21][i-384]=1;
                if(i>=b0&&i<b0+48)now[t-21].push_back(i);
              }
              if(t>=26&&i>=864&&i<960)n[i/48!=e.c[3]]++;
            }
          }
          events=nullptr;prior=nullptr;
          return n;
        };
        auto ref=trial(nullptr,false);
        auto copy=trial(&now,false);assert(ref==copy);
        bin.write((char*)features,sizeof(features));
        cout<<g<<","<<id<<","<<r<<","<<e.c[2]<<","<<e.c[3]<<","<<ref[0]<<","<<ref[1];
        if(r==5)past=now;
        auto emit=[&](const Raster& x,bool old=false){
          auto n=trial(&x,old);cout<<","<<n[0]<<","<<n[1];
        };
        mt19937 rng(rn^0x41ac81u);
        for(int k=0;k<4;k++){
          int cells[48],times[5];iota(cells,cells+48,0);iota(times,times+5,0);
          shuffle(cells,cells+48,rng);shuffle(times,times+5,rng);
          Raster I,Tm,IT;
          for(int t=0;t<5;t++){
            for(int i:now[t])I[t].push_back(b0+cells[i-b0]);
            sort(I[t].begin(),I[t].end());
            Tm[times[t]]=now[t];IT[times[t]]=I[t];
          }
          emit(I);emit(Tm);emit(IT);
        }
        if(r==40){emit(past);emit(now,true);emit(past,true);}
        cout<<"\n";
      }
    }
  }
 }catch(Burst&){return 2;}
}
