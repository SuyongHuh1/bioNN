from pathlib import Path
s=Path('../bioF7M4/run.cpp').read_text()
s=s.replace('for(int limit:{0,128,1024,4096}){','for(int limit:{0,128,1024,4096,8192}){if(limit==8192&&name!="00")break;')
s=s.replace('bool dev=argc>2;', 'bool dev=false;int code=atoi(argv[2]);')
s=s[:s.index('   State a(n,base')]+'''   State x(n,base,seed);
   if(code&2){
    x.mix.seed(seed+33000000);
    for(int j=0;j<2;j++)x.order[j].seed(seed+100000*j+2222+20000000);
   }
   if(code&1)for(int j=0;j<2;j++)x.proposal[j].seed(seed+100000*j+6666+40000000);
   stage(x,2,bitset<2>(code).to_string());
  }
 }
 cerr<<seed<<" "<<code<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<endl;
}
'''
Path('run.cpp').write_text(s)
