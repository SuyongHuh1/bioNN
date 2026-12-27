"""Isolate suspect circuits. Verify aligned prefix against whole-program logs."""
from pathlib import Path
s=Path('trace.py').read_text().split('print(s)')[0]
exec(s)
edit('for(int type:{0,5}){','for(int type:{0,5}){if(type!=(PRT?5:0))continue;')
edit('for(int rev:{0,1}){','for(int rev:{0,1}){if(rev!=PRT)continue;')
edit('if(detail)fprintf(stderr,"gate','if(x[g]<1e17)fprintf(stderr,"gate')
edit('if(detail&&x[g]<1e17)','if(x[g]<1e17)')
edit('if(detail)fprintf(stderr,"pick','fprintf(stderr,"pick')
edit('if(detail)fprintf(stderr,"trial','if(p.sc<-.2||p.n>=TL)fprintf(stderr,"trial')
edit('if(detail)fprintf(stderr,"input',r'''
 if((PRT || step>=5166)){
    for(int t=0;t<END;t++) {
      unsigned long long bits[8]={};
      for(int i=0;i<N;i++)bits[i/64]|=1ull*z.s.x[t+3][i]<<(i%64);
      fwrite(bits,sizeof bits,1,stdout);
    }
 }
 if(detail)fprintf(stderr,"input''')
edit('cur=mask();printf("P,','cur=mask();if(false)printf("P,')
edit('printf("L,','if(false)printf("L,')
edit('if(detail)exit(0);','if(step>=(PRT?8193:5167))exit(0);')
edit("if(detail&&H>0)", "if(step==(PRT?2999:5166)&&g==(PRT?12:2)&&H>0)")
print(s)
