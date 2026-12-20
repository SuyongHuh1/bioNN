#include "net.hpp"
#include "memory.hpp"
using S=array<Cut,21>;
void flip(S &s,int i){s[1+i/36].flip(i%36);}
int main(int argc,char**argv){
 int faultsN=max(3,atoi(argv[4]));int start=atoi(argv[1]),count=atoi(argv[2]),d=atoi(argv[3]),K=36*d;
 cout<<"depth,seed,mode,blocks,need,fix,damage,exact,top,harm,exposure,occupancy,events,flips,queries,nonempty,covered,wrong_labels,first_train_bad\n";
 for(int seed=start;seed<start+count;seed++){
 mt19937 g(870000+seed+1000*d);Net n(d,g);
 vector<int> idx(K),keys(256);iota(idx.begin(),idx.end(),0);iota(keys.begin(),keys.end(),0);
 shuffle(keys.begin(),keys.end(),g);shuffle(idx.begin(),idx.end(),g);
 S goal{};for(int f=0;f<atoi(argv[4]);f++)flip(goal,idx[f]);
 auto run=[&](const S&s){L x=n.base;for(int l=1;l<=d;l++)x=n.layer(x,l,s[l]);return x;};
 auto teacher=run(goal);auto err=[&](const S&s){return diff(run(s),teacher,4);};
 B train;for(int i=0;i<128;i++)train.set(keys[i]);B bad=err({});
 if((bad&train).none()||(bad&~train).none())continue;
 vector<int> truth(K);int mx=0;
 for(int i=0;i<K;i++){S v{};flip(v,i);truth[i]=int((bad&train).count())-int((err(v)&train).count());mx=max(mx,truth[i]);}
 vector<vector<int>> tie(faultsN,idx);vector<array<B,16>> masks(faultsN);
 for(int r=0;r<faultsN;r++){shuffle(tie[r].begin(),tie[r].end(),g);shuffle(keys.begin(),keys.begin()+128,g);for(int i=0;i<128;i++)masks[r][i/8].set(keys[i]);}
 int H=K/2;
 auto weights=[&](double p,int ref,bool trace){
 vector<double> v;double rest=1;
 for(int t=1;t<=H*50&&rest>1e-14;t++){
 double hazard=t<=ref?0:p*(trace?exp(-6*exp(-double(t)/H)):1.);
 v.push_back(rest);rest*=1-hazard;}
 return v;};
 auto table=[&](string kind){
 int ref=kind=="half"?H/2:kind=="long"?H*4/5:kind=="fixed"?H-1:0;
 double p=1./(H-ref);
 if(kind=="adapt"){
 double lo=0,hi=1;
 for(int i=0;i<45;i++){p=(lo+hi)/2;auto v=weights(p,0,true);
 if(accumulate(v.begin(),v.end(),0.)>H)lo=p;else hi=p;}}
 return weights(p,ref,kind=="adapt");};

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
   auto surv=table(kind);vector<double>mass=surv;
 for(int i=0;i+1<int(mass.size());i++)mass[i]-=mass[i+1];
 assert(abs(accumulate(surv.begin(),surv.end(),0.)-H)<1.e-6);
 discrete_distribution<int> gap(mass.begin(),mass.end()),residual(surv.begin(),surv.end());
 mt19937 gen(120000+seed*30+d);
 vector<vector<int>> slots(faultsN*blocks*H);
 if(kind=="paired"){
 auto order=idx;for(int t=0;t<faultsN*blocks;t++){
 shuffle(order.begin(),order.end(),gen);for(int j=0;j<K;j++)slots[t*H+j/2].push_back(order[j]);}}
 else for(int i=0;i<K;i++){
 if(kind=="balanced"){for(int t=0;t<faultsN*blocks;t++)slots[t*H+gen()%H].push_back(i);}
 else for(int j=residual(gen);j<int(slots.size());j+=gap(gen)+1)slots[j].push_back(i);}
 S a{};int top=0,harm=0,exposed=0,busy=0,events=0,flips=0,nonempty=0;
 for(int r=0;r<faultsN;r++){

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
 B old=eval(run(a));vector<double>score(K);vector<int> freq(K);vector<B>elig(K);
 L x=n.base;
 for(int l=1;l<=d;l++){
 auto y=n.layer(x,l,a[l]);
 for(int j=0;j<36;j++){
 auto wire=[&](int i){return n.inv[l][i]?~x[n.p[l][i]]:x[n.p[l][i]];};
 int u=j/3*3;B other;
 for(int q=u;q<u+3;q++)if(q!=j&&!a[l][q])other^=wire(q);
 elig[(l-1)*36+j]=wire(j)&other;}
 x=y;}
 for(int t=0;t<blocks;t++){
 B m=masks[r][t];vector<int> seen(K);
 for(int h=0;h<H;h++){
 auto &group=slots[(r*blocks+t)*H+h];S test=a;
 events+=group.size();busy+=!group.empty();
 for(int i:group){seen[i]=1;flip(test,i);}
 B after=old;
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
 after=eval(x);
 assert(((after^old)&m&~actual).none());
 }
 }else if(!group.empty()){after=err(test);flips+=8*group.size();nonempty+=8;}
 B changed=m&(old^after);
 for(int i:group){
 B used=changed&elig[i];int gain=int((old&used).count())-int((after&used).count());
 if(mode=="slow"||mode=="fast"){
 double trace=exp(-double(h+1)/((mode=="slow"?2.:.5)*H));
 B trained=m&elig[i]&valid;
 B up=old&~after&trained,down=~old&after&trained;
 int v=trace>=.5?int(up.count())-int(down.count()):0;
 if(mode=="slow")assert(v==gain);
 gain=v;
 }
 freq[i]++;
 if(mode=="ema")score[i]=score[i]*.875+gain*.125;
 else score[i]+=gain;}
 }exposed+=accumulate(seen.begin(),seen.end(),0);}
 if(mode=="mean")for(int i=0;i<K;i++)if(freq[i])score[i]/=freq[i];
 int w=-1;for(int i:tie[r])if(score[i]>0&&(w<0||score[i]>score[w]))w=i;
 if(w>=0&&(old&train).any()){flip(a,w);if(r==0){top=truth[w]==mx&&mx>0;harm=truth[w]<0;}}
 }
 if(mode=="direct")reference=a; if(!offline&&total==128*faultsN&&!wronglabels&&mode!="fast")assert(a==reference); B wrong=err(a);cout<<d<<','<<seed<<','<<mode<<','<<blocks<<','<<(bad&~train).count()<<','<<(bad&~train&~wrong).count()<<','<<(~bad&~train&wrong).count()<<','<<(a==goal)<<','<<top<<','<<harm<<','<<double(exposed)/(faultsN*K*blocks)<<','<<double(busy)/(faultsN*blocks*H)<<','<<events<<','<<flips<<','<<faultsN*(128+8*H*blocks)<<','<<128*faultsN+nonempty<<','<<total<<','<<wronglabels<<','<<(bad&train).count()<<'\n';
 }
 }
}
