from pathlib import Path
s=Path('core.hpp').read_text()
s=s.replace('char policy;', 'int pick[48],rounds,taskseed;char policy;')
s=s.replace('policy=p;', 'rounds=0;taskseed=seed;fill_n(pick,48,-1);policy=p;')
s=s.replace("if(teacher>=0&&policy=='C')", """if(teacher>=0&&!rounds&&(policy=='H'||policy=='J')&&pick[d]<0&&(u>.2f||z[d]>.2f))pick[d]=(u>.2f&&z[d]>.2f);
            if(teacher>=0&&policy=='C')""")
s=s.replace("if(policy>='D'){","if(policy=='G'&&!rounds){")
s=s.replace("if(policy=='C'){","""if(!rounds&&(policy=='H'||policy=='J')){if(pick[d]>=0)next=pick[d];}
    else if(policy=='C'){""")
s=s.replace(' steps=0;\n}', ''' if(!rounds&&policy=='J'){
    mt19937 gen(taskseed+33211);shuffle(route,route+48,gen);
 }
 rounds++;steps=0;
}''')
Path('early.hpp').write_text(s)
Path('early.cpp').write_text(Path('test.cpp').read_text().replace('core.hpp','early.hpp'))
