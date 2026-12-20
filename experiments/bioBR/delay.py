from pathlib import Path
s=Path('br.cpp').read_text().replace('"run"','"late"').replace('ii=batch','ii=120+batch').replace('for(int mode=0;mode<(ii<120?1:3);mode++)','if(t==1) for(int mode:{3})').replace('mode?29:24','54').replace('if(mode==2&&k>=24)','if(k>=49)').replace('if(mode==2)','if(mode==3)').replace(' tick(u[1-k%2],u[k%2],t,signs,15);',''' if(k==25)for(auto &row:u)fill(row,row+8,0);
 tick(u[1-k%2],u[k%2],t,signs,15);
 if(k==54)for(auto &row:u)for(int j=0;j<8;j++)for(int x=0;x<4;x++)if(cues[x]>>j&1)row[j]|=1<<x;''')
Path('delay.cpp').write_text(s)
