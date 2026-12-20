from pathlib import Path
s=Path('ad.cpp').read_text().replace('int train(','''long long stats[2][5];
int train(''').replace('net=temp;break;', '''if(b1&&v.size()){
 bool frontChanged=temp.shared!=net.shared;
 if(frontChanged){
 int diff=(net.out(1-a) ^ goal[1-a]),newdiff=(temp.out(1-a)^goal[1-a]);
 stats[a][0]++;stats[a][1]+=__builtin_popcount(newdiff)>__builtin_popcount(diff);
 stats[a][2]+=__builtin_popcount(newdiff)<__builtin_popcount(diff);
 stats[a][3]+=(!diff);stats[a][4]+=(!diff&&newdiff);
 }
 }
 net=temp;break;''').replace('f("ad"','f("probe"')
s=s[:s.index(' f<<"D,r')] + ''' f<<"D,r,mode,c0,c1,ct,ok0,ok1,okt,impossible0,impossible1,initialA,trainedA,teacherA,nA,worseB,betterB,perfectB,lostB,nB,worseA,betterA,perfectA,lostA,main,transfer,oracle,randomEnd\\n";
''' + s[s.index(' for(int D:'):]
s=s.replace('for(int m=0;m<6;m++){','''for(int m:{0,3,5}){
 memset(stats,0,sizeof stats);''')
s=s[:s.index(' Net after=z;')]+''' Net teacher=init;teacher.shared=w;Net y0=init; y0.head[0]=teacher.head[0]=novel;
 auto F=info(init.front(),C),T=info(teacher.front(),C);
 assert(T.loss==0);
 train(teacher,C,0,4096,0,seed+6000000,true);train(y0,C,0,4096,0,seed+6000000,true);
 f<<D<<','<<r<<','<<m<<','<<F.codes<<','<<I.codes<<','<<T.codes<<','<<!F.loss<<','<<!I.loss<<','<<!T.loss<<','<<F.loss<<','<<I.loss<<','<<!info(init.front(),A).loss<<','<<!info(z.front(),A).loss<<','<<!info(teacher.front(),A).loss;
 for(auto &v:stats)for(auto n:v)f<<','<<n;
 f<<','<<!ae<<','<<!ce<<','<<(teacher.out(0)==C)<<','<<(y0.out(0)==C)<<'\\n';
 }
 }
}
'''
Path('probe.cpp').write_text(s)
