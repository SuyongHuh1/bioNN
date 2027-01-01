from pathlib import Path
import subprocess
for tag in ['gain','center']:
    s=Path('model.hpp').read_text()
    if tag=='gain':
        s=s.replace('f[d]=u+(dual?.5f*(z[d]+z[d+48]):z[d]);','f[d]=u+(dual?.5f*(z[d]+.25f*z[d+48]):2*(1-lambda[d])*z[d]);')
    else:
        s=s.replace('shuffle(lambda.begin()',"""if(type!='A')for(float &v:lambda)v-=.1875f;
        shuffle(lambda.begin()""").replace('.875f*z[d+48]', '.6875f*z[d+48]')
    src=Path('paths.cpp').read_text().replace('#include "model.hpp"',s).replace('if(!loss&&mask)continue;', 'if(loss||mask)continue;')
    Path('aux.cpp').write_text(src)
    subprocess.run(['g++','-O3','-std=c++17','aux.cpp','-o','aux'],check=True)
    with open(tag+'.csv','w') as f:subprocess.run(['./aux','16501','17000'],stdout=f,check=True)
    exec(Path('stats.py').read_text().split('assert len(data)')[0].replace("'paths.csv'",repr(tag+'.csv')).replace("'paths.txt'",repr(tag+'.txt')).replace("'delta.txt'",repr(tag+'delta.txt')))
