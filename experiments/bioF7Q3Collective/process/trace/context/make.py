from pathlib import Path
s=Path('../wake/wake.cpp').read_text().replace('#include "start.inc"','#include "../wake/start.inc"').replace('for(int n:{21,18})','for(int n:{21})').replace('for(char mode:string(DIM==48?"FBAPQT":"F")){','for(int cap=1;cap<=4;cap++)for(int threshold:{2,4}){\n    if(cap==1&&threshold==4)continue;char mode=cap==1?\'F\':\'A\';')
s=s.replace("int cap=mode=='F'?1:mode=='T'?3:2;",'').replace('misses[1])>=2','misses[1])>=threshold').replace('<<mode<<DIM','<<cap<<threshold')
Path('grow.cpp').write_text(s)
s=Path('../wake/start.inc').read_text()
Path('base.inc').write_text(s.split('int main(')[0])
Path('number.inc').write_text(s[s.index('  mt19937 r(seed+332)'):s.index('  int before=')])
