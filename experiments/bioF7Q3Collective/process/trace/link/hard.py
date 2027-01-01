from pathlib import Path
s=Path('extra.cpp').read_text().replace('{A,B,D,A,B,C}','{A,B,D,A,D,C}').replace('for(int n=1;n<=3;n++)for(char arm:string("FELH"))','for(int n=2;n<=2;n++)for(char arm:string("FNHE"))').replace("low>.03f","low>(arm=='N'||arm=='E'?.003f:.03f)")
Path('hard.cpp').write_text(s)
