  cout<<setprecision(10);
  auto w5=move(early.w),w40=move(s.w);
  int N=C.N;
  auto weights=[&](int r,const vector<float>& w){
    mt19937 gen(seed+15513);
    for(int u=0;u<5;u++){
      int lo[]={0,12,0,12,8},hi[]={8,14,8,14,12};
      int first=u<2?384:864,last=u<2?576:960;
      double sum[3]={},ctrl[3]={};int n[3]={};
      for(int i=lo[u]*48;i<hi[u]*48;i++){
        vector<float> tmp(w.begin()+i*N+first,w.begin()+i*N+last);
        shuffle(tmp.begin(),tmp.end(),gen);
        for(int j=first;j<last;j++){
          int m=i*N+j,t=band(C.d[m]);sum[t]+=w[m];ctrl[t]+=tmp[j-first];n[t]++;
        }
      }
      cout<<"weight,"<<r<<","<<u;
      for(int k=0;k<3;k++)cout<<","<<sum[k]/n[k]<<","<<ctrl[k]/n[k];
      cout<<"\n";
    }
  };
  weights(0,C.s0.w);weights(5,w5);weights(40,w40);
  double err=0,massErr=0;
  for(bool match:{false,true}){
    int id=0;mt19937 tg(seed+991);
    for(int rep=0;rep<(match?8:4);rep++)for(auto&e:(match?H:K)){
      ++id;auto rn=tg();
      string group=match?"H":H[e.c[0]].c[3]==e.c[3]?"same":"diff";
      using V=vector<float>;using Parts=array<V,3>;
      Parts past;
      for(int r:{5,40}){
        const State& base=r==5?early:s;
        frozen=(r==5?w5:w40).data();
        State pre=base;pre.g.seed(rn);cut=-1;
        for(int t=-50;t<0;t++)C.step(pre,0,false,f);
        State start=pre;Parts part;
        for(auto&v:part)v.assign(N*15,0);
        for(int t=0;t<21;t++){
          C.step(start,sig(e,t,3),false,f);
        }
        // Derive normalized components from the recorded delivery history,
        // including spikes in the last five rest ticks.
        for(auto&v:part)fill(v.begin(),v.end(),0);
        State scan=base;scan.g.seed(rn);
        for(int t=-50;t<21;t++){
          C.step(scan,t<0?0:sig(e,t,3),false,f);
          if(t< -5)continue;
          double scale=8*exp(-.5*(start.e-scan.e));
          for(int i:f){
            int c=i/48,g=c<8?0:(c==12||c==13)?1:2;
            for(int q=0;q<N;q++){
              int j=i*N+q,k=t+C.d[j]-21;
              if(k>=0&&k<15)part[g][k*N+q]+=frozen[j]*scale;
            }
          }
        }
        V Q(N*15),arr(N*15);
        for(int k=0;k<15;k++)for(int q=0;q<N;q++){
          int j=k*N+q;Q[j]=start.buf[((start.t+k)%R)*N+q]/start.G;
          err=max(err,abs(double(Q[j])-part[0][j]-part[1][j]-part[2][j]));
        }
        if(r==5)past=part;
        auto test=[&](string tag,State z,bool record=false,const V* replay=nullptr,int mute=-1){
          cut=mute;
          if(mute>=0)for(int t=0;t<21;t++)C.step(z,sig(e,t,3),false,f);
          if(replay)fill(z.buf.begin(),z.buf.end(),0);
          int n[2]={};
          for(int k=0;k<15;k++){
            if(record){
              double decay=exp(-.5*(z.e-start.e));
              for(int i=0;i<N;i++)arr[k*N+i]=Q[k*N+i]*decay;
            }
            add15=replay?replay->data()+k*N:nullptr;
            C.step(z,sig(e,21+k,3),false,f);
            if(k>=5)for(int i:f)if(i>=864&&i<960)n[i/48!=e.c[3]]++;
          }
          add15=nullptr;cut=-1;
          cout<<group<<","<<id<<","<<r<<","<<tag<<","<<n[0]<<","<<n[1]<<"\n";
        };
        test("base",start,true);
        if(r==40){
          auto change=[&](string tag,int mask,int dest=0){
            State z=start;
            for(int k=0;k<15;k++)for(int i=0;i<N;i++){
              if(dest==1&&(i<384||i>=576))continue;
              if(dest==2&&(i<864||i>=960))continue;
              int j=k*N+i;double value=0;
              for(int g=0;g<3;g++)value+=((mask>>g)&1?past:part)[g][j];
              z.buf[((z.t+k)%R)*N+i]=value*z.G;
            }
            test(tag,move(z));
          };
          change("rebuild",0);change("A",1);change("g",2);change("Ag",3);
          change("rest",4);change("all",7);
          change("AB",1,1);change("AY",1,2);change("gB",2,1);change("gY",2,2);
        }
        test("replay",start,false,&arr);
        mt19937 perm(rn^115155u);
        for(int iter=0;iter<4;iter++){
          for(string tag:{"within","full"}){
            int ix[15];iota(ix,ix+15,0);
            if(tag=="within"){shuffle(ix,ix+5,perm);shuffle(ix+5,ix+15,perm);}
            else shuffle(ix,ix+15,perm);
            V y(N*15);
            for(int k=0;k<15;k++)copy_n(arr.begin()+ix[k]*N,N,y.begin()+k*N);
            for(int i=0;i<N;i++){
              double balance=0;
              for(int k=0;k<15;k++)balance+=double(y[k*N+i])-arr[k*N+i];
              massErr=max(massErr,abs(balance));
            }
            test(tag,start,false,&y);
          }
        }
        for(int d=0;d<3;d++)test("cut"+to_string(d),pre,false,nullptr,d);
      }
    }
  }
  cout<<"error,"<<err<<","<<massErr<<"\n";
 }catch(Burst&){return 2;}
}
