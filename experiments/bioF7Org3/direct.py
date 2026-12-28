"""Replace event propagation by direct summation over incoming edges."""
from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
a=s.index('  static int yb[T+64][N]')
b=s.index('   int*V=s.v[t+3]',a)
s=s[:a]+'''  for(int t=0;t<END;t++){int Y[N]={},pw=ps(t);
  for(int i=0;i<N;i++)for(int k=0;k<8;k++){
     E e=n.e[i][k];int u=t-e.d;
     if(u>=0||stream)Y[i]+=s.w[i][k]*s.x[3+u+(u<0?END:0)][e.j];
  }
''' +s[b:]
a=s.index('   for(int i=0;i<N;i++)if(X[i])for(auto&u:ol[i])')
b=s.index('  return score()>0;',a)
s=s[:a]+'  }\n'+s[b:]
Path(sys.argv[1]).write_text(s)
