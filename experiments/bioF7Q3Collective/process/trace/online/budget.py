# Exploratory. Reuse the original seeds, changing only the maximum number of slots.
from pathlib import Path
s=Path("run.cpp").read_text()
start=s.index('   for(int hard:')
end=s.index('  }else if(stage==2)',start)
s=s[:start]+'''   vector<Path> paths={p,{0,0,{A,B,D,A,D,C}}};
   for(int cap:{2,4,8,16}){
    Circuit m(seed,cap,48,'A',.003f,joint());vector<Record> log(2);
    m.train(paths,0,2,log);test(m,paths,2,6,log,1,1,3,true);
   }
'''+s[end:]
s=s.replace("array<int,12> cnt","array<int,16> cnt").replace("int shared[12]","int shared[16]")
Path("budget.cpp").write_text(s)
