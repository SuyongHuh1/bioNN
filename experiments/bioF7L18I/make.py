"""Apply the read-policy intervention after the original L18G event."""
import subprocess,sys
s=subprocess.check_output([sys.executable,'make.py'],cwd='../bioF7L18G',text=True)
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
edit('int skip=0,begin','int clean=0,first[5]={};long two[5]={};int skip=0,begin')
edit('if(!skip){\n    int g=&p-pv.data();','if(!skip&&!clean){\n    int g=&p-pv.data();')
edit('if(got&&!skip)', 'if(got&&!skip&&!clean)')
edit('if(RD)z.learnRead(D0.data(),R0);', '''
 if(RD){
    // put(0,-1) and any complementary trial have already been undone.
    auto committed=z;
    committed.feel(r);
    if(clean)z.learnRead(committed.da.data(),committed.R);
    else z.learnRead(D0.data(),R0);
 }''')
edit('if(begin[id]&&(!skip||skip==id))','if(begin[id]&&(!skip||skip==id)&&(!clean||clean==id))')
a=s.index('     auto copy=z;auto t=test(copy);')
b=s.index('   }\n }\n}',a)
s=s[:a]+r'''     if(d==0){
       first[id]=tries;two[id]=nTwo;
       fflush(stdout);pid_t child=fork();assert(child>=0);
       if(!child)clean=id;
       else{int status;assert(waitpid(child,&status,0)==child&&WIFEXITED(status)&&WEXITSTATUS(status)==0);}
     }
     auto copy=z;auto t=test(copy);
     printf("arm,%d,%.3f,%d,%d,%d,%d,%d,%d,%ld,%d,%ld,%.17g,%d,%s\n",
       seed,PG,policy,id,step,d,skip>0,clean>0,W,tries-first[id],nTwo-two[id],t.loss,t.correct,t.counts.c_str());
     if((skip||clean)&&d==256)exit(0);
'''+s[b:]
print(s)
