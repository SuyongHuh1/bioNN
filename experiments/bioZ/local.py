from pathlib import Path
s=Path('signed.cpp').read_text().replace('seed=400;seed<600','seed=600;seed<800').replace('signed.csv','local.csv').replace('signed_collapse','local_collapse')
s=s.replace('log("paired",c,steps);','''log("paired",c,steps);
 for(int budget:{32,128}){
 B sub;for(int k=0;k<budget;k++)sub.set(cases[k]);
 for(int m=0;m<3;m++){
 mt19937 rng(70000000+d*10000+seed);Cut a;int cost=0;
 for(int pass=0;pass<3;pass++){
 vector<int> idx(36);iota(idx.begin(),idx.end(),0);shuffle(idx.begin(),idx.end(),rng);
 for(int i:idx){
 Cut flip;if(m==0)flip.set(i);
 else for(int j=0;j<36;j++)if(rng()%36==0)flip.set(j);
 if(flip.none())continue;
 B old=diff(n.run(a),teacher,outs)&sub, next=diff(n.run(a^flip),teacher,outs)&sub;
 cost+=2*budget;
 if(m==2?next.count()<old.count():((next&~old).none()&&(old&~next).any()))a^=flip;
 }
 }
 log(string(m==0?"veto":m==1?"multi_veto":"multi_net")+to_string(budget),a,cost);
 }
 }''')
Path('local.cpp').write_text(s)
