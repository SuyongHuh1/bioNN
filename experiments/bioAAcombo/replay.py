from pathlib import Path
s=Path("small.cpp").read_text().split(" for(int t:tasks)")[0].replace('small.csv','replay.csv').replace('table,rep,mode,step,all,correct,changes','table,rep,mode,batch,all,correct,changes')
Path('replay.cpp').write_text(s+'''
 for(int t:tasks)for(int r=0;r<32;r++)for(int batch:{1,2,4,8,16})for(int m=0;m<3;m++){
 mt19937 g(23000000+t*32+r);int s=g()%65536,ed=0;
 int perm[16];iota(perm,perm+16,0);
 for(int k=0;k<2048/batch;k++){
 int mask=0;
 for(int i=0;i<batch;i++){swap(perm[i],perm[i+g()%(16-i)]);mask|=1<<perm[i];}
 int j=g()%16,v=s^(1<<j);
 int old=((y[s]^t)|unst[s])&mask,b=((y[v]^t)|unst[v])&mask;
 if(!old)continue;
 bool ok=m==0?!(b&~old):m==1?__builtin_popcount(b)<__builtin_popcount(old):__builtin_popcount(b)<=__builtin_popcount(old);
 if(ok){s=v;ed++;}
 }
 int bad=__builtin_popcount((y[s]^t)|unst[s]);
 f<<t<<','<<r<<','<<m<<','<<batch<<','<<!bad<<','<<16-bad<<','<<ed<<'\\n';
 }}
''')
