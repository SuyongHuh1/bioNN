from pathlib import Path
s=Path('follow.cpp').read_text().replace('"swap","free","parallel","crossSwap","crossFree","balanced","soft"','"matched"')
s=s.replace('if(mode=="crossSwap"||mode=="crossFree"){','''if(mode=="matched"){
 // Four distinct incident proposals per cell, no self-pairs.
 vector<int> seq(N);iota(seq.begin(),seq.end(),0);
 set<pair<int,int>> seen;
 for(int round=0;round<4;round++){
 while(true){
 shuffle(seq.begin(),seq.end(),g);vector<pair<int,int>> fresh; bool ok=true;
 for(int j=0;j<N;j+=2){
 int a1=seq[j]*8+int(g()%8),a2=seq[j+1]*8+int(g()%8);
 if(a1>a2)swap(a1,a2);
 if(seen.count({a1,a2})){ok=false;break;}
 fresh.emplace_back(a1,a2);}
 if(ok){seen.insert(fresh.begin(),fresh.end());break;}
 }}
 candidates.assign(seen.begin(),seen.end());
 }else if(mode=="crossSwap"||mode=="crossFree"){''')
Path('control.cpp').write_text(s)
