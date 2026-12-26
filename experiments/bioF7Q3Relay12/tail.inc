  s.g.seed(seed+16430);mt19937 o(seed+9341);auto Z=H;State early;
  for(int r=1;r<=40;r++){
    shuffle(Z.begin(),Z.end(),o);
    for(auto&e:Z){int L=T[3]+30+o()%60;for(int t=0;t<L;t++)C.step(s,sig(e,t,4),true,f);}
    if(r==5)early=s;
  }
  cout<<setprecision(11);
  const auto delays=C.d;
  double worst=0;bool example=false;
  for(bool match:{false,true}){
    mt19937 tg(seed+991);int id=0;
    for(int rep=0;rep<(match?8:4);rep++)for(auto&e:(match?H:K)){
      int p=H[e.c[0]].c[2],b=e.c[2],y=e.c[3],other=37-y;
      string group=match?"H":H[e.c[0]].c[3]==y?"same":"diff";
      auto rn=tg();++id;
      auto src=[&](int c){return c==p?0:c==b?1:c<8?2:(c==12||c==13)?3:4;};
      for(int r:{5,40}){
        const State& saved=r==5?early:s;
        State start=saved;start.g.seed(rn);
        for(int j=0;j<50;j++)C.step(start,0,false,f);
        for(int arm=0;arm<=(r==5?0:6);arm++){
          State z=start;
          int type=arm==1||arm==3?0:arm==2||arm==4?1:arm-3;
          if(arm)for(int i=0;i<C.N;i++)if(src(i/48)==type)
            for(int q=864;q<960;q++){
              int m=i*C.N+q;
              if(arm==3||arm==4)C.d[m]+=3;else z.w[m]=0;
            }
          int n[2]={},first[2]={99,99},np=0,nb=0;
          vector<int> fired[36];double E[36]={};
          for(int t=0;t<36;t++){
            rec=(!arm&&t>=26)?t-26:-1;
            C.step(z,sig(e,t,3),false,f);
            if(!arm){fired[t]=f;E[t]=z.e;}
            for(int i:f){
              if(t>=21&&t<=25){np+=i/48==p;nb+=i/48==b;}
              if(t>=26&&(i/48==y||i/48==other)){
                int j=i/48!=y;n[j]++;first[j]=min(first[j],t);
              }
            }
          }
          rec=-1;if(arm==3||arm==4)C.d=delays;
          ostringstream row;row<<"row,"<<group<<","<<id<<","<<r<<","<<arm<<","<<n[0]<<","<<n[1];
          if(arm){cout<<row.str()<<"\n";continue;}
          // Sparse products W_d x(t-d). Also apply the other snapshot to exactly the same history.
          double cur[10][96]={},tick[10][5][2]={},proj[5]={},cross[5]={};
          double moment[2]={},amount[2]={},peak[2]={-1e9,-1e9};
          const auto& alt=(r==5?s:early).w;
          for(int t=26;t<36;t++){
            int a=t-26;
            for(int d=1;d<=26;d++){
              double scale=8.*exp(-.5*(E[t-1]-E[t-d]));
              for(int i:fired[t-d]){
                int g=src(i/48);
                for(int q=864;q<960;q++){
                  int m=i*C.N+q;if(delays[m]!=d)continue;
                  int j=q/48!=y;double val=scale*saved.w[m],sign=(j?-1.:1.)/48;
                  cur[a][q-864]+=val;tick[a][g][j]+=val/48;
                  proj[g]+=val*sign;cross[g]+=scale*alt[m]*sign;
                  if(g<2){moment[g]+=val*t;amount[g]+=val;}
                }
              }
            }
          }
          bool emit=seed%1000==0&&group=="diff"&&r==40&&!example&&nb>np&&n[1]>n[0];
          double totalI=0;
          for(int a=0;a<10;a++){
            double mx[2]={-1e9,-1e9},vp[2]={-1e9,-1e9},actual[2]={};
            for(int l=0;l<96;l++){
              int j=(l/48+18)!=y;
              worst=max(worst,abs(input12[a][l]-cur[a][l]));
              actual[j]+=input12[a][l]/48;
              mx[j]=max(mx[j],margin12[a][l]);vp[j]=max(vp[j],v12[a][l]);
              peak[j]=max(peak[j],mx[j]);
            }
            totalI+=inh12[a];
            if(emit){
              cout<<"example,"<<id<<","<<e.c[0]<<","<<p<<","<<b<<","<<y<<","<<a+26<<","<<inh12[a];
              for(int j=0;j<2;j++){
                cout<<","<<actual[j]<<","<<vp[j]<<","<<mx[j];
                for(int g=0;g<5;g++)cout<<","<<tick[a][g][j];
              }
              cout<<"\n";
            }
          }
          if(emit)example=true;
          cout<<row.str()<<","<<np<<","<<nb<<","<<first[0]<<","<<first[1]<<","<<peak[0]<<","<<peak[1]<<","<<totalI;
          for(int j=0;j<2;j++)cout<<","<<amount[j]/96<<","<<moment[j]/96;
          for(int g=0;g<5;g++)cout<<","<<proj[g]<<","<<cross[g];
          cout<<"\n";
        }
      }
    }
  }
  cout<<"error,"<<worst<<"\n";
 }catch(Burst&){return 2;}
}
