from pathlib import Path
s=Path('ao.cpp').read_text().replace('if(gain>best[t]){','''if(t==0&&gain>0)cerr<<d<<','<<seed<<','<<faultsN<<','<<i<<','<<j<<','<<int(a[1+i/36][i%36])+int(a[1+j/36][j%36])<<','<<delta[i]<<','<<delta[j]<<','<<gain<<'\\n';
 if(gain>best[t]){''')
Path('swap.cpp').write_text(s)
