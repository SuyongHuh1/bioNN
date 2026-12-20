from pathlib import Path
s=Path('ar2.cpp').read_text().replace('struct Net{','int threshold;\nstruct Net{').replace('B once,twice;', 'B once,twice,thrice;').replace('twice|=once&w;', 'if(threshold==3)thrice|=twice&w;twice|=once&w;').replace('return twice;', 'return threshold==3?thrice:twice;').replace(' int d=atoi(argv[1])',' threshold=atoi(argv[2]);int d=atoi(argv[1])').replace('2500;seed<2560','2600;seed<2660').replace('"crossFree"})','"crossFree","balanced","soft"})')
s=s.replace('candidates.push_back(pool[0]);candidates.push_back(pool[1]);','''if(mode=="balanced"){
 int first=-1,second=-1;
 for(int h=0;h<int(pool.size());h++){auto [p,q]=pool[h];bool diff=((a[i]>>(p%8))^(a[i]>>(q%8)))&1;
 if(diff&&first<0)first=h;
 if(!diff&&second<0)second=h;}
 // No swap exists if all contacts are on or all off.
 if(first<0||second<0){first=0;second=1;}
 candidates.push_back(pool[first]);candidates.push_back(pool[second]);
 }else if(mode=="soft"){
 vector<double> wt;
 for(auto [p,q]:pool){int v=a[i]^(1<<(p%8))^(1<<(q%8));wt.push_back(exp(-.7*abs(__builtin_popcount(v)-4)));}
 for(int pick=0;pick<2;pick++){discrete_distribution<int> choose(wt.begin(),wt.end());int h=choose(g);candidates.push_back(pool[h]);wt[h]=0;}
 }else{candidates.push_back(pool[0]);candidates.push_back(pool[1]);}''')
Path('follow.cpp').write_text(s)
