from pathlib import Path
import subprocess,concurrent.futures,statistics as st
s=Path('../bioF7S1/model.hpp').read_text()
assert s.count(':1;s.pr[i]=0;')==1
s='double total=0,num=0;float factor=1;\n'+s.replace(':1;s.pr[i]=0;',':factor;total+=er;num++;s.pr[i]=0;')
Path('supp.hpp').write_text(s)
s=Path('run.cpp').read_text().replace('../bioF7S1/model.hpp','supp.hpp').replace('if(arm=="R0")','if(arm=="RH")P["HR"]=.02848; if(arm=="RC")factor=stof(argv[4]);if(arm=="RC")').replace('for(int gap:{100,60,250})','cout<<setprecision(12)<<total/num<<endl;for(int gap:{100})')
Path('supp.cpp').write_text(s)
subprocess.run('g++ -O3 -march=native -ffast-math -std=c++17 -DRBRANCH supp.cpp -o supp',shell=True,check=True)
def go(j):
    i,t=j
    def sim(k,a='1'):return subprocess.check_output(['./supp',i,t,k,a],text=True)
    x=sim('R19')
    return ''.join(i+' '+k+' '+z for k,z in [('R19',x),('RC',sim('RC',x.splitlines()[0])),('RH',sim('RH'))])
jobs=[x.split()[:2] for x in open('raw.txt') if x.rstrip().endswith(' R19')]
assert len(jobs)==16
with open('supp.txt','x') as f,concurrent.futures.ThreadPoolExecutor(8) as pool:
    for z in pool.map(go,jobs):print(z,file=f,end='',flush=True)
