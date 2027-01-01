from pathlib import Path
s=Path('device.cpp').read_text()
s=s.replace('key[j]=advanceZ(key[j-1],q.at(j-1),f);','key[j]=encode(pastPath(q,j),f);')
s=s.replace('if(!core&&mode!=4&&mode!=7)continue;', 'if(!core)continue;')
s=s.replace('vector<int>{48,atoi(argv[4])}','vector<int>{48,24,12,8}')
s=s.replace('for(int n:{1,2,3,4,6,8,12})','for(int n:{12})')
s=s.replace('for(int d:ds)for(int n:{12})','''for(int d:ds){
      for(float th:{.003f,.015f,.02f,.025f,.03f}){
       vector<int> active;
       int missed=0,extra=0,wrong=0;
       for(int pass=0;pass<2;pass++)for(int i=0;i<12;i++){
        auto z=encode(pastPath(paths[i],0),input);int best=-1;float low=1.e9;
        for(int j:active){
         float val=dist(z,pool[j].key[0],d);
         if(val<low){best=j;low=val;}
        }
        if(low>th){
         if(!pass)active.push_back(i);
         else extra++;
        }else if(!pass)missed++;
        else if(best!=i)wrong++;
       }
       cerr<<seed<<','<<mode<<','<<d<<','<<th<<','<<active.size()<<','<<missed<<','<<extra<<','<<wrong<<'\\n';
      }
     }
     for(int d:ds)for(int n:{12})''')
Path('window.cpp').write_text(s)
