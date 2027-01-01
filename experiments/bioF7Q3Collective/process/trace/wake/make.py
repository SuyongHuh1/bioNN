from pathlib import Path
s=Path('../capacity/run.cpp').read_text().split('  for(int n:{21,18})')[0]
s=s.replace('#include "scaled.hpp"','#include "../capacity/scaled.hpp"')
s=s.replace('float cut[4];','float cut[4],high[4];')
s=s.replace('assert(q==50);','assert(q==50);cin>>q>>high[0]>>high[1]>>high[2]>>high[3];assert(q==75);')
Path('start.inc').write_text(s)
