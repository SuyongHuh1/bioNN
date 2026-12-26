from pathlib import Path
import subprocess as sp, concurrent.futures as cf, csv
root=Path('../bioF7Q3Relay8')
sp.run(['python3','prepare.py'],cwd=root,check=True)
r=(root/'study.cpp').read_text().split('  cout<<"stats,')[0]
r=r.replace('double ok=0','int seq[5]={},both=0,wrongFirstWin=0,correctFirstLoss=0;double ok=0').replace('int n[2]={};','int n[2]={},at[2]={99,99};').replace('n[k]++;','n[k]++,at[k]=min(at[k],t);')
r=r.replace('if(r>=warm)ok','''if(r>=warm){
 int a=at[y],b=at[1-y];
 seq[a==99&&b==99?4:a==b?2:a<b?0:1]++;
 both+=max(a,b)<99;
 wrongFirstWin+=b<a&&n[y]<n[1-y];
 correctFirstLoss+=a<b&&n[y]<n[1-y];
 }if(r>=warm)ok''')
r=r.replace('<<m-ok-wrong-sil<<"\\n"', '''<<m-ok-wrong-sil<<","<<seq[0]<<","<<seq[1]<<","<<seq[2]<<","<<both<<","<<wrongFirstWin<<","<<correctFirstLoss<<"\\n"''')
Path('study9.cpp').write_text(r+Path('tail.inc').read_text())
sp.run(['g++','-I'+str(root),'-std=c++17','-O3','-march=native','-ffast-math','study9.cpp','-o','study9'],check=True)
args=Path('../bioF7S3/r10.txt').read_text().split()+' DLY 0 DM 26 AGE .5 SC 8'.split()
def run(i):
    rows=sp.check_output(['./study9',str(i),'E']+args,text=True).splitlines()
    assert len(rows)==17*6
    Path(str(i)+'.log').write_text('\n'.join(rows))
    return ''.join(str(i)+','+x+'\n' for x in rows)
with cf.ThreadPoolExecutor(8) as pool:
    out=''.join(pool.map(run,range(486000,486016)))
Path('raw.csv').write_text('seed,arm,task,cont,n,hit,wrong,silent,tie,correct_first,wrong_first,same,both,wrong_first_wrong,correct_first_wrong\n'+out)
