from pathlib import Path
def source(n): return Path('../times/'+n).read_text()
s=source('model.hpp')
s=s[:s.index('    using State')]+'''    using State=array<float,48>;
    array<bool,48> dead{};
    float eta,prob;
    mt19937 rng;
    Model(Analog &m,char type,int seed,float e,float p):base(m),
        eta(type=='B'||type=='D'?e:0),prob(type=='C'||type=='D'?p:0),rng(seed+31337){}
    int train(int a,int g,State &z,int target,bool first){
        if(!first && prob && uniform_real_distribution<float>(0,1)(rng)<prob)
            a=4*(a/4)+(a+uniform_int_distribution<int>(1,3)(rng))%4;
        return step(a,g,z,target);
    }
'''+s[s.index('    void removeRC'):]
s=s.replace('dual?96:48','48').replace('Vec f{};', 'Vec f{},past=z;')
s=s[:s.index('            f[d]=')]+'''            f[d]=u+z[d];
            z[d]=dead[d]?0:.5f*z[d]+u;
'''+s[s.index('        }\n        for(int v=0;v<4;v++)x'):]
s=s.replace('            int o=teacher','''            if(eta){
                for(auto &row:h[g].R)for(float &w:row)w*=.999f;
                if(out==teacher)for(int d=0;d<48;d++)h[g].R[out][d]+=eta*past[d];
            }
            int o=teacher''')
Path('model.hpp').write_text(s)
s=source('paths.cpp').replace('permanent','permanent,two').replace('string("ABCDEM")','string(argv[3])').replace('m(base,t,seed)','m(base,t,seed,atof(argv[4]),atof(argv[5]))').replace('m.step(target(j),6,z,target(j+1))','m.train(target(j),6,z,target(j+1),!j)').replace('if(!loss&&mask)','if(argc>6&&loss)continue; if(!loss&&mask)').replace('sw=0,perm=0','sw=0,perm=0,two=0')
s=s.replace('tail+=ok;', '''if(!kind){
                        State u=before[at];bool pass=true;
                        int c=target(at+shift);
                        for(int j=at;j<12;j++){
                            if(j==at+1)c=target(j+shift);
                            c=d.step(c,6,u);
                            if(j>=9)pass&=c==target(j+1+shift);
                        }
                        two+=pass;
                    }
                    tail+=ok;''').replace("<<perm<<","<<perm<<','<<two<<")
Path('paths.cpp').write_text(s)
s=source('mix.cpp').replace('ABCDEM','ABCD').replace('m(b,mode,seed)','m(b,mode,seed,atof(argv[3]),atof(argv[4]))').replace('State z{};for(int i:w.events)m.step(i/7,i%7,z,w.T[i]);','State z{};int j=0;for(int i:w.events)m.train(i/7,i%7,z,w.T[i],j++==0);')
Path('mix.cpp').write_text(s)
