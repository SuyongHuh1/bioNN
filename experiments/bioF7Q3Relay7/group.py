from pathlib import Path
import subprocess,concurrent.futures
s=Path('controls.hpp').read_text()
a=s.index('    if(mode=="RI"&&')
b=s.index('    for(int i:f){',a)
s=s[:a]+'''    if(mode=="RG"){
        array<vector<int>,10> groups;
        for(int i:f)groups[i/48].push_back(i);
        for(auto &ids:groups)if(ids.size()>1){
            multi+=ids.size();
            double z=0;
            for(int i:ids)z+=val[i];
            shuffle(ids.begin(),ids.end(),shuffler);
            float x=val[ids.front()];
            for(size_t k=1;k<ids.size();k++)val[ids[k-1]]=val[ids[k]];
            val[ids.back()]=x;
            for(int i:ids)z-=val[i];
            assert(abs(z)<1e-9);
        }
    }
'''+s[b:]
Path('group.hpp').write_text(s.replace('if(f.size()>1)multi+=f.size();',''))
Path('build/group.hpp').write_text(Path('build/r.hpp').read_text().replace('controls.hpp','group.hpp'))
Path('group.cpp').write_text(Path('main.cpp').read_text().replace('build/r.hpp','build/group.hpp'))
subprocess.run('g++ -O3 -march=native -ffast-math -std=c++17 -DRBRANCH group.cpp -o group',shell=True,check=True)
jobs=[x.split()[:2] for x in open('Q.txt') if x.rstrip().endswith(' Q')]
assert len(jobs)==16
def go(j):
    return ' '.join(j)+' RG\n'+subprocess.check_output(['./group',*j,'RG'],text=True)
with open('group.txt','x') as f,concurrent.futures.ThreadPoolExecutor(8) as pool:
    for x in pool.map(go,jobs):print(x,end='',file=f,flush=True)
