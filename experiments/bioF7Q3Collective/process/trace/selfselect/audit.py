from pathlib import Path
s=Path('trial.cpp').read_text().replace('string("OWRFLV")','string("RD")')
s=s.replace('if(mode==\'W\'){',"""if(mode=='D'){
   if(learn){
    if(n&&x==z){y=z;live=true;changes++;}
    x=z;n++;
   }
   return live&&y==z;
  }
  if(mode=='W'){""")
s=s.replace('State z{};\n   for(int j=mode',"""State z{};
   if(mode=='D'){
    for(int t=0;t<3;t++)z[t]=h[t+3];
    return z;
   }
   for(int j=mode""")
s=s.replace('string("RSZ")','string("RIB")')
s=s.replace("if(arm=='O')return int(ispath);","""if(arm=='I')return int(writes[ispath][1]>writes[ispath][0]);
    if(arm=='O')return int(ispath);""")
s=s.replace('auto &t=banks[pa];','if(arm==\'B\')pb=pc=pa;\n   auto &t=banks[pa];')
Path('audit.cpp').write_text(s)
