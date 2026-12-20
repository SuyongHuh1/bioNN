from pathlib import Path
s=Path('ao.cpp').read_text().replace('if(gain>best[t]){','''if(t==0&&gain>0){for(int m=0;m<4;m++){
 S b=a;if(m&1)flip(b,i);if(m&2)flip(b,j);
 cerr<<i<<','<<j<<','<<a[1+i/36][i%36]<<','<<a[1+j/36][j%36]<<','<<m<<','<<loss(b)<<','<<(err(b)&~train).count()<<'\\n';}}
 if(gain>best[t]){''')
Path('example.cpp').write_text(s)
