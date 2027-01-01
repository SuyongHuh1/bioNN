from pathlib import Path
s=Path('test.cpp').read_text().replace('array<Guess,7>','array<Guess,10>')
s=s.replace('float best=-1e30;int n=0;', 'float best=-1e30,fast=-1e30;int n=0;Scores graph[4];')
s=s.replace('Scores first=m.logitsSeen;', 'Scores first=m.logitsSeen;graph[a]=first;')
s=s.replace('if(score>best)', 'if(d==y&&score>fast){fast=score;q[8]={a,d,u};}\n        if(score>best)')
s=s.replace(' return q;\n}', ''' auto prev=[&](int o){
    int v=0;for(int a=1;a<4;a++)if(margin(graph[a],o)>margin(graph[v],o))v=a;
    return v;
 };
 int d=prev(x);q[7]=load(m,c,g,prev(d),d);
 if(q[1].a==q[5].a&&q[1].d==q[5].d)q[9]=q[5];
 return q;
}''')
s=s.replace('if(shape)for','if(shape==2)for(auto&p:tasks)swap(p.p[4],p.p[5]);\n if(shape==1)for').replace('shape<2','shape<3')
s=s.replace('[8]','[11]').replace('q[11]','q[8]').replace('k<8','k<12')
s=s.replace('data[11]','data[12]').replace('both[11]','both[12]')
s=s.replace('for(int j:{2,5})','for(int j:{2,shape==2?4:5})')
s=s.replace('auto h=k==7?correct:guesses[k];','''auto h=k==10?correct:k==11?Guess{}:guesses[k];
            if(k==11){
                h.a=correct.a;h.d=correct.d;
                for(int t=0;t<j;t++)b.m.step(p.a(t),p.g,h.z);
            }''')
Path('f.cpp').write_text(s)
Path('more.py').write_text(Path('stats.py').read_text().replace('(0,7)','(0,10)'))
