from pathlib import Path
import subprocess,concurrent.futures
s=Path('controls.hpp').read_text().replace('if(mode=="R19")tape[i].push_back(val[i]);','''if(mode=="RL"){
            float current=val[i];
            if(pos[i]++)val[i]=avg[i];
            avg[i]=current;
        }''').replace('if(mode=="RI")assert','if(mode=="RL")assert(abs(used-original)<=480); if(mode=="RI")assert')
Path('lag.hpp').write_text(s)
s=Path('build/r.hpp').read_text().replace('controls.hpp','lag.hpp')
Path('build/rl.hpp').write_text(s)
Path('lag.cpp').write_text(Path('main.cpp').read_text().replace('build/r.hpp','build/rl.hpp'))
subprocess.run('g++ -O3 -march=native -ffast-math -std=c++17 -DRBRANCH lag.cpp -o lag',shell=True,check=True)
jobs=[x.split()[:2] for x in open('Q.txt') if x.rstrip().endswith(' Q')]
assert len(jobs)==16
def go(j):
    return ' '.join(j)+' RL\n'+subprocess.check_output(['./lag',*j,'RL'],text=True)
with open('lag.txt','x') as f,concurrent.futures.ThreadPoolExecutor(6) as pool:
    for x in pool.map(go,jobs):print(x,end='',file=f,flush=True)
