from pathlib import Path
s=Path('../bioF7M1/run.cpp').read_text()
s=s.replace('int w=0,blocked','int cap=3,w=0,blocked').replace('guard[q]<3','guard[q]<cap')
s=s.replace('if(dev&&type)continue;','').replace("alg:{'I','R'}","alg:{'I'}")
s=s[:s.index('    if(dev){cout')]+s[s.index('    cout<<"A,'):]
s=s.replace("if(dev||alg=='R'||mask!=15)","if(mask!=15)")
s=s.replace("for(char arm:{'I','P'}){","""for(int cap:{0,1,2,3}){
    if(dev&&cap!=0&&cap!=3)continue;
    char arm=cap?'P':'I';""")
s=s.replace('Train b=a;', 'Train b=a;b.cap=cap;for(int &v:b.guard)v=min(v,cap);')
s=s.replace("<<arm<<","<<(dev?arm:char('0'+cap))<<").replace('<900);','<1500);')
Path('run.cpp').write_text(s)
