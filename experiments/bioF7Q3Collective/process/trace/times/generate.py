from pathlib import Path
s=Path('../trace.cpp').read_text()
s=s[:s.index('using Path4')]+s[s.index('Knob settings'):s.index('#ifndef LIB')]
s=s.replace('#include "world.hpp"','#include "../world.hpp"')
s=s[:s.index('    int mode;')]+'''
    using State=array<float,96>;
    Vec lambda{};
    bool dual;
    array<bool,96> dead{};
    Model(Analog &m,char type,int seed):base(m),dual(type=='B'){
        mt19937 r(seed+70001);
        for(int i=0;i<48;i++){
            lambda[i]=type=='C'?(i<24?.5f:.875f):type=='D'?.5f+.125f*(i/12):
                type=='E'?uniform_real_distribution<float>(.5f,.875f)(r):type=='M'?.6875f:.5f;
        }
        shuffle(lambda.begin(),lambda.end(),r);
    }
    void removeRC(int seed,int loss){
        vector<int> ids(dual?96:48);
        iota(ids.begin(),ids.end(),0);
        mt19937 r(seed+200000);
        shuffle(ids.begin(),ids.end(),r);
        for(int i=0;i<lround(loss*ids.size()/100.);i++)dead[ids[i]]=true;
    }
    int step(int a,int g,State &z,int teacher=-1){
        int y=base.ask(a,g);
        Scores x=h[g].b;x[y]+=1;
        Vec f{};
        for(int d=0;d<48;d++){
            float u=base.u[48*a+d];
            f[d]=u+(dual?.5f*(z[d]+z[d+48]):z[d]);
            z[d]=dead[d]?0:lambda[d]*z[d]+u;
            if(dual)z[d+48]=dead[d+48]?0:.875f*z[d+48]+u;
        }
'''+s[s.index('        for(int v=0;v<4;v++)x[v]+=inner_product'):]
s=s.replace('int loss,bool weak){','int loss,int weak){if(weak==2){removeRC(seed,loss);return;}')
s=s[:s.index('        auto w=')]+s[s.index('        remove(7*196'):]
Path('model.hpp').write_text(s+'\nusing State=Model::State;\n')
m=Path('../multi.cpp').read_text().replace('#include "trace.cpp"','#include "model.hpp"').replace('int main()','int main(int argc,char**argv)').replace('seed=16001;seed<=16500','seed=atoi(argv[1]);seed<=atoi(argv[2])').replace('int mode:{0,1,2}','char mode:string("ABCDEM")').replace('m(b,mode,.5f,1)','m(b,mode,seed)').replace('Vec z','State z').replace('weak:{0,1}','weak:{0,1,2}')
# Cache only when every R and bias is zero, so z cannot affect any decision.
m=m.replace('            int ev=', '''            bool idle=true;
            for(auto &head:d.h)for(int k=0;k<4;k++){
                if(head.b[k])idle=false;
                for(float v:head.R[k])if(v)idle=false;
            }
            int table[84];
            for(int i=0;i<84;i++)table[i]=d.base.ask(i/7,i%7);
            int ev=''').replace('s=d.step(4*c+s,g%6,z);','s=idle?table[idx(c,s,g%6)]:d.step(4*c+s,g%6,z);')
Path('mix.cpp').write_text(m)
