from pathlib import Path
s=Path('equal.cpp').read_text().replace('WGOZCLSH','LHRTKJ')
s=s.replace('if(arm==\'S\')shuffle(h.begin(),h.end(),r);',"""if(arm=='J')shuffle(h.begin(),h.end()-1,r);
     if(arm=='K'||arm=='T'){
      int len=arm=='K'?3:6;
      for(int t=0;t<6;t++){
       auto ref=pastPath(p,t);
       if(equal(h.end()-len,h.end(),ref.end()-len))return &P;
      }
      return &N;
     }
     if(arm=='R'||arm=='J'){
      auto dist=[](Feature a,Feature b){
       double q=0;for(int d=0;d<DIM;d++)q+=(a[d]-b[d])*(a[d]-b[d]);return q;
      };
      double scale=0;
      for(int i=0;i<4;i++)for(int j=i+1;j<4;j++)for(int d=0;d<DIM;d++){
       double x=first.m.base.u[i*DIM+d]-first.m.base.u[j*DIM+d];scale+=x*x/6;
      }
      auto f=feat(h);
      for(int t=0;t<6;t++)if(dist(f,feat(pastPath(p,t)))<=scale/64)return &P;
      return &N;
     }""").replace('auto u=select(pastNum(x,y),false);','auto h=pastNum(x,y);h[5]=p.at(5);auto u=select(h,false);')
Path('more.cpp').write_text(s)
