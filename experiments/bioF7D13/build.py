from pathlib import Path
s=Path('../bioF7D12/run.cpp').read_text()
s=s.replace('int run(int a,int end=END)','int run(int a,int end=END,int pulse=-1)').replace('0:y>=fth[i];}', '0:y>=fth[i];if(t==8&&pulse==i)x[t+3][i]^=1;}')
s=s[:s.index('    b=start;')]+r'''
    vector<int> cells;
    for(int i=0;i<512;i++)if(start.ok[i])cells.push_back(i);
    mt19937 draw(seed+8300000);
    shuffle(cells.begin(),cells.end(),draw);
    cells.resize(min(8,int(cells.size())));
    map<int,array<int,8>> slots;
    for(int i:cells){
     auto &ks=slots[i];iota(ks.begin(),ks.end(),0);shuffle(ks.begin(),ks.end(),draw);
     if(!dev&&rev==0)cout<<"K,"<<seed<<','<<i<<','<<ks[0]<<','<<ks[1]<<','<<ks[2]<<','<<ks[3]<<'\n';
    }
    for(int train=0;train<=(dev?0:1);train++){
     b=start;
     auto input=[&](int task){for(int t=0;t<2;t++)for(int j=0;j<8;j++)b.pat[t][j]=task?alt[t][j]:start.pat[t][j];};
     input(train);
     int writes=0;
     auto snapshot=[&](int step){
      if(dev)return;
      static Brain z;z=b;
      for(int task=0;task<2;task++){
       for(int t=0;t<2;t++)for(int j=0;j<8;j++)z.pat[t][j]=task?alt[t][j]:start.pat[t][j];
       for(int a=0;a<4;a++){
        int score=z.run(a);
        int ref[25][512];memcpy(ref,z.x,sizeof ref);
        cout<<"H,"<<seed<<','<<rev<<','<<(step?train:-1)<<','<<step<<','<<task<<','<<a<<','<<writes<<','<<score<<'\n';
        for(int i:cells){
         auto flip=[&](int mask){
          for(int j=0;j<4;j++)if(mask>>j&1){int k=slots[i][j];z.w[i][k]=3*z.sg[i][k]-z.w[i][k];}
         };
         for(int mask:{0,1,2,4,8,15}){
          flip(mask);int pert=z.run(a,END,mask?-1:i);flip(mask);
          cout<<i<<','<<mask<<','<<pert;
          for(int t=0;t<END;t++){
           int d=0;for(int j=0;j<512;j++)d+=ref[t+3][j]!=z.x[t+3][j];
           if(!mask&&t<=8)assert(d==(t==8));
           cout<<','<<d;
          }
          cout<<'\n';
         }
        }
        assert(!memcmp(z.w,b.w,sizeof b.w)&&z.run(a)==score);
       }
      }
     };
     if(!train)snapshot(0);
     mt19937 g(seed+6666);int step=0;
     for(int r:order(seed)){
      if((b.run(r)>0)!=(rev^(r/2)^(r%2))){
       b.back();
       for(int q:b.valid)if(b.probe[q]>0&&double(g())/4294967296.<-expm1(-b.rate[q/8]*b.probe[q])){
        int &w=b.w[q/8][q%8];w=3*b.sg[q/8][q%8]-w;writes++;
       }
      }
      if(++step%64==0)snapshot(step);
     }
     if(dev){
      auto check=[&](int task,int y){input(task);int m=0;for(int r=0;r<4;r++)m|=((b.run(r)>0)==(y^(r/2)^(r%2)))<<r;return m;};
      cout<<"H,"<<seed<<','<<rev<<','<<check(0,rev)<<','<<check(1,seed%2)<<','<<writes<<'\n';
     }
    }
   }
  }assert(double(clock()-startTime)/CLOCKS_PER_SEC<300);}
}
'''
Path('run.cpp').write_text(s)
