# Post hoc. Recover actual context coverage using the original C++ shuffles.
from pathlib import Path
import subprocess,csv,statistics
s=Path('../bioF7S3/run.cpp').read_text()
s='#include <bits/stdc++.h>\nusing namespace std;int main(){ for(int seed=486000;seed<486016;seed++){\n'+s[s.index(' mt19937 q('):s.index(' vector<Ep> W')]+'''
set<pair<int,int>> pairs;for(int i=0;i<8;i++)pairs.insert({ga[i],pb[i]});
cout<<seed<<" "<<pairs.size()<<"\\n";}}
'''
Path('coverage.cpp').write_text(s)
subprocess.run('g++ -std=c++17 coverage.cpp -o coverage',shell=True,check=True)
c={int(i):int(n) for i,n in [z.split() for z in subprocess.check_output(['./coverage'],text=True).splitlines()]}
print('g,B counts',sorted(c.items()))
for a in ['E','R']:
    rows=list(csv.reader(open('raw.csv')))
    for v in sorted(set(c.values())):
        ids=[i for i in c if c[i]==v]
        print(a,v,len(ids),'W0 W5 W40 T and W40 X')
        for b,r in [('T','0'),('T','5'),('T','40'),('X','40')]:
            z=[100*int(x[7])/int(x[6]) for x in rows if int(x[0]) in ids and x[1:6]==[a,b,r,'W','0']]
            print(b,r,round(statistics.mean(z),3))
