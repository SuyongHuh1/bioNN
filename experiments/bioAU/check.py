from pathlib import Path
s=Path('follow.cpp').read_text().replace('2800;seed<2880','2900;seed<2980').replace('2700;seed<2780','2900;seed<2980')
s=s.replace('int d=atoi(argv[1]),N=d*12;', 'int d=atoi(argv[1]),N=d*12;bool split=atoi(argv[2]);')
s=s.replace('for(string mode:{"own","mask","clamp","shrink","joint","corr","corrslow","corrmask","corrclamp"}){','''B oldmask=tr,newmask=tr;int size=128;
 if(split){size=64;for(int i=0;i<64;i++){oldmask.reset(keys[i+64]);newmask.reset(keys[i]);}}
 for(string mode:{"own","sum","gate","mis","corr","corrgate","corrsum","corrmis","jointgate"}){''')
s=s.replace('double basic=target-(y&tr).count()/128.;','''double basic=(int((y0&oldmask).count())-int((y&newmask).count()))/double(size);
 double penalty=0;
 if(mode!="own"&&mode!="corr"){
 int id=mode.find("mis")!=string::npos?(i+N/2)%N:i;
 for(int z=0;z<8;z++){
 int j=n.src[id][z];double shift=(int((ref[id/12][j]&oldmask).count())-int((history[id/12][j]&newmask).count()))/double(size);
 penalty+=mode.find("sum")!=string::npos?shift:abs(shift);
 }
 penalty=abs(penalty);
 }''')
s=s.replace('mode=="joint"','mode=="jointgate"').replace('x0&y0&tr','x0&y0&oldmask').replace('x&y&tr','x&y&newmask').replace('(x^y)&tr','(x^y)&newmask').replace('(x0^y0)&tr','(x0^y0)&oldmask').replace('/128.;\n else delta','/double(size);\n else delta').replace('/128.;\n }\n if(u(g)<p*abs(delta)','/double(size);\n }\n if(u(g)<p*max(0.,abs(delta)-penalty)')
assert 'abs(delta)-penalty' in s
Path('check.cpp').write_text(s)
