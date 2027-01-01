from pathlib import Path
import subprocess,csv,statistics
s=Path('extra.cpp').read_text().replace('Bits trained,','Bits everFreed,everReused,trained,').replace('if(trained[j])freeSlot[j]=1;', 'if(trained[j])everFreed[j]=freeSlot[j]=1;').replace('assert(trained[j]);','assert(trained[j]);everReused[j]=1;').replace('for(auto x:by)cout', 'for(auto x:by)cout')
s=s.replace('for(auto x:by)cout<<\',\'<<x;',"""for(auto x:by)cout<<','<<x;
    cout<<','<<(everFreed|startFree).count()<<','<<everReused.count();""").replace('U,W,C,R"', 'U,W,C,R,everFreed,everReused"')
s=s.replace('if(trained[j])everFreed[j]=freeSlot[j]=1;','if(trained[j])freeSlot[j]=1;').replace('startFree=freeSlot;', 'startFree=freeSlot;everFreed|=startFree;')
Path('unique.cpp').write_text(s)
subprocess.run(['g++','-O3','-std=c++17','unique.cpp','-o','unique'],check=True)
with open('../forget/cuts.txt') as inp,open('unique.csv','w') as f:
    subprocess.run(['./unique','20001','20500','paths','I'],stdin=inp,stdout=f,check=True)
with open('epaths.csv') as f:
    ref=[r for r in csv.reader(f) if r[1]=='I']
with open('unique.csv') as f:
    rows=list(csv.reader(f))[1:]
    assert len(rows)==10500 and [v[:-2] for v in rows]==ref
with open('unique.txt','w') as out:
    print('step distinctFreedAtEntry distinctReusedThroughExit cumulativeRatioPct',file=out)
    for j in range(21):
        x,y=[statistics.mean(int(r[i]) for r in rows[j::21]) for i in [-2,-1]]
        print(j+1,x,y,round(y/x*100,3) if x else '-',file=out)
