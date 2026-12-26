from pathlib import Path
from statistics import mean
import subprocess
s=Path('run.cpp').read_text().replace('fixed:{0,1}','fixed:{0,1}').replace('if(fixed)for','if(false)for').replace('c.step(u,signal(ep,t,18,false),false,f);','c.step(u,signal(ep,t,18,fixed),false,f);').replace('(fixed?ad(s):ad(u))','ad(u)')
assert s.count('signal(ep,t,18,fixed)')==1
beg=s.index('    for(int r=0;r<5;r++)')
end=s.index('    for(int fixed:')
probe=s[beg:end].replace('k<12','k<1').replace('State u=s;','State u=s;copy_n(snapshot.begin()+384,96,u.adapt.begin()+384);')
probe=probe[:probe.index('            cout<<"T')]+'            result+=ans;\n        }\n    }\n'
s=s[:beg]+s[end:]
s=s[:s.index('            cout<<"L')]+'''            auto snapshot=u.adapt;string result;gen.seed(seed+991);
            {
'''+probe+'''
            }
            cout<<"L "<<seed<<" "<<fixed<<" "<<block<<" "<<setprecision(10)<<ad(u)<<" "<<result<<"\\n";
        }
    }
}catch(Burst&){return 2;}
'''
Path('follow.cpp').write_text(s)
subprocess.run('g++ -O3 -march=native -ffast-math -std=c++17 follow.cpp -o follow',shell=True,check=True)
exec(Path('collect.py').read_text().replace('./run','./follow').replace('raw.txt','follow.txt'))
lines=[x.split() for x in open('follow.txt') if x.startswith('L')]
assert len(lines)==384
print('show round adapt hit wrong silent tie S')
for show in '01':
    for k in range(4):
        z=[(float(d),*[a.count(c)*1.25 for c in '10st']) for _,i,b,r,d,a in lines if b==show and int(r)==k]
        assert len(z)==48
        v=list(map(mean,zip(*z)))
        print(show,(k+1)*10,*[round(x,4) for x in v+[v[1]-v[2]]])
