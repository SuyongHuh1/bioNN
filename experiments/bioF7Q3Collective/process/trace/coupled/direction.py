"""Factor out the registered apparatus verbatim and patch only the specified probes in BUILD."""
import sys
from pathlib import Path
b=Path(sys.argv[1]).resolve()
src=Path('link.hpp').read_text()+'\n'+Path('couple.cpp').read_text().split('\n',1)[1]
def change(a,c):
    global src
    assert src.count(a)==1,a
    src=src.replace(a,c)
change('#pragma once','')
change('Invert,Wide};','Invert,Wide,Dir,Bare,Stale,Neg,Write};')
change('"invert","wide"','"invert","wide","dir","bare","stale","neg","write"')
change('double absWrite=0;', '''double absWrite=0;
    int totals[4]{},above[4]{};
    float raw=0,filtered=0;''')
change('Mark r[4];','''Mark r[4];
    // Spare state for stale control and a disconnected one-hot reference.
    bool previous[4]{},terminal[4][4]{},traceBit[4][4]{};''')
change('if(kind!=Erase&&L<7)', '''assert(changed==!terminal[p][y]);
        if(kind!=Erase&&L<7)''')
change('if(kind!=Tag&&!gate)continue;', '''if(L>=3&&m.span>=3&&kind==PulseGate){
                int c=changed*2+m.bit;
                log.totals[c]++;log.above[c]+=gate;
                float raw=score(L,changed,m.span,m.bit);
                log.raw+=raw;log.filtered+=gate*raw;
            }
            if(kind>=Dir){
                if(m.span<3)continue;
                assert(terminal[q][last[q]]&&traceBit[q][last[q]]==m.bit);
                bool allowed=kind==Bare||(kind==Stale?previous[p]:gate);
                float inc=2*(kind==Write||changed)*allowed*(2*(m.bit^(kind==Neg))-1-1.f/16);
                // Cross-check the compressed representation against an
                // explicit register at every individual private terminal.
                float explicitInc=0;
                for(int v=0;v<4;v++)if(terminal[q][v])
                    explicitInc+=2*(kind==Write||!terminal[p][y])*allowed*(2*(traceBit[q][v]^(kind==Neg))-1-1.f/16);
                assert(explicitInc==inc);
                w[edge(p,q)]+=inc;
                log.updates+=inc!=0;
                continue;
            }
            if(kind!=Tag&&!gate)continue;''')
change('r[p]={0,L,changed};','''for(int v=0;v<4;v++){
            terminal[p][v]=(v==y);
            traceBit[p][v]=terminal[p][v]&&changed;
        }
        if(kind==Stale)previous[p]=gate;
        r[p]={0,L,changed};''')
change("cout<<','<<hist.absWrite", """for(auto v:hist.totals)cout<<','<<v;
    for(auto v:hist.above)cout<<','<<v;
    cout<<','<<hist.raw<<','<<hist.filtered<<','<<hist.absWrite""")
change('bool focus=mix==noBB&&t.L==0;', 'assert(mix==noBB&&t.L==0);')
change('if(given&&!focus)continue;','if(given)continue;')
change('if(focus&&(', 'if((')
change('for(Kind k:{Erase,Adjacent,Invert,Wide})measure(t,mix,c.name,e,r,in,ctrl,k,false,false);','')
assert src.count('{Base,PulseGate,Tag}')==2
src=src.replace('{Base,PulseGate,Tag}','{Base,PulseGate,Tag,Dir,Bare,Stale,Neg,Write}')
change('for(int d:{0,1})','for(int d:{0})')
change('for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})','for(auto mix:{audit::noBB})')
(b/'direction.cpp').write_text(src)
