from pathlib import Path
s=Path('core.hpp').read_text().replace('9,11,13,15','1,3,5,7,9,11,13,15').replace('12:112','12:96')
Path('f.hpp').write_text(s)
t=Path('test.cpp').read_text().replace('core.hpp','f.hpp').replace('9,11,13,15','1,3,5,7,9,11,13,15')
t=t.replace('num(b,i,0);','''if(atoi(argv[1])==-3){
        setMode(-2);mt19937 r(i+827);shuffle(route,route+48,r);
    }''').replace("<<i<<','<<mode","<<i<<','<<atoi(argv[1])")
t=t.replace("cout<<','<<ev<<','<<carry", """int full=0;for(int x=0;x<128;x++)full+=pred(x)==2*x;
 cout<<','<<full<<','<<ev<<','<<carry""")
Path('f.cpp').write_text(t)
