from pathlib import Path
s=Path('../bioF7D6/run.cpp').read_text()
s=s.replace('for(string arm:{"dup16","div16"})','vector<int> fixed;for(string arm:{"div16"})').replace('{0,40,204,512,1024,2048}','{0,2048}').replace('||(dev&&mode)','')
s=s.replace('static Brain start;start=b;', '''static Brain start,base;base=b;
   if(!count)fixed=b.valid;
   for(string rule:{"D","F","U","D1","U1"}){
    if((!count&&rule=="F")||(dev&&rule!="D"))continue;
    b=base;
    if(rule=="F")b.valid=fixed;
    if(rule[0]=='U'){
     b.valid.clear();for(int i=0;i<512;i++)if(b.in[i]<0&&b.out[i]<0)for(int k=0;k<8;k++)b.valid.push_back(8*i+k);
    }
    fill(b.ok,b.ok+512,false);for(int q:b.valid)b.ok[q/8]=true;
    if(!dev&&(rule=="D"||rule=="U"))for(int a=0;a<4;a++){
     vector<double> ref;cout<<"P,"<<id<<','<<rule<<','<<a;
     for(int mode:{0,0,1,2,3}){
      for(int t=0;t<2;t++)for(int j=0;j<8;j++)b.pat[t][j]=(mode>>t&1)?alt[t][j]:base.pat[t][j];
      int score=b.run(a);b.back();vector<double> values;
      for(int q:b.valid)values.push_back(-expm1(-RATE*b.probe[q]));
      if(ref.empty())ref=values;
      if(!mode)assert(ref==values);
      double lo=0,hi=0,sum=0;
      for(int j=0;j<(int)ref.size();j++){lo+=min(ref[j],values[j]);hi+=max(ref[j],values[j]);sum+=values[j];}
      cout<<','<<score<<':'<<sum<<':'<<lo<<':'<<hi;
     }
     cout<<'\\n';memcpy(b.pat,base.pat,sizeof b.pat);
    }
    start=b;''')
i=s.index('    bitset<4096> edits');j=s.index('    for(int p=0;p<2;p++){g.seed') if '    for(int p=0;p<2;p++){g.seed' in s else s.index('    for(int p=0;p<2;p++){int step')
s=s[:i]+'''    long positives=0;int errors=0,empty=0;
'''+s[j:]
i=s.index('      changed.clear()');j=s.index('      if(p){if(wr',i)
s=s[:i]+'''      if(!good){
       errors++;b.back();double mass=0;int last=-1;
       for(int q:b.valid)if(b.probe[q]>0){positives++;mass+=b.probe[q];last=q;}
       if(last<0)empty++;
       auto write=[&](int q){int&W=b.w[q/8][q%8];W=3*b.sg[q/8][q%8]-W;wr[p]++;};
       if(rule.size()==1){
        for(int q:b.valid)if(b.probe[q]>0&&double(g())/4294967296.<-expm1(-b.rate[q/8]*b.probe[q]))write(q);
       }else if(last>=0){
        double u=double(g())/4294967296.*mass;
        for(int q:b.valid)if(b.probe[q]>0&&(u-=b.probe[q])<0){last=q;break;}
        write(last);
       }
      }
'''+s[j:]
i=s.index('snap(256);');j=s.index('    cout<<"R,"',i)
s=s[:i]+'''
    if(!dev)cout<<"T,"<<key<<','<<rule<<','<<b.valid.size()<<','<<errors<<','<<empty<<','<<positives<<'\\n';
'''+s[j:]
s=s.replace('  }assert(double(clock()', '  }}assert(double(clock()').replace('bool dev=argc>3;', 'bool dev=argc>3;cout<<setprecision(15);')
Path('run.cpp').write_text(s)
