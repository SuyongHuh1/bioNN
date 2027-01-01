from pathlib import Path
s=Path('../selfselect/trial.cpp').read_text()
def change(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
change('#include "common.inc"','#include "../selfselect/common.inc"\n#include "binding.hpp"')
change('#include "init.inc"','#include "../selfselect/init.inc"')
change('for(int order=0;order<3;order++)for(char mode:string("OWRFLV"))','for(int order=2;order<3;order++)for(char mode:string("RO"))')
change('Router rt;','Mark marks,sham;mt19937 perturb(seed+417);Router rt;')
change('for(int j=0;j<(path?12:4);j++){','''State tail=charge(trial.h),scr=tail;int seq[5]={};
      int span=path?5:4;
      if(slot==1){
       for(int j=0;j<span;j++)seq[j]=path?p.at(j):dig(trial.v,j);
       shuffle(seq,seq+span,perturb);
      }
      for(int j=0;j<(path?12:4);j++){''')
change('if(base)run.m.base.see(a,0,y);','''if(slot==1&&j<5){
        auto &u=banks[0].m.base.u;
        tail=advanceZ(tail,a,u);scr=advanceZ(scr,seq[j],u);
        marks.k[j].learn(tail);sham.k[j].learn(scr);
       }
       if(base)run.m.base.see(a,0,y);''')
change('string("RSZ")','string("025SI")')
change("if(arm=='S')shuffle(h.begin(),h.end()-1,noise);", """if(arm=='I')return int(writes[ispath][1]>writes[ispath][0]);
    if((arm=='S'?sham:marks).dist(charge(h),arm=='S'?5:arm-'0')<=.03f)return 1;""")
change('int x=p.at(0);z={};', '''auto warm=[&](int slot,int j){
     auto &u=banks[slot].m;
     State z=encode(pastPath(p,j),u.base.u);int x=p.at(j);
     for(int k=j;k<j+3;k++)if((x=u.step(x,0,z))!=p.at(k+1))return false;
     return true;
    };
    bool carry=warm(pb,2)&&warm(pc,5);
    int x=p.at(0);z={};''')
change("<<pc<<'\\n'", "<<pc<<','<<carry<<'\\n'")
Path('mixed.cpp').write_text(s)
