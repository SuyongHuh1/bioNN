from pathlib import Path
s=Path('ae.cpp').read_text().replace('if(protect&&!frozen)mem.success','if(!frozen)mem.success').replace('f("ae"','f("ret"')
s=s[:s.index(' f<<"D,r')]+''' f<<"D,r,init,p,budget,A,B,rightA,rightB,joint\\n";
'''+s[s.index(' for(int D:'):]
s=s.replace('for(int p:{0,1})for(int m:{0,3,5})','for(int p:{0})')
s=s[:s.index(' if(m==5)')]+''' train(z,A,B,4096,0,seed+5000000);
 if(z.out(0)!=A)continue;
 auto old=mem;
 for(int q:{256,4096})for(int rule:{0,1,2}){
 mem=old;protect=rule==1;Net b=z;train(b,A,B,0,q,seed+7000000,rule==2);
 int x=__builtin_popcount(b.out(0)^A),y=__builtin_popcount(b.out(1)^B);if(rule==2)assert(!x);
 f<<D<<','<<r<<','<<style<<','<<rule<<','<<q<<','<<!x<<','<<!y<<','<<16-x<<','<<16-y<<','<<!(x+y)<<'\\n';
 }
 }
 }
}
'''
Path('ret.cpp').write_text(s)
