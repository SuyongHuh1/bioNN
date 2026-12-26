from collect import args,Path,subprocess,concurrent
s=Path('model.hpp').read_text().replace('inline bool exchangeE','inline char rule=85;inline float avgFactor=1;\ninline bool exchangeE')
assert s.count('w[q]*=1-PAY;')==1
s=s.replace('w[q]*=1-PAY;',"w[q]*=1-PAY*(rule=='A'?mult[i]:rule=='M'?avgFactor:1.f);")
Path('variant.hpp').write_text(s)
s=Path('study.cpp').read_text().replace('"model.hpp"','"variant.hpp"').replace('for(string tag:{"T","X","N"}){','''for(string tag:{"T","X"})for(char arm2:string("UAM")){
    rule=arm2;countAll=0;sumE=0;''').replace('if(tag!="T")probe(tag,0,Y,tag!="N");','').replace('if(r==5||r==40)probe(tag,r,Y,tag!="N");','''if(r==40){
        if(rule=='A')avgFactor=sumE/countAll;
        cout<<"rate,"<<tag<<rule<<","<<countAll<<","<<sumE/countAll<<","<<(rule=='A'?sumE/countAll:rule=='M'?avgFactor:1.)<<"\\n";
        probe(tag+rule,r,Y,true);
      }''')
Path('protect.cpp').write_text(s)
subprocess.run('g++ -std=c++17 -O3 -march=native -ffast-math protect.cpp -o protect',shell=True,check=True)
def go(i):
    dst=Path('jobs')/(str(i)+'P')
    if not dst.exists():
        z=subprocess.check_output(['./protect',str(i),'E']+args('E'),text=True)
        assert len(z.splitlines())==49
        dst.write_text(z)
    return ''.join(f'{i},'+r+'\n' for r in dst.read_text().splitlines())
with concurrent.futures.ThreadPoolExecutor(8) as pool:
    Path('protect.csv').write_text(''.join(pool.map(go,range(486000,486016))))
