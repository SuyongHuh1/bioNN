from pathlib import Path
p=Path('../bioF7P1')
exec((p/'build.py').read_text().replace("Path('original.cpp')","(p/'original.cpp')"))
s=(p/'run.cpp').read_text().replace('context:{0,1}', 'context:{0}').replace('"W","WR","H","D","C","CR"','"W","H","C","CR"')
s=s.replace('for(int ep=0;', '''ofstream out("raw/"+to_string(seed)+"_"+mode+".csv");
    long prev=-1;Measure aa,bb;
    auto probe=[&](int n){
     if(prev!=z.W+z.changes){
      prev=z.W+z.changes;
      aa=measureFree(z,A);bb=measureFree(z,B);
     }
     out<<n<<','<<z.W<<','<<z.changes<<','<<aa.strict<<','<<bb.strict<<','<<aa.item<<','<<bb.item<<'\\n';
    };
    if(b)probe(0);
    for(int ep=0;''')
s=s.replace('for(int i:o)z.step(stim((b?B:task)[i]),mode);','for(int j=0;j<2;j++){z.step(stim((b?B:task)[o[j]]),mode);if(b)probe(2*ep-1+j);}')
s=s.replace('cout<<seed', 'if(b){auto& v=test?bb:aa;assert(v.strict==m.strict&&v.item==m.item);}\n      cout<<seed')
s=s.replace('static Trial base',s[s.index('Measure measure('):s.index('static Trial base')].replace('Measure measure(', 'Measure measureFree(').replace('clamp:{3,6}','clamp:{3}')+'static Trial base')
Path('run.cpp').write_text(s)
