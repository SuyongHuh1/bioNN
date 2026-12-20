from pathlib import Path
s=Path('probe.cpp').read_text().replace('probe.csv','matched.csv').replace('if(t==68){','''if(t==68){
 int size[16]={},pairs[3]={},hits[3]={};double rate[3]={};
 for(int i=0;i<128;i++)for(int j=0;j<16;j++)size[j]+=base.x[0][i]>>j&1;
 for(int j=0;j<16;j++)for(int l=0;l<j;l++){
 if(!size[j]||!size[l])continue;
 for(int cat=0;cat<3;cat++){
 if(cat==1&&size[j]!=size[l])continue;
 if(cat==2&&size[j]/8!=size[l]/8)continue;
 pairs[cat]++;
 }}
''').replace('bool any=false,remote=false;', 'bool any=false,remote=false;int counts[16][16]={};').replace('int diff=p*n+p*o+n*o;','''int diff=p*n+p*o+n*o;
 if(diff)for(int j=0;j<16;j++)for(int l=0;l<j;l++)counts[j][l]+=(((up>>j)^(up>>l)|(dn>>j)^(dn>>l))&1);''').replace('mod+=any/8.;','''for(int j=0;j<16;j++)for(int l=0;l<j;l++){
 if(!size[j]||!size[l])continue;
 for(int cat=0;cat<3;cat++){
 if(cat==1&&size[j]!=size[l])continue;
 if(cat==2&&size[j]/8!=size[l]/8)continue;
 hits[cat]+=counts[j][l]>0;rate[cat]+=counts[j][l]/1792.;
 }}
 mod+=any/8.;''').replace('if(type==0)assert(hd==0&&nd==0);','''for(int cat=0;cat<3;cat++)f<<seed<<','<<type<<','<<het<<','<<delay<<','<<cat<<','<<pairs[cat]*8<<','<<hits[cat]<<','<<rate[cat]<<'\\n';''')
s='\n'.join(' ofstream f("matched.csv");f<<"seed,graph,het,delay,cat,pairs,hits,total\\n";' if 'ofstream f(' in l else l for l in s.splitlines() if not l.startswith(' f<<seed<<'))
assert 'f<<seed<<' in s
Path('matched.cpp').write_text(s)
