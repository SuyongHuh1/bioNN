from pathlib import Path
import subprocess
src=Path('probe.cpp').read_text().split('int main(int argc')[0]+Path('paths.cpp').read_text().split('#include "model.hpp"')[1]
Path('extend.cpp').write_text(src)
subprocess.run(['g++','-O3','-std=c++17','extend.cpp','-o','extend'],check=True)
with open('extend.csv','w') as f:subprocess.run(['./extend','17501','18000','AH','.0005','.05'],stdout=f,check=True)
exec(Path('stats.py').read_text().replace("'paths.csv'","'extend.csv'").replace("'paths.txt'","'extend.txt'").replace("'delta.txt'","'extenddelta.txt'").replace('==228','==114'))
import csv
with open('follow.csv') as f:
    ref={(r['seed'],r['kind'],r['mode'],r['loss']):(r['run12'],r['pair']) for r in csv.DictReader(f) if r['mode']!='B'}
with open('extend.csv') as f:
    x={(r['seed'],r['kind'],r['mode'],r['loss']):(r['normal'],r['pair']) for r in csv.DictReader(f) if r['loss']=='0' or (r['loss']=='50' and r['mask']=='1')}
assert ref==x and len(x)==6000
