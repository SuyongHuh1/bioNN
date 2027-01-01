from pathlib import Path
import subprocess,csv,collections,math
s=Path('model.hpp').read_text().replace('float eta,prob;', 'float eta,prob; bool decay;').replace("eta(type=='B'||type=='D'?e:0),","eta(type=='B'||type=='D'||type=='H'?e:0),decay(type=='B'||type=='D'||type=='F'),").replace('if(eta){','if(eta||decay){').replace('for(auto &row:h[g].R)','if(decay)for(auto &row:h[g].R)')
src=Path('paths.cpp').read_text().split('        for(int mask:')[0].replace('#include "model.hpp"',s)
src=src[:src.index(' cout<<')]+''' cout<<"seed,kind,mode,run12,run120,all4,nonzero,peakCorrection,flips\\n";
'''+src[src.index(' for(int seed='):]
src+='''
        int ok12=0,ok120=0,nz=0,flips=0;
        float peak=0;
        for(auto &w:m.h[6].R)for(float v:w)nz+=v!=0;
        for(int start=0;start<n;start++){
            int a=p[start];State z{};bool pass=true;
            for(int j=0;j<120;j++){
                a=m.step(a,6,z);
                pass&=a==target(start+j+1);
                if(j==11&&pass)ok12++;
                if(j==11&&!start)cout<<seed<<','<<kind<<','<<t<<','<<pass;
                if(j==119&&!start)ok120=pass;
            }
        }
        if(!kind){
            State z{};
            for(int j=0;j<8;j++){
                if(j>=4)for(int off=1;off<4;off++){
                    int a=(target(j)+off)%4,y=base.ask(a,6);
                    State copy=z;flips+=m.step(a,6,copy)!=y;
                    auto score=[&](int v){
                        auto &h=m.h[6];float x=h.b[v];
                        for(int d=0;d<48;d++)x+=(base.u[48*a+d]+z[d])*h.R[v][d];
                        return x;
                    };
                    for(int v=0;v<4;v++)if(v!=y)peak=max(peak,score(v)-score(y));
                }
                m.step(target(j),6,z);
            }
        }
        cout<<','<<ok120<<','<<(ok12==n)<<','<<(nz>0)<<','<<peak<<','<<flips<<'\\n';
    }
 }
}
'''
Path('probe.cpp').write_text(src.replace('all4','allStarts'))
subprocess.run(['g++','-O3','-std=c++17','probe.cpp','-o','probe'],check=True)
with open('probe.csv','w') as out:subprocess.run(['./probe','17001','17500','ABCDHF','.0005','.05'],stdout=out,check=True)
groups=collections.defaultdict(list)
with open('probe.csv') as f:
    rd=csv.reader(f);next(rd)
    for seed,k,t,*row in rd:groups[k,t].append(list(map(float,row)))
with open('probe.txt','w') as out:
    print('kind mode run12 run120 allStarts12 active peakMax totalFlips delta120 low high',file=out)
    for (k,t),r in sorted(groups.items()):
        assert len(r)==500
        a,b,c,d,e,f=zip(*r)
        x=[100*(v-w[1]) for v,w in zip(b,groups[k,'A'])]
        m=sum(x)/500;h=1.96*math.sqrt(sum((v-m)**2 for v in x)/(500*499))
        print(k,t,*(sum(v)/5 for v in [a,b,c,d]),max(e),sum(f),m,round(m-h,2),round(m+h,2),file=out)
