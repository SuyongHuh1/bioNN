from pathlib import Path
s=Path('online.cpp').read_text().replace('15000','15600').replace('15240','15840').replace('"online"','"local"').replace('mode=0;mode<5','mode=1;mode<6')
s=s.replace('avail[i]|=m[j];','avail[i]|=m[j];').replace(' fun[i]=(truth',' avail[i]=own;fun[i]=(truth')
s=s.replace('vector<Edit> exceptions;', 'vector<Edit> exceptions,trial;')
s=s.replace(' for(auto b:exceptions)', ' for(auto b:trial)if(pattern(u,b.i)==b.p&&value(u,lag,b.i,b.j)==b.v)next[12+b.i]=1-(fun[b.i]>>b.p&1);\n for(auto b:exceptions)')
i=s.index(' shuffle(choices')
j=s.index(' if(hit){',i)
s=s[:i]+'''
 if(mode==2){
 shuffle(choices.begin(),choices.end(),gen);
 for(int j=0;j<min(16,(int)choices.size());j++)if(check(choices[j])){exceptions.push_back(choices[j]);hit=added=true;break;}
 }else{
 // reservoir sampling: one eligible pattern per proposing cell, no global ranking
 vector<Edit> per[48];for(auto c:choices)per[c.i].push_back(c);
 int denom=mode==3?48:mode==4?12:4;
 for(int j=0;j<16&&!hit;j++){
 for(int i=0;i<48;i++)if(!per[i].empty()&&gen()%denom==0)trial.push_back(per[i][gen()%per[i].size()]);
 if(check(none)){exceptions.insert(exceptions.end(),trial.begin(),trial.end());hit=added=true;}
 trial.clear();
 }
 }
 }
''' +s[j:]
Path('local.cpp').write_text(s)
s=s.replace('vector<Edit> choices;', 'vector<Edit> choices, per[48];').replace('if(mode!=3||j==i%12)choices.push_back','if(mode==2)choices.push_back').replace('choices.push_back({i,p,j,v});','choices.push_back({i,p,j,v});else per[i].push_back({i,p,j,v});').replace('vector<Edit> per[48];for(auto c:choices)per[c.i].push_back(c);','').replace('reservoir sampling','independent local sampling')
Path('local.cpp').write_text(s)
