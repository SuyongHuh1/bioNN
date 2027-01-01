from pathlib import Path
s=Path('../allocation/test.cpp').read_text().split('void paths(')[0]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
patch('char gate;', '''char gate;
int mode; // 0 sum, -1 partition, -2 signed, positive dual
int route[48];
void setMode(int v){
 mode=v;
 for(int d=0;d<48;d++)route[d]=((d/4+d%4)%2);
 for(int n=0;n<v;n++){
    int d=4*(n%12)+(n/12+n%12)%4;
    route[d]=2;
 }
}
float readX(int d,float u,float z){
 if(mode>0&&route[d]==2)return u;
 if(mode==-1)return route[d]?z:u;
 if(mode==-2&&route[d])return u-z;
 return u+z;
}
float historyX(int d,float z){
 if(mode>0&&route[d]==2)return 0;
 if(mode==-1&&!route[d])return 0;
 if(mode==-2&&route[d])return -z;
 return z;
}''')
patch('array<Head,7> h{};', 'array<Head,7> h{},extra{};')
patch('Vec f{},past=z;', 'Vec f{},past=z,ex{};float energy=0;')
patch('f[d]=scale*(u+z[d]);past[d]*=scale;', '''f[d]=scale*readX(d,u,z[d]);past[d]=scale*historyX(d,z[d]);
            if(route[d]==2){ex[d]=scale*z[d];energy+=ex[d]*ex[d];}''')
patch('if(teacher<0 && rule', '''if(mode>0)for(int v=0;v<4;v++)x[v]+=inner_product(ex.begin(),ex.end(),extra[g].R[v].begin(),0.f);
        if(teacher<0 && rule''')
patch('int o=teacher?0:1;', '''if(mode>0&&out==teacher)for(int d=0;d<48;d++)extra[g].R[out][d]+=.0005f*ex[d];
            int o=teacher?0:1;''')
patch('float rate=.1f/(1+inner_product(f.begin(),f.end(),f.begin(),0.f));','float rate=.1f/(1+inner_product(f.begin(),f.end(),f.begin(),0.f)+energy);')
patch('h[g].b[v]+=eta;', '''h[g].b[v]+=eta;
                    if(mode>0)for(int d=0;d<48;d++)extra[g].R[v][d]+=eta*ex[d];''')
patch('struct NetRun:Circuit{','struct NetRun:Circuit{\n bool touched[7][4][48]{};')
patch('\n        if(u+past[d]>.2f)hit(3,(4*g+v)*49+d);','''if(abs(readX(d,u,past[d]))>.2f)hit(3,(4*g+v)*49+d);
        if(route[d]==2 && past[d]>.2f)touched[g][v][d]=true;''')
patch('void sleepLocal(){','''void sleepLocal(){
    if(::mode>0)for(int g=0;g<7;g++)for(int v=0;v<4;v++)for(int d=0;d<48;d++)if(route[d]==2){
        float &w=m.extra[g].R[v][d];
        if(abs(w)<=cuts[3]*(touched[g][v][d]?.5f:1.f))w=0;
        touched[g][v][d]=false;
    }''')
src=Path('../abstractA/run.cpp').read_text()
s+='using P=array<int,4>;\n'
s+=src[src.index('int dig('):src.index(' probe(b,seed,kind')]
p=Path('../allocation/test.cpp').read_text().split('void paths(')[1]
Path('paths.inc').write_text(p[p.index('    mt19937 rng'):p.index('    vector<int> index')])
Path('core.hpp').write_text(s)
