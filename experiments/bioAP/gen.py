from pathlib import Path
s=Path('replay.cpp').read_text()
s=s[:s.index(' cout<<"depth')] + ''' cout<<"d,seed,f,mode,need,fix,damage,train,exact,positive_steps,good,bad,neutral,missed,regret,best_end,pair,checks,extra,edits\\n";
''' +s[s.index(' for(int seed='):]
s=s[:s.index(' vector<string> modes')] + ''' vector<string> modes={"memory","bit","guard","full","pair"};
''' +s[s.index(' S reference'):]
s=s.replace(' for(int r=0;r<faultsN;r++){\n\n L target',''' int pos=0,good=0,worse=0,neutral=0,missed=0,regret=0,extra=0,edits=0;
 auto loss=[&](const S &v){return int((err(v)&train).count());};
 auto singles=[&](const S&v,int&win,int r){
 int now=loss(v),best=0;win=-1;
 for(int i:tie[r]){S b=v;flip(b,i);int gain=now-loss(b);
 if(gain>best){best=gain;win=i;}}
 return best;};
 auto pairs=[&](S &v,bool global,int &checks){
 int now=loss(v),best=0,cat=0;S next=v;
 auto probe=[&](int i,int j,int tag){
 S b=v;flip(b,i);flip(b,j);checks++;int gain=now-loss(b);
 if(gain>best){best=gain;next=b;cat=tag;}return global&&best>0;};
 for(int i=0;i<K;i++)for(int j=i+1;j<(i/3+1)*3;j++)if(probe(i,j,1))return 1;
 for(int i=36;i<K;i++){int start=(i/36-1)*36+3*n.p[1+i/36][i%36];
 for(int j=start;j<start+3;j++)if(probe(i,j,2))return 2;}
 if(!global){v=next;return cat;}
 for(int i=0;i<K;i++)for(int j=i+1;j<K;j++)if(probe(i,j,3))return 3;
 return 0;};
 for(int r=0;r<faultsN;r++){
 if(mode=="full"||mode=="pair"){
 if(!loss(a))break;
 int id;extra+=K;
 if(singles(a,id,r)>0){flip(a,id);edits++;continue;}
 if(mode=="pair"&&r+1<faultsN&&pairs(a,false,extra)){r++;edits+=2;continue;}break;
 }
 L target''')
s=s.replace(' B old=eval(run(a));',' assert(valid==train&&wronglabels==0);L baseOut=run(a),post;B old=eval(baseOut);')
s=s.replace(' after=eval(x);',' post=x;after=eval(x);')
s=s.replace(' if(mode=="slow"||mode=="fast"){',''' if(mode=="bit"){
 gain=0;B mask=m&elig[i];if(mask.any())for(int z=0;z<4;z++)gain+=int(((baseOut[z]^target[z])&mask).count())-int(((post[z]^target[z])&mask).count());
 }
 if(mode=="slow"||mode=="fast"){''')
s=s[:s.index(' if(w>=0&&(old&train)')] + ''' int id,high=singles(a,id,r),gain=0;
 if(high>0)pos++;
 if(w>=0&&old.any()){S b=a;flip(b,w);gain=loss(a)-loss(b);
 if(mode=="guard")extra++;
 if(gain>0)good++;else if(gain<0)worse++;else neutral++;
 if(mode!="guard"||gain>0){a=b;edits++;}}
 if(high>0&&gain<=0)missed++;
 regret+=high-gain;
 }
 B wrong=err(a);int id,hi=singles(a,id,0),category=-1,checks=0;
 if(mode=="memory"&&hi==0&&loss(a)>0)category=pairs(a,true,checks);
 cout<<d<<','<<seed<<','<<faultsN<<','<<mode<<','<<(bad&~train).count()<<','<<(bad&~train&~wrong).count()<<','<<(~bad&~train&wrong).count()<<','<<loss(a)<<','<<(a==goal)<<','<<pos<<','<<good<<','<<worse<<','<<neutral<<','<<missed<<','<<regret<<','<<hi<<','<<category<<','<<checks<<','<<extra<<','<<edits<<'\\n';
 }
 }
}
'''
Path('test.cpp').write_text(s)
