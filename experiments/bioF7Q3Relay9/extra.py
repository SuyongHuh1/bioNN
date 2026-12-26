from pathlib import Path
import subprocess as sp,concurrent.futures as cf
s=Path('study9.cpp').read_text()
s=s.replace(' auto test=', ' auto original=C.wi;int block=0;vector<int> prev;int idx=0; auto test=')
s=s.replace('int seq[5]', 'int only=0,fix=0,lost=0,first=0;int seq[5]')
s=s.replace('C.step(z,sig(e,t,3)', '''if(t==26&&block){
  int i=(block==1?37-e.c[3]:e.c[3])*C.SZ*NI;
  fill_n(C.wi.begin()+i,C.SZ*NI,0.f);
 }
 C.step(z,sig(e,t,3)''')
s=s.replace('int a=at[y]', '''if(block)C.wi=original;
 int good=n[y]>n[1-y];
 if(prev.size()<=idx)prev.push_back(good);
 fix+=good&&!prev[idx];lost+=!good&&prev[idx];idx++;
 only+=!n[y]&&n[1-y];
 first+=n[y]&&n[y]<n[1-y]&&at[1-y]<at[y];
 int a=at[y]''')
s=s.replace('<<correctFirstLoss','<<correctFirstLoss<<","<<only<<","<<first<<","<<fix<<","<<lost')
s=s.replace('for(int cont:{-1,0})','idx=0;for(int cont:{-1})').replace('test(Q,(tag+",Q").c_str(),30);','')
s=s[:s.index('  probe("late")')]+'''  probe("late");
  block=1;probe("noWrongI");block=2;probe("noRightI");block=0;
  s=early;probe("early");
  for(string tag:{"up","down","joint","cutAB","oldShared"}){
    s=late;
    for(int j=0;j<C.N*C.N;j++){
      int a=j/C.N/C.SZ,b=j%C.N/C.SZ;
      bool B=b>=8&&b<12,g=a==12||a==13,Y=b==18||b==19;
      if(a<8&&B){
        if(tag=="cutAB")s.w[j]=0;
        if(tag=="joint"||(tag=="up"&&s.w[j]>early.w[j])||(tag=="down"&&s.w[j]<early.w[j]))s.w[j]=early.w[j];
      }
      if((tag=="joint"||tag=="oldShared")&&((g&&(B||Y))||(a>=8&&a<12&&Y)))s.w[j]=early.w[j];
    }
    probe(tag);
  }
 }catch(Burst&){return 2;}
}
'''
Path('extra.cpp').write_text(s)
sp.run(['g++','-I../bioF7Q3Relay8','-std=c++17','-O3','-march=native','-ffast-math','extra.cpp','-o','extra'],check=True)
args=Path('../bioF7S3/r10.txt').read_text().split()+' DLY 0 DM 26 AGE .5 SC 8'.split()
def run(i):
    rows=sp.check_output(['./extra',str(i),'E']+args,text=True).splitlines()
    assert len(rows)==18
    return ''.join(str(i)+','+x+'\n' for x in rows)
with cf.ThreadPoolExecutor(8) as pool:
    out=''.join(pool.map(run,range(486000,486016)))
Path('extra.csv').write_text(Path('raw.csv').read_text().splitlines()[0]+',wrong_only,both_wrong_first_wrong,fix,lost\n'+out)
