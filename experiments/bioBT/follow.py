from pathlib import Path
s=Path('bt.cpp').read_text().replace('10200','10800').replace('10680','11280').replace('"data"','"test"').replace('"acq"','"start"').replace('mode<9','mode<7')
s=s.replace('oldCount,newCount','oldCount,newCount,firstLoss,singleRisk,checks')
i=s.index(' for(int i=0;i<256;i++){\n Mask block')
j=s.index(' if(i==127',i)
s=s[:i]+'''
 int first=-1,risk=-1,checks=0;
 for(int i=0;i<256;i++){
 Mask block=mode==0||mode==1||mode==3?m[5]:Mask{};
 int count=0,which[4];
 for(int j:seq[i])if(!block[j]){flip(j);which[count++]=j;if(mode==1||mode==2)break;}
 if(count){
 int z=run();used+=count;
 bool ok=!((z^t)&~(cur^t)&12);
 if(ok&&mode>=3){
 int sample=mode==5?3:1<<(i%2);
 if(mode==6)sample=1<<((i/4)%2);
 if(mode==6 && i%4!=0)sample=0;
 checks+=__builtin_popcount(sample);
 ok=!((z^t)&~(cur^t)&sample);}
 if(!ok){for(int h=0;h<count;h++)flip(which[h]);}
 else{
 if(first==-1&&((z^t)&3)){
 first=i+1;risk=0;
 for(int h=0;h<count;h++)flip(which[h]);
 assert(run()==cur);
 for(int h=0;h<count;h++){
 flip(which[h]);risk+=!!((run()^t)&3);flip(which[h]);}
 for(int h=0;h<count;h++)flip(which[h]);
 if(mode==1||mode==0)assert(accepted>0||!risk);
 }
 accepted++;cur=z;}}
 lost|=(cur^t)&3;
''' + s[j:]
s=s.replace('<<m[mode].count()', '<<block.count()').replace("((e&12))","((e&12))").replace("popcount(e&12)<<","popcount(e&12)<<','<<first<<','<<risk<<','<<checks<<")
Path('follow.cpp').write_text(s)
