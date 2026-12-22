from pathlib import Path
src=Path('../bioF7D6/run.cpp').read_text()
def insert(old,new):
 global src
 assert src.count(old)==1
 src=src.replace(old,old+'\n'+new)
insert('bool dev=argc>3;', ' ofstream logdata(string(argv[1])+".trace");assert(logdata);')
insert('bitset<4096> edits[4];','''    logdata<<"K,"<<key<<'\\n';''')
insert('a[h]|=sig;', '''       if(stage==0||stage==256){
        logdata<<"F,"<<stage<<','<<h<<','<<row<<',';
        for(int i=0;i<512;i++){
          int code=0;for(int t=0;t<8;t++)code+=int(sig[t*512+i])<<t;
          logdata<<hex<<setw(2)<<setfill('0')<<code<<dec;
        }
        logdata<<'\\n';
       }
       ''')
insert('for(int q:changed)edits[2*p+(step>=64)].set(q);','''      if(!changed.empty()){
       logdata<<"W,"<<p<<','<<step;
       for(int q:changed)logdata<<','<<q;
       logdata<<'\\n';
      }''')
src=src.replace('#include "case.inc"','#include "../bioF7D6/case.inc"')
Path('run.cpp').write_text(src)
