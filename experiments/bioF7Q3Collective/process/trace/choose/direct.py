from pathlib import Path
s=Path('test.cpp').read_text()
s=s[:s.index('        State z{},r=')]+'''        State z{};
        int a=x;
        for(int l=1;l<=120;l++){
            x=m.step(c+x,g,z);
            if(x!=p.at(j+l))break;
        }
'''.replace('        State z{};\n        int a=x;', '''        auto trial=[&](State z,int steps){
            float gap=1e30;int a=x;
            for(int l=0;l<steps;l++){
                a=m.step(c+a,g,z);gap=min(gap,margin(m.logitsSeen,a));
            }
            return gap;
        };
        for(int rule:{0,1,2}){
            State z{};
            bool use=false;
            if(rule==0){
                if(trial(z,1)<.5f){z=infer(m,c,g,x)[8].z;use=true;}
            }else if(rule==2){
                int vote=0;
                State empty{};
                int current=m.step(c+x,g,empty);
                int base=m.base.ask(c+x,g);
                static const int sign[3][4]={{1,1,-1,-1},{1,-1,1,-1},{1,-1,-1,1}};
                for(int block=0;block<6;block++){
                    Scores v=m.h[g].b;v[base]+=1;
                    for(int l=0;l<4;l++){
                        v[l]/=6;
                        for(int t=8*block;t<8*block+8;t++)
                            v[l]+=m.base.u[48*(c+x)+t]*sign[p.c][t%4]*m.h[g].R[l][t];
                    }
                    vote+=max_element(v.begin(),v.end())-v.begin()==current&&count(v.begin(),v.end(),v[current])==1;
                }
                if(vote<=3){use=true;z=infer(m,c,g,x)[8].z;}
            }else{
                auto r=infer(m,c,g,x)[8].z;
                if(trial(r,3)-trial(z,3)>.1f){use=true;z=r;}
            }
            int x0=x,len=0;''').replace('if(x!=p.at(j+l))break;', 'if(x!=p.at(j+l))break;len++;')+'''        cout<<seed<<','<<role<<','<<shape<<','<<i<<','<<j<<','<<rule<<','<<use<<','<<len<<'\\n';
        x=x0;
        }
    }
 }
}
'''+s[s.index('int main('):]
Path('direct.cpp').write_text(s)
