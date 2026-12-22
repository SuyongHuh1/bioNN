from pathlib import Path
s=Path('../bioF7D11/run.cpp').read_text()
s=s.replace(' void back(){',' float echo[22][512]; void back(){memset(echo,0,sizeof echo);').replace('float a=b[t+3][i];','float a=echo[t][i]=b[t+3][i];')
s=s[:s.index('   if(!count)fixed')]+'''   if(count)continue;
   string rule="D";
'''+s[s.index('    start=b;'):]
s=s.replace('for(int p=0;p<2;p++)','for(int p=0;p<1;p++)')
s=s[:s.index('    int Bf=')]+r'''
    cout<<"H,"<<seed<<','<<rev<<','<<A<<','<<B<<','<<wr[0]<<endl;
    if(dev){swapB();continue;}
    int r=-1;
    for(int a:order(seed+100000))if((b.run(a)>0)!=(by^(a/2)^(a%2))){r=a;break;}
    if(r<0){swapB();cout<<"N,"<<seed<<','<<rev<<",noerror\n";continue;}
    b.back();
    vector<int> slots[512],cells;
    for(int q:b.valid)if(b.probe[q]>0)slots[q/8].push_back(q%8);
    for(int i=0;i<512;i++)if(slots[i].size()>=4)cells.push_back(i);
    mt19937 rnd(7000000+2*seed+rev);
    shuffle(cells.begin(),cells.end(),rnd);
    cout<<"N,"<<seed<<','<<rev<<','<<cells.size()<<'\n';
    for(int j=0;j<min(8,int(cells.size()));j++){
     int i=cells[j];auto &K=slots[i];shuffle(K.begin(),K.end(),rnd);
     assert((b.run(r)>0)!=(by^(r/2)^(r%2)));
     cout<<"Q,"<<seed<<','<<rev<<','<<r<<','<<i<<','<<A<<','<<B;
     for(int h=0;h<4;h++)cout<<','<<K[h];
     for(int h=0;h<4;h++)for(int l=h+1;l<4;l++){
      double score=0,co=0;
      for(int t=0;t<END;t++){
       auto dw=[&](int k){return b.x[t+3-b.dl[i][k]][b.src[i][k]]*(3*b.sg[i][k]-2*b.w[i][k]);};
       int x=dw(K[h]),y=dw(K[l]);if(!x||!y)continue;
       auto flip=[&](int d){return (b.v[t+3][i]+d>=b.th[i])!=b.x[t+3][i];};
       co+=b.echo[t][i];
       if(!flip(x)&&!flip(y)&&flip(x+y))score+=b.echo[t][i];
      }
      cout<<','<<score<<','<<co;
     }
     auto test=[&](int m){
      auto toggle=[&](){for(int h=0;h<4;h++)if(m>>h&1){int k=K[h];b.w[i][k]=3*b.sg[i][k]-b.w[i][k];}};
      toggle();int bm=check(by,0,512);swapB();int am=check(rev,0,512);swapB();toggle();
      cout<<','<<am<<','<<bm;
     };
     for(int h=0;h<4;h++)test(1<<h);
     for(int h=0;h<4;h++)for(int l=h+1;l<4;l++)test((1<<h)|(1<<l));
     cout<<'\n';
     assert(check(by,0,512)==B);swapB();assert(check(rev,0,512)==A);swapB();
    }
    swapB();
   }
  }assert(double(clock()-startTime)/CLOCKS_PER_SEC<300);}
}
'''
Path('run.cpp').write_text(s)
