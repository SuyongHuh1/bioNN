from pathlib import Path
s=Path('../bioF7M4/run.cpp').read_text()
prefix=s[:s.index('int main(')]
stage=s[s.index('  int pat[2]'):s.index('   State a(n,base')]
stage=stage.replace('gen(seed+', 'gen(inseed+').replace('for(int rev:{0,1}){','{').replace('rev,seed%2','rev,btarget')
stage=stage.replace('string key=','string key=dev?').replace('to_string(rev);','to_string(rev):to_string(block)+","+to_string(c)+","+to_string(i)+","+to_string(rng);')
stage=stage[:stage.index('     if(dev){')]+'     '+stage[stage.index('cout<<key<<'):]
s=prefix+'''
int main(int argc,char**argv){
 method=0;rate=.0625;int block=atoi(argv[1]);bool dev=block<0;clock_t begin=clock();
 int s=dev?93002:94000+block;
 for(int c=0;c<2;c++){
  int seed=dev?s:s+c*1000,type=dev?5*c:5*((block>>2)&1);
  Net n(seed,N,16);wire(n,seed,type);
  if(!ports(n,seed,4)){cout<<"SKIP,"<<block<<endl;return 0;}
  setup(n);
  Net readout(dev?s:s+6000,N,16);
  for(int i=0;i<2;i++){
   int inseed=dev?s:s+2000+1000*i;
   Net codes(inseed,N,16);
   for(int t=0;t<2;t++)for(int h=0;h<8;h++){
    n.pat[t][0][h]=codes.pat[t][0][h];
    n.pat[t][1][h]=readout.pat[t][1][h];
   }
   Sim base(n);base.tune(n,dev?s:s+7000);
   int rev=dev?i:(block>>1)&1,btarget=dev?s%2:block&1;
   for(int rng=0;rng<(dev?1:2);rng++){
'''+stage+'''
    State x(n,base,dev?s:s+4000+rng*1000);stage(x,2,"X");
   }
  }
 }
 }
 assert(double(clock()-begin)/CLOCKS_PER_SEC<1500);
}
'''
Path('run.cpp').write_text(s)
