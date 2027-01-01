from pathlib import Path
s=Path('test.cpp').read_text()
s=s.replace('for(int arm=0;arm<3;arm++){','''for(int arm=0;arm<5;arm++){
        if(mode=='O'&&arm!=3)continue;
        if(mode=='K'&&arm==2)continue;''').replace('mid=arm==2?0:', 'mid=arm>=2?0:').replace('if(arm!=2)for(int j:lead)', '''if(arm==3||arm==4)for(int j=0;j<21;j++)present(arm==3?j:20-j,false);
        if(arm<2)for(int j:lead)''')
Path('follow.cpp').write_text(s)
