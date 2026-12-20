from pathlib import Path
s=Path('x.cpp').read_text()
i=s.index('int main(')
s=s[:i]+'''
// Overapproximate all possible 3 mutable signs/cell, independent across ticks.
// Bit 0: zero possible, bit 1: one possible. A singleton opposite target proves impossibility.
bool impossible(int word,int target){
 int u[2][60]={},lo=0,hi=0;
 fill_n(u[0],60,1);
 for(int k=1;k<=54;k++){
 int *old=u[(k-1)%2],*next=u[k%2];
 for(int j=0;j<8;j++)old[j]=1<<((k<=24)?(word>>j&1):0);
 for(int i=0;i<48;i++){
 int res=0;
 for(int p=0;p<16&&res!=3;p++){
 bool ok=true;for(int j=0;j<4;j++)if(!(old[id[1][i][j]]&(1<<(p>>j&1)))){ok=false;break;}
 if(ok)res|=(cacheK[i]>>p&1)?(1<<(cacheY[i]>>p&1)):3;
 }
 assert(res);next[12+i]=res;}
 if(k>=49){lo+=next[readout]==2;hi+=!!(next[readout]&2);}
 }
 return target?hi<4:lo>=4;
}
int main(int argc,char**argv){
 int part=atoi(argv[1]);ofstream f("diag"+to_string(part)+".csv");
 f<<"seed,n,impossible,extraSuccess,occupied\\n";
 for(int seed=14000+part;seed<14240;seed+=8){
 mode=2;
''' + s[s.index(' init(seed);'):s.index(' for(int i=0;i<48;i++){\n if(mode==0){gold')]
s+='''
 if(!hit[q]){
 int occ=0;for(int k:cacheK)occ+=__builtin_popcount(k);
 bool imp=impossible(word[q],target);
 int backup[48];copy_n(sgn,48,backup);bool fixed=false;
 for(int a=0;a<1024&&!fixed;a++){
 int p[4];for(int i=0;i<4;i++){do{p[i]=gen()%144;}while(find(p,p+i,p[i])!=p+i);sgn[p[i]/3]^=1<<(p[i]%3);}
 fixed=test(word[q])==target;
 }
 assert(!imp||!fixed);copy_n(backup,48,sgn);
 f<<seed<<','<<q+1<<','<<imp<<','<<fixed<<','<<occ/768.<<'\\n';
 }
 }}}
'''
Path('diag.cpp').write_text(s)
