from pathlib import Path
s=Path('f2.cpp').read_text()
s=s.replace('3100','4100').replace('3228','4228').replace('t==3)s.x[3]', 't==3+gap)s.x[3]').replace('"roles"','"lateR"').replace('"pairs"','"lateP"')
Path('late.cpp').write_text(s)
p=s[:s.index('struct Out')].replace('U pre[16]', 'U mid[16],pre[16]').replace('phase==1?pre:cue','phase==1?pre:phase==2?mid:cue')
p+='''int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("abc"+to_string(id)+".csv");
 f<<"seed,graph,delay,scatter,gap,any,rate,repeat,far,abs,base,reverse\\n";
 for(int j=0;j<16;j++)for(int k=0;k<32;k++){
 int b=(j/2)%4;
 auto bit=[&](int val){return U(((val>>b)^j)&1)<<k;};
 pre[j]|=bit(k&4?15:0);mid[j]|=bit(k&2?10:5);cue[j]|=bit(k&1?12:3);
 }
'''
p+=s[s.index(' for(int seed='):s.index(' for(int t=0;t<4+gap;')]
p+='''
 for(int t=0;t<4+gap;t++)step(s,t,t<4?1:0,{});
 for(int t=0;t<4+gap;t++)step(s,t,t<4?2:0,{});
 s.x[3][noise]^=0xff00;
 int n=0,rep=0,far=0,am=0,base=0,rev=0;
 for(int t=0;t<16;t++){
 step(s,t,t<4?3:0,{});
 if(t<4)continue;
 for(int i=0;i<128;i++)if(port[i]<0){
 U x=s.x[t%4][i];
 auto diff=[&](int j){return int((x>>j)&1)-int((x>>(j+1))&1);};
 auto interaction=[&](int j){return diff(j)-diff(j+2)-diff(j+4)+diff(j+6);};
 int z=interaction(0),v=interaction(8);
 base+=abs(diff(0))+abs(diff(2))+abs(diff(4))+abs(diff(6));
 if(z){n++;am+=abs(z);rep+=v==z;far+=!scatter&&i>=64&&i<80;
 rev+=(diff(0)-diff(2))*(diff(4)-diff(6))<0;}
 }
 }
 if(type==0&&gap==64)assert(n==0);
 f<<seed<<','<<type<<','<<delay<<','<<scatter<<','<<gap<<','<<(n>0)<<','<<n/1344.<<','<<rep/1344.<<','<<far<<','<<am<<','<<base<<','<<rev<<'\\n';
 }
 }
 }
}
'''
Path('abc.cpp').write_text(p)
