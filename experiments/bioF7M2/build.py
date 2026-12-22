from pathlib import Path
s=Path('../bioF7M1/run.cpp').read_text().replace(' vector<int> pool;', ''' vector<int> pool;
 vector<pair<int,vector<int>>> log;
 int mixed=0;''')
s=s.replace("if(arm=='P')mark()", "if(arm=='P'||arm=='Q')mark()")
i=s.index('z.change(-1)');j=s.index('  return false;',i)
s=s[:i]+'''z.change(-1);vector<int> proposed,take;
  for(int q:valid)if(z.probe[q]>0&&double(z.g())/4294967296.<-expm1(-rate*z.probe[q])){
   proposed.push_back(q);
   if(arm!='I'&&guard[q]){guard[q]--;blocked++;}
   else take.push_back(q);
  }
  if(!take.empty()&&take.size()<proposed.size()){
   mixed++;
   if(arm=='Q'){shuffle(proposed.begin(),proposed.end(),loc);proposed.resize(take.size());take=proposed;}
  }
  for(int q:take){z.flip(q);w++;}
  if(!take.empty())log.emplace_back(seen,move(take));
'''+s[j:]
s=s.replace('if(dev&&type)continue;','').replace("alg:{'I','R'}","alg:{'I'}")
s=s[:s.index('    if(dev){cout')]+s[s.index('    cout<<"A,'):]
s=s.replace('if(dev||alg','if(alg').replace("for(char arm:{'I','P'}){","""map<char,vector<pair<int,vector<int>>>> logs;
   int W=INT_MAX;
   for(char arm:{'I','P','Q'}){
    if(dev&&arm=='Q')continue;""")
s=s.replace('Train b=a;', 'Train b=a;b.log.clear();').replace('int first=0;', 'int first=0,prior=-1;')
s=s.replace('first=b.seen;swapB();','''first=b.seen;swapB();
        if(first){
         for(int q:b.log.back().second)b.z.flip(q);
         prior=b.z.check(seed%2);
         for(int q:b.log.back().second)b.z.flip(q);
        }''')
i=s.index("    }\n   }\n   swapB();",s.index('cout<<"B,'))
s=s[:i]+'''     if(limit==4096&&!dev){
      cout<<"F,"<<key<<','<<arm<<','<<(first?prior:mb)<<','<<b.mixed<<endl;
      if(arm!='I'){W=min(W,b.w);logs[arm]=move(b.log);}
     }
    }
   }
   if(!dev)for(char arm:{'P','Q'}){
    Train copy=a;int left=W,split=0,time=0,all=0;
    mt19937 pick(13400000+seed*32+type*4+rev*2+(arm=='Q'));
    for(auto &event:logs[arm]){
     auto &v=event.second;all+=v.size();
     if(!left)continue;
     time=event.first;
     if(int(v.size())>left){split=1;shuffle(v.begin(),v.end(),pick);}
     for(int q:v){copy.z.flip(q);if(!--left)break;}
    }
    assert(left==0);
    int mb=copy.z.check(seed%2);swapB();int ma=copy.z.check(rev);swapB();
    cout<<"W,"<<key<<','<<arm<<','<<W<<','<<ma<<','<<mb<<','<<split<<','<<time<<','<<all<<endl;
   }
   swapB();
  }
 }
 assert(double(clock()-start)/CLOCKS_PER_SEC<1200);
}
'''
Path('run.cpp').write_text(s)
