from pathlib import Path
s=Path("small.cpp").read_text().split(" for(int t:tasks)")[0].replace('small.csv','paths.csv').replace('table,rep,mode,step,all,correct,changes','table,solutions,veto,strict,level,one,two')
Path('graph.cpp').write_text(s+'''
 for(int t:tasks){
 static int bad[65536],dist[65536],q[65536],cost[65536];
 int n=0;for(int i=0;i<65536;i++){
 bad[i]=(y[i]^t)|unst[i];cost[i]=__builtin_popcount(bad[i]);
 if(!bad[i])q[n++]=i;}
 f<<t<<','<<n;
 for(int m=0;m<5;m++){
 int head=0,tail=n;
 fill_n(dist,65536,0);for(int i=0;i<n;i++)dist[q[i]]=1;
 while(head<tail){
 int b=q[head++];
 for(int j=0;j<16;j++){
 int a=b^(1<<j);if(dist[a])continue;
 bool ok=m==0?!(bad[b]&~bad[a]):m==1?cost[a]>cost[b]:cost[b]<=cost[a]+m-2;
 if(ok){dist[a]=1;q[tail++]=a;}
 }}
 f<<','<<tail;}
 f<<'\\n';
 }}
''')
