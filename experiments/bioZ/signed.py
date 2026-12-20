from pathlib import Path
s=Path('new.cpp').read_text().replace('seed=200;seed<400','seed=400;seed<600').replace('collapse.csv','signed_collapse.csv').replace('new.csv','signed.csv')
s=s.replace('int D;','bool inv[21][36];int D;').replace('x[l]=layer','for(int i=0;i<36;i++)inv[l][i]=g()%2; x[l]=layer').replace('B{}:s[p[l][i]]','B{}:(inv[l][i]?~s[p[l][i]]:s[p[l][i]])')
s=s.replace('assert((truth&~a).none()&&(c&~truth).none());','')
s=s.replace('if(outs==1){','if(false){')
s=s[:s.index(' for(int l=1;l<=d;l++){',s.index('int main'))]+''' for(int i=0;i<36;i++)single[i]=n.run(1ULL<<i);
 '''+s[s.index(' vector<int> cases'):]
s=s.replace('auto raw=n.rev(false),gate=n.rev(true);','')
s=s.replace('if(false){'+s.split('if(false){')[1].split('// Only')[0],'')
s=s.replace('ofstream z("z1signed.csv"),u','ofstream u').replace('z<<"depth','//z<<"depth')
Path("signed.cpp").write_text(s)
