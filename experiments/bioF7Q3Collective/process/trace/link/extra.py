from pathlib import Path
s=Path('cycles.cpp').read_text().replace('string("GFOXT")','string("FELH")')
s=s.replace('arm==\'F\'?frozen:pool[0].run.m.base.u','frozen')
s=s.replace('auto choose=', '''auto features=[&](Hist h){
   if(arm=='L'||arm=='H'){
    State z{};z[h[5]]=1;if(arm=='H')z[4+h[4]]=1;return z;
   }
   State z=encode(h,source());
   if(arm=='E')for(int j=8;j<DIM;j++)z[j]=z[j%8];
   return z;
  };
  auto choose=''').replace('encode(pastPath(paths[task],offset),source())','features(pastPath(paths[task],offset))')
s=s.replace('tail=advanceZ(tail,q.at(t),source());','tail=features(pastPath(q,t+1));')
s=s.replace('for(int duration:{0,5})','for(int duration:{5})')
Path('extra.cpp').write_text(s)
