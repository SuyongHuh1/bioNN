from pathlib import Path
s=Path('../split/f.hpp').read_text()
def insert(key,rep):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,rep)
insert('struct Model{',Path('rule.inc').read_text()+'\nstruct Model{')
insert('if(teacher>=0){','''if(teacher>=0){
            steps++;
            if(policy>='D'){
                int competitor=teacher==0?1:0;
                for(int v=0;v<4;v++)if(v!=teacher&&x[v]>x[competitor])competitor=v;
                if(x[teacher]-x[competitor]<.75f)for(int d=0;d<48;d++){
                    float lag=route[d]?-past[d]:past[d];
                    float w=h[g].R[teacher][d]-h[g].R[competitor][d];
                    if(lag!=0&&w!=0)vote[d]+=(lag>0)==(w>0)?1:-1;
                }
            }''')
insert('float u=strength*base.u[48*a+d];','''float u=strength*base.u[48*a+d];
            if(teacher>=0&&policy=='C'){
                nU[d]+=u>.2f;nZ[d]+=z[d]>.2f;nBoth[d]+=(u>.2f&&z[d]>.2f);
            }''')
insert('if(i%10==0)sleepLocal();','if(i%10==0){sleepLocal();updateRoles(m.h[p.g]);}')
insert('if(e%10==0)b.sleepLocal();','if(e%10==0){b.sleepLocal();updateRoles(b.m.h[0]);snapshot();}')
insert('void num(NetRun b','void num(NetRun&b')
f=Path('../split/f.cpp').read_text()
s+='\n}\nvoid testN(NetRun&b){vector<int> train,test;set<int> omit;\n'+s[s.index(' for(int i:{1,3,5,7'):s.index(' mt19937 r(seed+332)')].split(' if(kind<3)')[0]+' for(int i=0;i<128;i++)if(!omit.count(i))train.push_back(i);\n'+f[f.index(' auto pred='):f.index('void paths')]
Path('core.hpp').write_text(s)
