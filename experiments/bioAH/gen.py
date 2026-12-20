from pathlib import Path
s=Path("study.cpp").read_text().replace("events,flips,queries","events,flips,queries,nonempty").replace(' int H=K/2;', ' int H=K/2;')
s=s[:s.index(' vector<string> modes')]+''' vector<string> modes={"iid","balanced","fixed","long","paired","adapt","mean","ema","ak","packed"};
 for(auto mode:modes)for(int blocks:{4,8}){
 if(blocks==4&&mode!="adapt"&&mode!="ak"&&mode!="paired")continue;
 if(mode=="packed"&&blocks!=8)continue;
 H=mode=="packed"?K/4:K/2;
 string kind=(mode=="mean"||mode=="ema"||mode=="ak"||mode=="packed")?"adapt":mode;
 bool ak=mode=="ak"||mode=="packed";
 '''+s[s.index(' auto surv='):]
s=s.replace('for(int i=0;i<K;i++){\n if(kind=="balanced")','''if(kind=="paired"){
 auto order=idx;for(int t=0;t<3*blocks;t++){
 shuffle(order.begin(),order.end(),gen);for(int j=0;j<K;j++)slots[t*H+j/2].push_back(order[j]);}}
 else for(int i=0;i<K;i++){
 if(kind=="balanced")''')
s=s.replace('events=0,flips=0','events=0,flips=0,nonempty=0').replace('vector<double>score(K);','vector<double>score(K);vector<int> freq(K);')
s=s.replace('B after=group.empty()?old:err(test);\n flips+=8*group.size();','''B after=old;
 if(ak){
 B actual;for(int i:group){actual|=elig[i];flips+=(elig[i]&m).count();}
 nonempty+=(actual&m).count();
 if((actual&m).any()){
 L x=n.base;
 for(int l=1;l<=d;l++){
 L y=n.layer(x,l,a[l]);
 if(test[l]!=a[l])for(int j=0;j<12;j++){
 auto wire=[&](int z)->B{
 int i=3*j+z; B v=n.inv[l][i]?~x[n.p[l][i]]:x[n.p[l][i]];
 B mark;if(test[l][i]!=a[l][i])mark=elig[(l-1)*36+i];
 return v&(a[l][i]?mark:~mark);
 };
 y[j]=maj(wire(0),wire(1),wire(2));}
 x=y;}
 after=diff(x,teacher,4);
 assert(((after^old)&m&~actual).none());
 }
 }else if(!group.empty()){after=err(test);flips+=8*group.size();nonempty+=8;}''')
s=s.replace('score[i]+=gain;', '''freq[i]++;
 if(mode=="ema")score[i]=score[i]*.875+gain*.125;
 else score[i]+=gain;''').replace(' int w=-1;', ' if(mode=="mean")for(int i=0;i<K;i++)if(freq[i])score[i]/=freq[i];\n int w=-1;')
s=s.replace("8*H*blocks)<<","8*H*blocks)<<','<<384+nonempty<<")
Path("follow.cpp").write_text(s)
