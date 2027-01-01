import csv,subprocess
from pathlib import Path
def read(cmd):return list(csv.reader(subprocess.check_output(cmd,text=True).splitlines()))[1:]
ref=read(['../rules/extend','18001','18010','H','.0005','0'])
rows=[r[:-3] for r in list(csv.reader(open('paths.csv')))[1:] if r[2]=='H' and int(r[0])<=18010]
assert rows==ref and len(rows)==570
s=Path('../rules/mix.cpp').read_text().replace('string("ABCD")','string(argv[5])')
Path('direct.cpp').write_text(s)
subprocess.run(['g++','-O3','-std=c++17','direct.cpp','-o','direct'],check=True)
for line in open('config'):
    t,g,p=line.split()
    ref=read(['./direct','18001','18003',g,p,t])
    rows=[r for r in list(csv.reader(open('mix.csv')))[1:] if r[1]==t and int(r[0])<=18003]
    assert ref==rows and len(ref)==63
print('570 H and 252 uncached mixture rows matched')
