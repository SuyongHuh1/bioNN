#include "net.hpp"
int main(int argc,char**argv){
int d=atoi(argv[1]),N=d*12;bool split=atoi(argv[2]);
cout<<"d,seed,lesion,mode,epoch,rate,trainrate,bitdiff,dead,goal_dead,need,fix,damage,accuracy,changes,edits,bystanders,lesioned,restored,exchange,newfix,newdamage,drift\n";
for(int seed=2900;seed<2980;seed++){
 mt19937 rng(100000*d+seed);Net n(d,rng);vector<Row> history(d+1),ref(d+1);
 Row orig=n.run(n.init,ref);vector<int>idx(N),keys(256);iota(idx.begin(),idx.end(),0);iota(keys.begin(),keys.end(),0);shuffle(idx.begin(),idx.end(),rng);shuffle(keys.begin(),keys.end(),rng);
 B tr;for(int i=0;i<128;i++)tr.set(keys[i]);vector<double> goal(N),shuffled;
 auto activity=[&](const vector<Row>&h,int i){return h[1+i/12][i%12];};
 for(int i=0;i<N;i++)goal[i]=(activity(ref,i)&tr).count()/128.;
 shuffled=goal;for(int i=0;i<N;i+=12)shuffle(shuffled.begin()+i,shuffled.begin()+i+12,rng);
 for(int lesion=0;lesion<2;lesion++){
 S damaged=n.init;
 for(int j=0;j<4;j++){
 int id=idx[j];vector<int> on,off;for(int k=0;k<8;k++)((n.init[id]>>k&1)?on:off).push_back(id*8+k);
 shuffle(on.begin(),on.end(),rng);shuffle(off.begin(),off.end(),rng);
 toggle(damaged,lesion&&j%2?off[1]:on[0]);toggle(damaged,lesion&&j%2==0?on[1]:off[0]);}
 Row altered=n.run(damaged,history);B bad=err(orig,altered);
 // Effects at otherwise uninjured cells are evaluated separately.
 vector<vector<int>> schedule(64,vector<int>(N));
 B oldmask=tr,newmask=tr;int size=128;
 if(split){size=64;for(int i=0;i<64;i++){oldmask.reset(keys[i+64]);newmask.reset(keys[i]);}}
 for(string mode:{"own","sum","gate","mis","corr","corrgate","corrsum","corrmis","jointgate"}){
 bool clean=mode=="clean"||mode=="cleanhalf";
 S start=clean?n.init:damaged,a=start;int edits=0;
 mt19937 g(700000+d*1000+seed);uniform_real_distribution<double> u;
 for(int r=0;r<=64;r++){
 Row out=n.run(a,history);
 if(r==0||r==8||r==32||r==64){
 double rate=0,trainrate=0,dist=0;int dead=0,goal_dead=0,drift=0,changes=0,by=0,rest=0,ex=0;
 for(int i=0;i<N;i++){
 B aa=activity(history,i),bb=activity(ref,i);
 int ca=(aa&~tr).count(),cb=(bb&~tr).count();
 rate+=abs(ca-cb);trainrate+=abs((aa&tr).count()/128.-goal[i]);
 dist+=((aa^bb)&~tr).count();dead+=ca==0||ca==128;goal_dead+=cb==0||cb==128;
 changes+=__builtin_popcount(a[i]^start[i]);by+=a[i]!=start[i]&&damaged[i]==n.init[i];
 rest+=a[i]==n.init[i]&&damaged[i]!=n.init[i];
 ex+=(a[i]&~start[i])!=0&&(start[i]&~a[i])!=0;
 drift+=abs(__builtin_popcount(a[i])-4);
 }
 B wrong=err(out,orig),nw=err(out,altered);
 cout<<d<<','<<seed<<','<<lesion<<','<<mode<<','<<r<<','<<rate/(128*N)<<','<<trainrate/N<<','<<dist/(128*N)<<','<<double(dead)/N<<','<<double(goal_dead)/N<<','<<(bad&~tr).count()<<','<<(bad&~wrong&~tr).count()<<','<<(wrong&~bad&~tr).count()<<','<<1-(wrong&~tr).count()/128.<<','<<changes<<','<<edits<<','<<by<<','<<4<<','<<rest<<','<<ex<<','<<(bad&~nw&~tr).count()<<','<<(nw&~bad&~tr).count()<<','<<drift<<'\n';
 }
 if(r==64)break;
 for(int i=0;i<N;i++){
 double target=mode=="shuffle"?shuffled[i]:((mode=="half"||mode=="cleanhalf")?.5:goal[i]);
 if((mode=="mask"||mode=="corrmask")&&damaged[i]==n.init[i])continue;
 int layer=i/12;
 bool clamp=mode=="clamp"||mode=="corrclamp";
 auto &inputs=clamp?ref[layer]:history[layer];
 B y=clamp?n.cell(i,inputs,a[i]):activity(history,i);
 B y0=activity(ref,i);
 double basic=(int((y0&oldmask).count())-int((y&newmask).count()))/double(size);
 double penalty=0;
 if(mode!="own"&&mode!="corr"){
 int id=mode.find("mis")!=string::npos?(i+N/2)%N:i;
 for(int z=0;z<8;z++){
 int j=n.src[id][z];double shift=(int((ref[id/12][j]&oldmask).count())-int((history[id/12][j]&newmask).count()))/double(size);
 penalty+=mode.find("sum")!=string::npos?shift:abs(shift);
 }
 penalty=abs(penalty);
 }
 double p=(mode=="corrslow"||mode=="shrink")?.015:.12;
 if(mode=="random"){
 int q=schedule[r][i];int v=255;while(q--){int k=__builtin_ctz(v);int rank=g()%__builtin_popcount(v);int mask=v;while(rank--)mask&=mask-1;k=__builtin_ctz(mask);v^=1<<k;toggle(a,i*8+k);edits++;}continue;}
 for(int k=0;k<8;k++){
 double delta=basic;
 if(mode=="jointgate"||mode.rfind("corr",0)==0){
 B x=inputs[n.src[i][k]],x0=ref[layer][n.src[i][k]];
 if(n.inv[i]>>k&1){x.flip();x0.flip();}
 if(mode=="jointgate")delta=(int((x0&y0&oldmask).count())-int((x&y&newmask).count()))/double(size);
 else delta=(int(((x^y)&newmask).count())-int(((x0^y0)&oldmask).count()))/double(size);
 }
 if(u(g)<p*max(0.,abs(delta)-penalty)&&bool((a[i]>>k)&1)!=(delta>0)){toggle(a,i*8+k);edits++;if(mode=="own")schedule[r][i]++;}
 }
 }
 }
 }
 }
}
}
