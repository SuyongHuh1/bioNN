from pathlib import Path
exec(Path('../bioF7Q3Relay4/prepare.py').read_text())
src=Path('../bioF7Q3Relay4/run.cpp').read_text().split('int main')[0]
old='for(int t=0;t<length;t++)c.step(s,signal(w[id],t,gap,true),true,fired);'
assert src.count(old)==1
Path('learn.hpp').write_text(src.replace(old,'''if(r==100&&id==ids[0])start=ad(s);
            for(int t=0;t<length;t++){
                c.step(s,signal(w[id],t,gap,true),true,fired);
                if(r>=100){
                    ticks++;
                    for(int i:fired)if(i>=384&&i<480){sp++;if(t>=27&&t<30)teach++;}
                }
            }'''))
