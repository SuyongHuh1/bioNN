from pathlib import Path
import subprocess,pandas as pd
s=Path('bq.cpp').read_text()
s=s.replace('ofstream a("a"+to_string(batch)+".csv"),b("b"+to_string(batch)+".csv");','ofstream a("/dev/null"),b("vote.csv");').replace('seed+=8','seed++').replace('size:{3,6,12,48}','size:{48}')
s=s[:s.index(' b<<"seed')] + ''' b<<"seed,top,target,exact,stable,vote,counts\\n";
''' +s[s.index(' for(int seed='):]
s=s[:s.index(' if(q==128')] + r'''
 if(q==512){
 fill(u[0]+12,u[0]+60,0);
 int hist[49][4]={};
 for(int k=1;k<=48;k++){
 tick(u[(k-1)%2],u[k%2],t,signs,15);
 for(int x=0;x<4;x++)hist[k][x]=u[k%2][48+read]>>x&1;}
 bool vote=true,stablecount=true;
 for(int x=0;x<4;x++)for(int k=24;k<=43;k++){
 int n=0;for(int j=k;j<k+6;j++)n+=hist[j][x];
 vote&=(n>=4)==bool(target>>x&1);
 if(k>24)stablecount&=hist[k+5][x]==hist[k-1][x];}
 b<<seed<<','<<t<<','<<target<<','<<!prev<<','<<robust<<','<<vote<<','<<stablecount<<'\n';
 break;}
''' +s[s.index(' int row=g'):]
Path('vote.cpp').write_text(s)
subprocess.run('g++ -O3 -std=c++17 vote.cpp -o vote && ./vote 0',shell=True,check=True)
v=pd.read_csv('vote.csv')
b=pd.concat([pd.read_csv(f'b{i}.csv') for i in range(8)]).query('size==48 and step==512')
c=v.merge(b,on=['seed','top','target'],validate='1:1')
assert len(c)==5760 and (c.exact==c.perfect).all() and (c.stable==c.robust).all()
print(v.groupby('top').mean())
