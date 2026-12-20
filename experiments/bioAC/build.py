from pathlib import Path
s=Path('extend.cpp').read_text().replace('#include "net.hpp"','#include "net.hpp"\n#include "memory.hpp"')
s=s.replace('array<array<B,16>,4>', 'vector<array<B,16>>').replace('masks{}','masks(faultsN)').replace('events,flips,queries,nonempty','events,flips,queries,nonempty,covered,wrong_labels,first_train_bad')
s=s[:s.index(' int faults=')] + '''
 // Each trial cue reconstructs the same distributed sensory pattern.
 Data data(seed+50000+d,12);
 auto cue=[&](int key){
 Trial t{};t.cols=data.t[0].cols;
 mt19937 rg(seed*400+key/16+123);
 for(int j:draw<8>(128,rg))t.x.a[j/64]|=1ULL<<(j%64);
 mt19937 rb(seed*400+key%16+912);
 for(int j:draw<8>(128,rb))t.x.a[2+j/64]|=1ULL<<(j%64);
 t.cols=draw<20>(200,rb);return t;
 };
 auto word=[](const L& l,int key){int val=0;for(int j=0;j<4;j++)val+=l[j][key]<<j;return val;};
 auto setword=[](L& l,int key,int val){for(int j=0;j<4;j++)l[j][key]=(val>>j)&1;};
 vector<string> modes={"direct","memory","drop10","drop20","miscopy","shuffle","slow","fast","avoid","positive"};
 if(atoi(argv[4])>2)modes={"direct","memory","avoid"};
 S reference{};
 for(auto mode:modes){
 int blocks=16;string kind="long";bool ak=true;
 bool offline=mode=="avoid"||mode=="positive";
 auto rec=make_unique<Memory>(data,8,1,7);
 mt19937 ng(seed*71+d);vector<int> replay(keys.begin(),keys.begin()+128);
 shuffle(replay.begin(),replay.end(),ng);
 int total=0,wronglabels=0;
 if(mode!="direct"&&!offline)for(int j=0;j<128;j++){
 int key=keys[j];int val=word(teacher,mode=="shuffle"?replay[j]:key);
 if(mode=="miscopy"&&ng()%10==0)val^=1<<(ng()%4);
 rec->present(cue(key),val,seed*900+j);
 }
 auto original=run(S{});
 auto offlineErr=[&](const L &x){B delta=diff(x,original,4);return mode=="positive"?delta&~bad:delta^bad;};
 '''+s[s.index('  auto surv='):]
s=s.replace(' B old=err(a);','''
 L target{}; B valid;
 for(int j=0;j<128;j++){
 int key=keys[j];int val=-1;
 if(mode=="direct")val=word(teacher,key);
 else if(offline)val=0;
 else{
 auto code=rec->present(cue(key),-1,seed*900+128+r*128+j).code;
 array<bool,1600> on{};
 for(int id:code){int u=ng()%100;on[id]=u>=(mode=="drop10"?10:mode=="drop20"?20:0);}
 int active=0;
 for(auto &edge:rec->edges){int cnt=0;for(int id:edge.second)cnt+=on[id];if(cnt>=16)active|=1<<edge.first;}
 if(__builtin_popcount(active)==1)val=__builtin_ctz(active);
 }
 if(val>=0){valid.set(key);setword(target,key,val);total++;
 if(!offline)wronglabels+=val!=word(teacher,key);}
 }
 auto eval=[&](const L& x)->B{return (offline?offlineErr(x):diff(x,target,4))&valid;};
 B old=eval(run(a));''')
s=s.replace('after=diff(x,teacher,4);','after=eval(x);')
s=s.replace('int gain=int((old&used).count())-int((after&used).count());','''int gain=int((old&used).count())-int((after&used).count());
 if(mode=="slow"||mode=="fast"){
 double trace=exp(-double(h+1)/((mode=="slow"?2.:.5)*H));
 B trained=m&elig[i]&valid;
 B up=old&~after&trained,down=~old&after&trained;
 int v=trace>=.5?int(up.count())-int(down.count()):0;
 if(mode=="slow")assert(v==gain);
 gain=v;
 }''')
s=s.replace(' B wrong=err(a);',' if(mode=="direct")reference=a; if(!offline&&total==128*faultsN&&!wronglabels&&mode!="fast")assert(a==reference); B wrong=err(a);')
s=s.replace("128*faultsN+nonempty<<","128*faultsN+nonempty<<','<<total<<','<<wronglabels<<','<<(bad&train).count()<<")
s=s.replace("atoi(argv[4])==4?4:3","max(3,atoi(argv[4]))")
Path('replay.cpp').write_text(s)
