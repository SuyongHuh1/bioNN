from pathlib import Path
s=Path('../bioF7M7/run.cpp').read_text()
s=s[:s.index('   if(dev)continue;')]
s=s.replace('for(int arm=dev?2:0;', 'for(int arm=2;')
i=s.index('     cout<<endl;')
s=s[:i]+'''     if(limit==0||limit==4096){
      ofstream dump("raw/"+to_string(seed)+".bin",ios::binary|ios::app);
      for(int j=0;j<2;j++){
       input(j);
       for(int r=0;r<4;r++){
        s.z.run(r);
        for(int i=0;i<N;i++)if(okcell[i]){
         auto mask=[&](int src,int d){
          unsigned char v=0;
          for(int t=14;t<22;t++)v|=s.z.s.x[t+3-d][src]<<(t-14);
          dump.put(v);
         };
         mask(i,0);
         for(auto e:n.e[i])mask(e.j,e.d);
        }
       }
      }
      input(0);dump.flush();assert(dump);
     }
''' +s[i:]+'''  }
 }
}
'''
Path('run.cpp').write_text(s)
