from pathlib import Path
s=Path('test.cpp').read_text().replace('arm<3','arm<4').replace('mid=arm==2?0:(1<<index[20])','mid=0')
s=s[:s.index('        if(arm!=2)')]+'''        int width=arm==0?1:arm==1?3:21;
        for(int start=0;start<21;start+=width){
            for(int j=start;j<start+width;j++)present(arm==3?index[j]:j,false);
            for(int j=start;j<start+width;j++)present(j,true);
        }
'''+s[s.index('        for(int i=0;i<21;i++){\n            if(visits'):]
Path('spacing.cpp').write_text(s)
