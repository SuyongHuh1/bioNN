from pathlib import Path
s=Path('stream.cpp').read_text()
s=s.replace('Bits trained','int context=-1,symbol=-1; Bits trained').replace('begin();\n    for(int j=0;j<96','begin();context=p.c;symbol=p.g;\n    for(int j=0;j<96').replace('int g=order[s];','int g=order[s];b.symbol=g;')
s=s.replace("if(mode=='D'", """if(mode=='O'&&k==2&&(i%7!=symbol||(context>=0&&i/28!=context)))continue;
        if(mode=='D'""")
s=s.replace('shuffle(live.begin(),live.end(),r);','''shuffle(live.begin(),live.end(),r);
        stable_partition(live.begin(),live.end(),[&](int i){return !startFree[offset[k]+i];});''')
s=s.replace('b.trainPath(p);int mask=', '''b.trainPath(p);
            if(mode=='X'){
                for(int k=0;k<4;k++)for(int j=0;j<N[k];j++){
                    int id=offset[k]+j;
                    if(p.in(k,j)&&b.startFree[id]&&b.size(k,j)>0){
                        b.erase(k,j);b.trained[id]=0;b.freeSlot[id]=1;b.deleted++;
                    }
                }
            }
            int mask=''')
Path('extra.cpp').write_text(s)
