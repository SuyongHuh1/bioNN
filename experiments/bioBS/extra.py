from pathlib import Path
s=Path('bs.cpp').read_text()
s=s[:s.index(' ofstream a(')] + ' ofstream c("extra"+fn);\n' + s[s.index(' c<<"seed'):s.index(' for(int seed=9000')] + s[s.index(' for(int seed=9300'):]
s=s.replace('9300','9600').replace('9420','9720').replace('for(int k:{1,4,16})for(int mode=0;mode<4;mode++)','for(int k:{4})for(int mode=0;mode<7;mode++)')
s=s.replace('if(mode==3||','if((mode==4&&(d>0||z==y))||(mode==5&&(!((z^t)&bit)||((y^t)&bit)))||(mode==6&&(((z^t)&~(y^t))==0))||mode==3||')
Path('extra.cpp').write_text(s)
