from pathlib import Path
import subprocess,pandas as pd
s=Path("bq.cpp").read_text().split("ofstream a(")[0]+'''ofstream a("phase.csv");
a<<"seed,top,late,stable,variable,period6,stablebits,anybits,countcode,sliding\\n";
for(int seed=4700;seed<4820;seed++){
''' + Path("bq.cpp").read_text().split("seed+=8){")[1].split(" int w[256]")[0]+r'''
 for(int j=0;j<8;j++)st[0][j]=st[1][j]=B{};
 for(int k=0;k<120;k++)tick(st[k%2],st[1-k%2],t,sgn,~B{});
 int hist[25][4][256]={};int counts[4][256]={};B base[60],diff[60],p6;copy_n(st[0],60,base);
 for(int k=1;k<=24;k++){
 tick(st[(k-1)%2],st[k%2],t,sgn,~B{});
 int r=0;for(int j:{2,5,8,11}){for(int x=0;x<256;x++){hist[k][r][x]=st[k%2][48+j][x];if(k<=6)counts[r][x]+=hist[k][r][x];}r++;diff[j]|=base[48+j]^st[k%2][48+j];if(k==6)p6|=diff[0]|(base[48+j]^st[k%2][48+j]);}
 }
 B change;int stable=0,any=0;
 for(int j:{2,5,8,11}){
 change|=diff[j];auto b=base[48+j];if(b.any()&&!b.all()){any++;stable+=diff[j].none();}}
 int cc=0;bool same=true;for(int k=7;k<=24;k++)for(int r=0;r<4;r++)for(int x=0;x<256;x++)same&=hist[k][r][x]==hist[k-6][r][x];for(auto& row:counts)cc|=*max_element(row,row+256)!=*min_element(row,row+256);a<<seed<<','<<t<<','<<ent(base)<<','<<(any&&change.none())<<','<<change.count()/256.<<','<<p6.count()/256.<<','<<stable<<','<<any<<','<<cc<<','<<(cc&&same)<<'\n';
 }}}
'''
Path('phase.cpp').write_text(s)
subprocess.run('g++ -O3 -std=c++17 phase.cpp -o phase && ./phase 0',shell=True,check=True)
df=pd.read_csv('phase.csv')
print(df.assign(residual=df.late>0,hasbit=df.stablebits>0).groupby('top').sum().to_string())
