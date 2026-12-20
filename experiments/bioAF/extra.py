from pathlib import Path
s=Path('confirm.cpp').read_text()
s=s[:s.index(' for(int b:')]+''' for(int b:{32})for(int k:{2})for(int ag:{1,4,5,6}){
 '''+s[s.index('long long toggles=0;'):]
s=s.replace('B m=masks[r][t%16];shuffle(order.begin(),order.end(),gen);','''B m=masks[r][t%16];shuffle(order.begin(),order.end(),gen);
 vector<int> bins(K/2); if(ag==6)for(int j=0;j<K;j++)bins[gen()%(K/2)]++;
 int pos=0;''')
s=s.replace('}else for(int j=h;', '''}else if(ag==5){
 int i=gen()%K,j=gen()%(K-1);group={i,j+(j>=i)};
 }else if(ag==6){
 for(int q=0;q<bins[h/2];q++)group.push_back(order[pos++]);
 }else for(int j=h;''')
Path('extra.cpp').write_text(s)
