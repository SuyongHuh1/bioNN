from pathlib import Path
s=Path('core.hpp').read_text()
s=s.replace(' vector<float*> v;', ''' static vector<B> saved;
 saved.push_back(b);
 if(tagArm<2)return;
 auto active=[&](B &b){
 vector<float*> v;''')
s=s[:s.index(' int n=0;\n for(int loss')]+''' return v;
 };
 size_t keep=99999;
 for(auto &h:saved)keep=min(keep,active(h).size()/2);
 for(tagArm=0;tagArm<3;tagArm++){
    b=saved[tagArm];auto v=active(b);
    for(size_t n=0;n<v.size()-keep;n++)*v[n]=0;
    score(50,keep);
 }
 tagArm=2;saved.clear();
}
'''+s[s.index('int mode; //'):]
Path('f.hpp').write_text(s)
t=Path('test.cpp').read_text().replace('core.hpp','f.hpp')
t=t.replace('cue<3','cue<15').replace('if(cue){','''if(cue>=3){
                    int a=(cue-3)/3,d=(cue-3)%3;d+=d>=a;
                    b.m.step(4*p.c+a,p.g,z);b.m.step(4*p.c+d,p.g,z);
                }else if(cue){''')
t=t.replace("<<init<<','<<mid<<','<<done", " <<done")
t=t.replace('if(m>-10)num(b,i,3);\n    paths(i,b,m);','''if(m==-2){
        for(tagArm=0;tagArm<3;tagArm++){num(b,i,3);paths(i,b,m);}
    }else paths(i,b,m);''')
Path('f.cpp').write_text(t)
