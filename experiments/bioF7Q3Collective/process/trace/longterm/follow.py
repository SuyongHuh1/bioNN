from pathlib import Path
s=Path('main.cpp').read_text()
base=Path('../forget/forget.cpp').read_text()
h=Path('../competition/model.hpp').read_text()
h=h.replace('struct Model{','int partitionId[48];char gate;\nstruct Model{')
h=h.replace('f[d]=u+z[d];','''bool use=gate=='O'||partitionId[d]==(gate=='S'?0:a/4);
            f[d]=use?u+z[d]:0;
            if(!use)past[d]=0;''')
s=s.replace('#include "../forget/forget.cpp"',base.replace('#include "../competition/model.hpp"',h))
s=s.replace('if(u+past[d]>.2f)hit', "if((gate=='O'||partitionId[d]==(gate=='S'?0:a/4))&&u+past[d]>.2f)hit")
s=s.replace('    for(char mode:modes){\n        NetRun b(t,mode,cut);int acquired=0;', '''    int ids[48];iota(ids,ids+48,0);shuffle(ids,ids+48,rng);
    for(int d=0;d<48;d++)partitionId[ids[d]]=d/16;
    for(char mode:modes){
        gate=mode;
        NetRun b(t,'O',cut);int acquired=0,prev=0;
        int cases=0,fix[5]={},newOK=0,newAfter=0,hint=0,other=0;''')
s=s.replace('auto &p=tasks[i];b.trainPath(p);','auto &p=tasks[i];auto before=b;b.trainPath(p);')
s=s.replace('            bool hit=mask>>i;', '''            if(mode=='O')for(int j=0;j<i;j++)if(tasks[j].g==p.g&&((prev>>j)&1)&&!((mask>>j)&1)){
                auto &old=tasks[j];cases++;
                newOK+=mask>>i;
                for(int k=0;k<5;k++){
                    auto d=b;
                    if(k==0)d.m.base.u=before.m.base.u;
                    if(k==1||k==4)d.m.base.W=before.m.base.W;
                    if(k==2)d.m.base.m=before.m.base.m;
                    if(k==3||k==4)d.m.h=before.m.h;
                    fix[k]+=d.walk(old,0,120);
                    if(k==3)newAfter+=d.walk(p,0,120);
                }
                for(int off=0;off<4;off++){
                    State z{};b.m.step(old.a(0),old.g,z);
                    int v=(old.at(1)+off)%4;bool pass=true;
                    for(int l=1;l<120;l++){
                        v=b.m.step(4*old.c+v,old.g,z);
                        if(v!=old.at(l+1)){pass=false;break;}
                    }
                    if(off)other+=pass;else hint+=pass;
                }
            }
            prev=mask;
            if(i==20&&mode=='O'){
                cerr<<seed<<','<<cases;
                for(int v:fix)cerr<<','<<v;
                cerr<<','<<newOK<<','<<newAfter<<','<<hint<<','<<other<<'\\n';
            }
            bool hit=mask>>i;''')
Path('follow.cpp').write_text(s)
