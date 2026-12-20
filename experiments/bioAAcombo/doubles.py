from pathlib import Path
s=Path('graph.cpp').read_text().replace('paths.csv','double.csv').replace('level,one,two','level').replace('m<5','m<3').replace('for(int j=0;j<16;j++){\n int a=b^(1<<j);','for(int j=0;j<16;j++)for(int k=-1;k<j;k++){\n int a=b^(1<<j)^(k<0?0:1<<k);')
Path('double.cpp').write_text(s)
