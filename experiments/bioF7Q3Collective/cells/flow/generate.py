from pathlib import Path
s=Path('../analog/analog.cpp').read_text().replace('../../net.hpp','../../../net.hpp')
def sub(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
sub('../../../net.hpp','../../net.hpp')
sub('int kind;', 'int kind,policy;')
sub('kind(mode%3),recover(mode>=3),digital(mode>=6)','kind(0),policy(mode),recover(mode==0),digital(false)')
sub('void rest(){now++;night();}', '''void rest(){
        now++;night();
        // Equivalent to clearing depletion when the direct record is released.
        if(policy==3)for(int i:list_)if(m[i].gone)last[i/G][i%G]=0;
    }''')
sub('float lr=k.lr;', '''const auto &q=m[a*G+g];
        const int b=q.best();
        const bool agrees=b==old && q.c[old]>k.theta;
        bool conflict=false;
        for(int v=0;v<V;v++)if(v!=old && q.c[v]>k.theta)conflict=true;
        bool reopen=(policy==1&&agrees)||(policy==2&&(agrees||q.gone))||
                    (policy==4&&!conflict)||(policy==6&&(agrees||q.gone)&&q.c[y]<=k.theta);
        float lr=k.lr;''')
sub('bool full=!t ||','bool full=reopen || !t ||')
sub('for(int type:{2,3,22,31,13,40,102,103})','for(int type:{2,3,22,31,13,40,102,103,202,203})')
sub('            for(int j=0;j<5;j++)m.rest();','            if(type<200)for(int j=0;j<5;j++)m.rest();')
Path('flow.cpp').write_text(s)
