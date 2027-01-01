from pathlib import Path
s=Path('f.cpp').read_text()
s=s[:s.index(' Options q{};')]+''' Options q{};
 float best=-1e30;
 for(int a=0;a<4;a++){
    State z{};int d=m.step(c+a,g,z);
    float s=margin(m.logitsSeen,d);
    m.step(c+d,g,z);s+=margin(m.logitsSeen,x);
    if(s>best){best=s;q[8]={a,d,z};}
 }
 return q;
}
'''+s[s.index('struct Stats'):]
s=s.replace('int k=0;k<12','int k=8;k<9')
Path('fast.cpp').write_text(s)
