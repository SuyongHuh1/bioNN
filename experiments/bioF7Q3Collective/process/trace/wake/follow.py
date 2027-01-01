from pathlib import Path
s=Path('wake.cpp').read_text().replace('DIM==48?"FBAPQT":"F"','"M"').replace('bool guard=mode==','bool guard=mode==\'M\'||mode==').replace('int loc[21];','int count[21]={};count[0]=3*4*int(train.size());int loc[21];').replace('if(guard&&conflict)','if(guard&&conflict&&count[id(p)]>=192)').replace('bank[slot].train(p);','bank[slot].train(p);count[id(p)]+=96;')
Path('mature.cpp').write_text(s)
