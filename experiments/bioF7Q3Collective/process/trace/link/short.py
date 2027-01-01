from pathlib import Path
s=Path('mixed.cpp').read_text().replace('string("RO")','string("R")').replace('string("025SI")','string("0123456X")')
s=s.replace('auto read=[&]', '''auto cue=[&](Hist h,const U&u){
    State z{};
    int n=arm=='X'?6:arm-'0';
    for(int j=6-n;j<6;j++)z=advanceZ(z,h[j],u);
    return z;
   };
   auto read=[&]''')
i=s.index("    if(arm=='O')return int(ispath);")
j=s.index('   };',i)
s=s[:i]+'''    State z=cue(h,banks[0].m.base.u);
    return marks.dist(z,5)<=.03f||rt.select(z,false);
'''+s[j:]
s=s.replace('State z=encode(pastPath(p,j),u.base.u);','''auto h=pastPath(p,j);
     if(arm=='X')shuffle(h.begin(),h.end()-1,noise);
     State z=cue(h,u.base.u);''')
Path('short.cpp').write_text(s)
