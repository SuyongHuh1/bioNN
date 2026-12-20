from pathlib import Path
s=Path('ad.cpp').read_text()
s=s.replace('int train(Net&net','''struct Memory{
 double score[3][16*16]={};int last[3][16*16]={},tick=0;
 double get(int a,int j){
  a=j<16*k?0:a+1;double &v=score[a][j];
  v*=exp2(-(tick-last[a][j])/512.0);last[a][j]=tick;return v;}
 int k;
 void success(const Net &z,int a,int r){
  int x=r;
  for(int i=0;i<k+z.len[a];i++){
   int v=i<k?z.shared[i]:z.head[a][i-k];int y=0;
   for(int j=0;j<(i==k+z.len[a]-1?1:4);j++,v>>=4){
    if(__builtin_popcount((v^x)&15)<2)continue;
    y|=1<<j;
    for(int b=0;b<4;b++)if((x>>b)&1){
     int h=16*i+4*j+b;double q=get(a,h);
     score[i<k?0:a+1][h]=q+0.04;
    }
   }
   x=y;
  }
  assert(x==((z.out(a)>>r)&1));
 }
};
Memory mem;bool protect;
int train(Net&net''').replace('16*16','16*32')
s=s.replace('mt19937 g(seed),h','mt19937 coin(seed+23458),g(seed),h').replace('--budget[a];','--budget[a];mem.tick++;').replace('net=temp;break;', 'net=temp;if(protect&&!frozen)mem.success(net,a,r);break;')
s=s.replace(' temp.at(a,j)^=1<<(j%16);ed++;',''' if(protect&&!frozen)while(coin()*(1.0+mem.get(a,j))>=4294967296.0)j=lo+g()%((net.k+net.len[a]-1)*16+4-lo);
 temp.at(a,j)^=1<<(j%16);ed++;''')
s=s.replace('f("ad"','f("ae"')
s=s[:s.index(' f<<"D,r')]+''' f<<"D,r,mode,init,protect,initialCodes,initialPossible,codes,possible,transfer,aright,main,aux,joint,edits,before,beforeRight,afterRight,afterA,afterB,afterJoint\\n";
''' + s[s.index(' for(int D:'):]
s=s[:s.index(' for(int m=0;')]+''' for(int style:{0,1})for(int p:{0,1})for(int m:{0,3,5}){
 Net z=init;protect=p;mem=Memory{};mem.k=k;
 if(style){
  z.shared.fill(0xbdef);z.shared[0]^=0x1111*(r%16);
  for(int a=0;a<2;a++)for(int i=0;i<k-1;i++)z.head[a][i]=0xbdef;
 }
 auto start=info(z.front(),C);if(style)assert(start.codes==12);
 if(m==5)z.len[1]=1;
 int ed=train(z,A,B,m==0?4096:2048,m==0?0:2048,seed+5000000);
 auto I=info(z.front(),C);
 Net y=z;y.head[0]=novel;auto old=mem;train(y,C,0,4096,0,seed+6000000,true);mem=old;
 int ce=__builtin_popcount(y.out(0)^C);assert(ce>=I.loss);
 int ae=__builtin_popcount(z.out(0)^A),aux=z.out(1)==B;
 Net after=z;
 if(!m)train(after,A,B,0,4096,seed+7000000);
 int a2=__builtin_popcount(after.out(0)^A),b2=after.out(1)==B;
 f<<D<<','<<r<<','<<m<<','<<style<<','<<p<<','<<start.codes<<','<<!start.loss<<','<<I.codes<<','<<!I.loss<<','<<!ce<<','<<16-ae<<','<<!ae<<','<<aux<<','<<(!ae&&aux)<<','<<ed<<','<<!ae<<','<<16-ae<<','<<16-a2<<','<<!a2<<','<<b2<<','<<(!a2&&b2)<<'\\n';
 }
 }
}
'''
Path('ae.cpp').write_text(s)
