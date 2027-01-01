from pathlib import Path
s=Path('switch.cpp').read_text()
s=s[:s.index('    if(*argv')]+'''    auto source=b;
    paths(i,b);
    for(int mask=0;mask<16;mask++){
        auto h=b;
        if(mask&1)h.m.base.u=source.m.base.u;
        if(mask&2)h.m.base.W=source.m.base.W;
        if(mask&4)h.m.base.m=source.m.base.m;
        if(mask&8)h.m.h=source.m.h;
        testN(h);
    }
    cout<<'\\n';
 }
}
'''
Path('ablate.cpp').write_text(s)
