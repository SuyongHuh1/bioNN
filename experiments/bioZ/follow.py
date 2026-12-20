from pathlib import Path
s=Path('z.cpp').read_text().replace('seed=0;seed<200','seed=200;seed<400').replace('z1.csv','z1new.csv').replace('repair.csv','new.csv')
s=s.replace('for(int outs:{1,4})', '''static ofstream collapse("collapse.csv");
 collapse<<d<<','<<seed<<','<<(orig[0]^orig[1] | (orig[0]^orig[2]) | (orig[0]^orig[3])).count()<<'\\n';
 for(int outs:{1,4})''')
s=s.replace('log("paired",c,steps);','''log("paired",c,steps);
 // reuse the baseline reward for each example. Each trial gets a single success bit.
 for(int budget:{8,32,128}){
 Cut cur;int cost=0;B subset;for(int k=0;k<budget;k++)subset.set(cases[k]);
 for(int pass=0;pass<3;pass++){
 shuffle(order.begin(),order.end(),g);
 int base=(diff(n.run(cur),teacher,outs)&subset).count(), low=base,win=-1;
 for(int i:order){Cut v=cur;v.flip(i);
 int loss=(diff(n.run(v),teacher,outs)&subset).count();
 if(loss<low){low=loss;win=i;}}
 cost+=37*budget;
 if(win!=-1)cur.flip(win);
 if(!pass)log("once"+to_string(budget),cur,cost);
 if(win==-1)break;
 }
 log("best"+to_string(budget),cur,cost);
 }''')
Path('new.cpp').write_text(s)
