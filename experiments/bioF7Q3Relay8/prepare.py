from pathlib import Path
root=Path('../bioF7S3')
s=(root/'model.hpp').read_text()
a=s.index('  if(learn)for(int i:f){const float er=')
b=s.index('for(int p=0;p<N;p++)',a)
prefix=s[a:b].replace('const float er=', 'mult[i]=')
s=s[:a]+prefix+'''}
  if(learn&&!f.empty()){
    for(int i:f){countAll++;sumE+=mult[i];}
    if(exchangeE)for(int a=0,b;a<int(f.size());a=b){
      b=a+1;while(b<int(f.size())&&f[b]/SZ==f[a]/SZ)++b;
      if(b-a<2)continue;
      double bal=0;int ids[48];countMix+=b-a;
      for(int j=a;j<b;j++){ids[j-a]=f[j];bal+=mult[f[j]];}
      shuffle(ids,ids+b-a,shuffleE);
      float tmp=mult[ids[0]];
      for(int j=1;j<b-a;j++)mult[ids[j-1]]=mult[ids[j]];
      mult[ids[b-a-1]]=tmp;
      for(int j=a;j<b;j++)bal-=mult[f[j]];
      assert(abs(bal)<1e-9);
    }
  }
  if(learn)for(int i:f){const float er=mult[i];'''+s[b:]
s=s.replace('struct Net{','''inline bool exchangeE=false;
inline mt19937 shuffleE;
inline double countAll=0,countMix=0,sumE=0;
inline float mult[1056];
struct Net{''')
Path('model.hpp').write_text(s)
r=(root/'run.cpp').read_text()
r=r[:r.index('  test(W,"seen"')]
r=r.replace('int seed=stoi(v[1]),GT=stoi(v[2]);for(int i=3;', 'int seed=stoi(v[1]),GT=14;string arm=v[2];exchangeE=arm.size()>1;shuffleE.seed(seed+12761);for(int i=3;')
r=r.replace('double ok=0,sil=0,m=0;', 'double ok=0,sil=0,m=0,wrong=0;').replace('sil+=n[0]+n[1]==0,m++;','sil+=n[0]+n[1]==0,wrong+=n[y]<n[1-y],m++;')
a=r.index('  printf(')
r=r[:a]+'''  cout<<nm<<","<<cont<<","<<m<<","<<ok<<","<<wrong<<","<<sil<<","<<m-ok-wrong-sil<<"\\n";};
'''+r[r.index(' try{'):]
Path('study.cpp').write_text(r+Path('tail.inc').read_text())
