from pathlib import Path
import subprocess,sys
s=subprocess.check_output([sys.executable,'make.py'],cwd='../bioF7L18I',text=True)
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
edit('int clean=0,first','int pulse[5]={}; int clean=0,first')
edit('++step;int b=inputs()', 'string actions; ++step;int b=inputs()')
edit('if(clean)z.learnRead(committed.da.data(),committed.R);\n    else z.learnRead(D0.data(),R0);',r'''
    z.learnRead(D0.data(),R0);
    committed.learnRead(committed.da.data(),committed.R);
    if(memcmp(committed.rv.data(),z.rv.data(),8*z.rv.size())){
      for(int h=1;h<=4;h++)if(begin[h]&&!pulse[h]&&step>begin[h]&&step<=begin[h]+256&&(!skip||skip==h)&&(!clean||clean==h)){
        pulse[h]=step;
        if(clean)z.rv=committed.rv;
      }
    }''')
edit('pv[g]=nw[g];tries++;','pv[g]=nw[g];tries++;actions+="p"+to_string(pv[g].q)+":"+to_string(pv[g].o)+"|";')
edit('if(skip!=W+1)z.bump(p.q,p.o);W++;','if(skip!=W+1){z.bump(p.q,p.o);actions+="w"+to_string(p.q)+":"+to_string(p.o)+"|";}W++;')
edit('if(d==0||d==32||d==128||d==256){',r'''
   if(d>0&&d<=256){
     string feat;for(int l=0;l<32;l++)feat+=char('0'+int(8*D0[l]));
     printf("log,%d,%.3f,%d,%d,%d,%d,%d,%d,%d,%s,%s\n",seed,PG,policy,id,skip>0,clean>0,d,step,b,feat.c_str(),actions.c_str());
   }
   if(d==0||d==32||d==128||d==256||step==pulse[id]){''')
edit('     if((skip||clean)&&d==256)exit(0);',r'''
     printf("snap,%d,%.3f,%d,%d,%d,%d,%d,%d,%d,",seed,PG,policy,id,skip>0,clean>0,d,step,pulse[id]);
     for(int a=0;a<32;a++){
       int rr=aim(a);std::copy(z.wv,z.wv+8,copy.wv);copy.feel(rr);
       int bits=0;for(int q=0;q<8;q++)bits|=copy.pl[q]<<q;
       printf("%02x",bits);
     }
     printf(",");
     for(bool ok:t.right)printf("%d",int(ok));
     for(double x:z.rv)printf(",%a",x);
     puts("");
     if((skip||clean)&&d==256)exit(0);''')
print(s)
