from pathlib import Path
s=Path('late.cpp').read_text().replace('"lateP"','"states"').replace('"lateR"','"unused"')
s=s[:s.index(' auto baseline=')]+'''
 for(int a=0;a<4;a++)for(int b=a+1;b<4;b++){
 int n=0,m=0,d=0;
 for(int i=0;i<128;i++){
 n+=s.x[3][i]>>(a*4)&1;m+=s.x[3][i]>>(b*4)&1;
 for(int k=0;k<(delay?3:2);k++)d+=((s.x[3-k][i]>>(a*4))^(s.x[3-k][i]>>(b*4)))&1;}
 f<<seed<<','<<type<<','<<delay<<','<<scatter<<','<<gap<<','<<a<<','<<b<<','<<n<<','<<m<<','<<d<<'\\n';
 }
 }
 }
 }
}
'''
s=s.replace('ofstream f("states"+to_string(id)+".csv"),r("unused"+to_string(id)+".csv");','ofstream f("states"+to_string(id)+".csv");')
s='\n'.join(l for l in s.splitlines() if not l.startswith(' r<<') and not l.startswith(' f<<"seed'))
Path('state.cpp').write_text(s)
