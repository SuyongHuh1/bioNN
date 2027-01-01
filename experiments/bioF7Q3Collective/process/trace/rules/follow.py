from pathlib import Path
import csv,subprocess,collections,math
s=Path('probe.cpp').read_text()
s=s.replace('int ok12=0','''for(int loss:{0,50}){
        auto d=m;d.prune(seed,loss,1);
        int both=1;
        for(int start:{n/2-1,n-1}){
            State z{};int b=p[start];
            for(int j=0;j<n/2;j++){
                b=d.step(b,6,z);
                both&=b==target(start+j+1);
            }
        }
        int ok12=0''').replace('a=m.step(a,6,z)','a=d.step(a,6,z)').replace('if(j==11&&pass)ok12++;','if(j==11&&pass&&(start==n/2-1||start==n-1))ok12++;').replace('<<t<<\',\'<<pass','<<t<<\',\'<<loss<<\',\'<<pass')
s=s[:s.index('        if(!kind){')]+"""        cout<<','<<ok120<<','<<both<<','<<(ok12==2)<<'\\n';
        }
    }
 }
}
"""
s=s.replace('run12,run120,allStarts,nonzero,peakCorrection,flips','loss,run12,run120,pair,both12')
Path('follow.cpp').write_text(s)
subprocess.run(['g++','-O3','-std=c++17','follow.cpp','-o','follow'],check=True)
with open('follow.csv','w') as f:subprocess.run(['./follow','17501','18000','ABH','.0005','.05'],stdout=f,check=True)
data=collections.defaultdict(list)
with open('follow.csv') as f:
    rd=csv.reader(f);hdr=next(rd);assert len(hdr)==8
    for seed,k,t,l,*row in rd:data[k,t,l].append(list(map(int,row)))
with open('follow.txt','w') as f:
    print(*hdr[1:],'delta120vsA0 low high',file=f)
    for (k,t,l),r in sorted(data.items()):
        assert len(r)==500
        diff=[100*(x[1]-a[1]) for x,a in zip(r,data[k,'A','0'])]
        m=sum(diff)/500;h=1.96*math.sqrt(sum((v-m)**2 for v in diff)/(500*499))
        print(k,t,l,*(sum(c)/5 for c in zip(*r)),m,round(m-h,2),round(m+h,2),file=f)
