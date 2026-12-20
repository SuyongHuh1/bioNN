s=open('main.cpp').read().replace('4400','4500').replace('4480','4580').replace('"r"+tag','"f"+tag').replace('"t"+tag','"x"+tag')
s=s.replace('double count=0,fix=', '''if(mx==0){for(auto &score:u.sc)score=1;for(int p:q)mx=max(mx,u.score(p));}
 double count=0,fix=''')
s=s.replace('exact,signal','exact,signal,check,proposals,extra')
s=s.replace('for(int m=0;m<M;m++){\n S s=n.init;int edits=0,signal=0;', '''for(int test:{0,1,9})for(int m=0;m<M;m++){
 mt19937 rs(seed*100000+D*1000+t);int proposals=0,extra=0;
 S s=n.init;int edits=0,signal=0;''')
s=s.replace('int r=cue[j];Row out=', '''int r=cue[j];B replay;while(replay.count()<8){int p=keys[rs()%128];if(p!=r)replay.set(p);}
 Row out=''')
s=s.replace('toggle(s,chosen);edits++;','''S trial=s;toggle(trial,chosen);proposals++;
 bool accept=true;
 if(test){
 B e=err(target,n.run(trial,tmp));extra++;accept=!e[r];
 if(test==9&&accept){
 extra+=16;accept=(e&replay&~err(target,out)).none();
 }}
 if(accept){s=trial;edits++;}''')
s=s.replace("<<signal<<'","<<signal<<','<<test<<','<<proposals<<','<<extra<<'")
open('more.cpp','w').write(s)
