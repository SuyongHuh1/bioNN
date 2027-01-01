from pathlib import Path
def src(name):return Path('../rules/'+name).read_text()
s=src('model.hpp')
s=s[:s.index('    float eta')]+'''    char rule;
    float gain,threshold;
    Model(Analog &m,char type,int seed,float e,float p):base(m),rule(type),gain(e),threshold(p){}
    int train(int a,int g,State &z,int target,bool first){
        return step(a,g,z,target);
    }
'''+s[s.index('    void removeRC'):]
s=s.replace('int teacher=-1','int teacher=-1,float strength=1').replace('x[y]+=1','x[y]+=strength').replace('float u=base.u','float u=strength*base.u')
s=s[:s.index('        int out=')]+'''        if(teacher<0 && rule!='H'){
            Scores memory{},votes{};
            for(int block=0;block<6;block++){
                Scores q{};
                for(int v=0;v<4;v++){
                    for(int d=8*block;d<8*block+8;d++)q[v]+=past[d]*h[g].R[v][d];
                    memory[v]+=q[v];
                }
                if(rule=='3'){
                    int v=max_element(q.begin(),q.end())-q.begin();
                    if(count(q.begin(),q.end(),q[v])==1)votes[v]++;
                }
            }
            bool boost=rule=='1';
            if(rule=='2'){
                Scores now=x;
                for(int v=0;v<4;v++)now[v]-=memory[v];
                sort(now.begin(),now.end());
                boost=now[3]-now[2]<=threshold;
            }
            if(rule=='3'){
                int v=max_element(memory.begin(),memory.end())-memory.begin();
                boost=votes[v]>=threshold && count(memory.begin(),memory.end(),memory[v])==1;
            }
            if(boost)for(int v=0;v<4;v++)x[v]+=(gain-1)*memory[v];
        }
        int out=max_element(x.begin(),x.end())-x.begin();
        if(teacher>=0){
            if(out==teacher)for(int d=0;d<48;d++)h[g].R[out][d]+=.0005f*past[d];
'''+s[s.index('            int o=teacher'):]
Path('model.hpp').write_text(s)
s=src('paths.cpp').replace('permanent,two','permanent,two,longRun,weakTail,weakLate')
s=s.replace('            int tail=', '''            int run=normal,wt=0,wl=0;
            for(int j=12;run&&j<120;j++){
                a=d.step(a,6,z);
                run=a==target(j+1);
            }
            int tail=''').replace('                    tail+=ok;', '''                    State degraded=before[at];
                    int q=d.step((target(at)+off)%4,6,degraded,-1,.25f);
                    bool failed=q!=target(at+1), sustained=true;
                    for(int j=at+1;j<12;j++){
                        q=d.step(q,6,degraded);
                        if(j>=9)sustained&=q==target(j+1);
                    }
                    wt+=sustained;wl+=sustained&&failed;
                    tail+=ok;''').replace('<<two<<',"<<two<<','<<run<<','<<wt<<','<<wl<<")
Path('paths.cpp').write_text(s)
s=src('mix.cpp').replace('string("ABCD")','string(argv[5])')
# Cache the first and second steps of all combinations sharing the same prefix.
s=s.replace('for(int a=0;a<4;a++)for(int q=0;q<216;q++){','''for(int a=0;a<4;a++){
              State prefix[36]{};int saved[36]{};
              for(int q=0;q<216;q++){''').replace('s=idle?table[idx(c,s,g%6)]:d.step(4*c+s,g%6,z);','''if(j==1&&q>=36){s=saved[q%36];z=prefix[q%36];}
                    else if(j==0&&q>=36){s=saved[q%6];}
                    else {
                        s=idle?table[idx(c,s,g%6)]:d.step(4*c+s,g%6,z);
                        if(j==1){saved[q]=s;prefix[q]=z;}
                    }''').replace('int saved[36]{}','int saved[36]{},first[6]{}').replace('s=saved[q%6];','s=first[q%6];').replace('if(j==1){saved','if(j==0)first[q%6]=s; if(j==1){saved').replace('            cout<<seed','            }\n            cout<<seed')
Path('mix.cpp').write_text(s)
