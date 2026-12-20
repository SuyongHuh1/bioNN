#include "learner.h"
void region(Net& n,int L){
 valid.clear();
 for(int i=0;i<N;i++){
 int d=distOut[i];
 okcell[i]=n.in[i]<0&&d<999&&(L==0?d>=3:L==1?d==1||d==2:L==2?d>=1:true);
 if(okcell[i])for(int k=0;k<8;k++)valid.push_back(8*i+k);
 }}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);method=0;rate=.0625;
 for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 auto order=[](int s){vector<int> v;mt19937 g(s+2222);
 for(int j=0;j<32;j++){int o[]={0,1,2,3};shuffle(o,o+4,g);v.insert(v.end(),o,o+4);}return v;};
 for(int rev:{0,1}){
 region(n,0);Learner a(n,base,22,F,seed);
 for(int r:order(seed)){bool good=a.run(r)==(rev^(r/2)^(r%2));if(!good){a.change(-1);a.propose(false,0);}}
 int A=a.check(rev),bs=seed+100000;bool elig=__builtin_popcount(A)>=3;
 bitset<M> live;vector<int> pool[2];region(n,2);
 for(int q:valid)pool[distOut[q/8]<3].push_back(q);
 for(int r=0;r<4;r++){a.run(r);for(int q:valid)if(a.active(q))live[q]=1;}
 swapB();int B=a.check(seed%2);Learner u=a,v=a;
 string id=to_string(seed)+","+to_string(type)+","+to_string(rev);
 int ed=0,step=0,aa[2]={A,A},bb[2]={B,B},first[2]={},repeat[2]={};
 Learner* z[]={&u,&v};
 for(auto l:z){l->g.seed(bs+6666);fill(l->touched,l->touched+M,0);}
 auto changed=[&](Learner&l){bitset<M> h;for(int q=0;q<M;q++)h[q]=a.weight(q)!=l.weight(q);return h;};
 unsigned tag=seed*4+(type==5)*2+rev;
 int panel[2][8];mt19937 fixed(5000000+tag);
 for(int k=0;k<2;k++)for(int& q:panel[k])q=pool[k].at(uniform_int_distribution<int>(0,pool[k].size()-1)(fixed));
 auto pick=[&](Learner&l,int k){
 region(n,k);l.change(-1);double sum=0;for(int q:valid)sum+=l.probe[q];
 if(!sum)return -1;
 double p=sum*((l.g()+.5)/4294967296.);
 for(int q:valid)if((p-=l.probe[q])<0)return q;
 abort();};
 // Record only reached checkpoints. Use copies for all diagnostic reads.
 int stopped=-1;
 auto checkpoint=[&](){
 if(!elig)return;
 int avail[2]={};
 for(int h=0;h<2;h++){
 Learner l=*z[h];region(n,2);
 mt19937 g(7000000+tag*128+ed*2+(ed?h:0));
 static int ref[4][22][N];bitset<M> ax,bx;
 int score[4]={},after[4]={};vector<int> qs[4][2];vector<double> cum[4][2];
 swapB();
 for(int j=0;j<8;j++){
 if(j==4)swapB();int pred=l.run(j%4);
 for(int q:valid)if(l.active(q))(j<4?ax:bx)[q]=1;
 if(j<4){
 for(int t=0;t<22;t++)copy_n(l.s.x[t+3],N,ref[j][t]);
 for(int t=14;t<22;t++)for(int c=0;c<8;c++)score[j]+=(2*l.s.x[t+3][n.idx[c]]-1)*(1-2*n.pat[0][1][c]);
 assert(pred==(score[j]>0));continue;}
 int r=j-4;if(bb[h]>>r&1)continue;
 l.change(-1);
 for(int q:valid)if(l.probe[q]>0){
 int k=distOut[q/8]<3;qs[r][k].push_back(q);
 auto&c=cum[r][k];c.push_back((c.empty()?0:c.back())+l.probe[q]);}
 if(qs[r][h].size())avail[h]|=1<<r;
 }
 vector<int> rows;
 for(int r=0;r<4;r++)if(qs[r][0].size()&&qs[r][1].size())rows.push_back(r);
 auto rnd=[&](int m){return uniform_int_distribution<int>(0,m-1)(g);};
 int r=rows.empty()?-1:rows[rnd(rows.size())];
 string key=id+","+to_string(ed)+","+to_string(h);
 auto net=changed(l);
 cout<<"S,"<<key<<','<<step<<','<<A<<','<<B<<','<<aa[h]<<','<<bb[h]<<','<<first[h]<<','<<repeat[h]<<','<<net.count()<<','<<(net&live).count()<<','<<ax.count()<<','<<bx.count()<<','<<(ax&bx).count()<<','<<avail[h]<<','<<r;
 for(int s:score)cout<<','<<s;
 cout<<'\n';
 map<int,string> cache;
 auto measure=[&](int q){
 if(cache.count(q))return cache.at(q);
 int old=l.weight(q);l.weight(q)=3*n.sign[l.source(q)]-old;
 bitset<N> diff;int m=0,out=0;
 swapB();
 for(int j=0;j<4;j++){
 m|=(l.run(j)==(rev^(j/2)^(j%2)))<<j;
 for(int t=0;t<22;t++)for(int i=0;i<N;i++)if(l.s.x[t+3][i]!=ref[j][t][i]){
 diff[i]=1;if(n.out[i]>=0&&t>=14)out++;}}
 swapB();int b=l.check(seed%2);l.weight(q)=old;
 if(!ax[q])assert(diff.none());if(!out)assert(m==aa[h]);
 ostringstream f;f<<q<<','<<ax[q]<<','<<bx[q]<<','<<m<<','<<b<<','<<diff.count()<<','<<out;
 return cache[q]=f.str();};
 for(int k=0;k<2;k++)for(char mode:string("UCP")){
 if(mode!='U'&&r<0)continue;
 for(int j=0;j<8;j++){
 int q=panel[k][j];
 if(mode=='C')q=qs[r][k][rnd(qs[r][k].size())];
 if(mode=='P'){auto& c=cum[r][k];double p=c.back()*((g()+.5)/4294967296.);
 q=qs[r][k].at(upper_bound(c.begin(),c.end(),p)-c.begin());}
 string rec=measure(q);cout<<"D,"<<key<<','<<k<<','<<mode<<','<<j<<','<<rec<<'\n';}}
 for(int q=0;q<M;q++)assert(l.weight(q)==z[h]->weight(q));
 assert(l.check(seed%2)==bb[h]);swapB();assert(l.check(rev)==aa[h]);swapB();
 }
 if(!(avail[0]&avail[1]))stopped=ed;
 };
 checkpoint();
 for(int r:order(bs)){
 step++;int y=seed%2^(r/2)^(r%2);bool c=u.run(r)==y,d=v.run(r)==y;
 if(c||d)continue;
 int q[]={pick(u,0),pick(v,1)};
 if(q[0]<0||q[1]<0)continue;
 assert(stopped<0);ed++;
 for(int h=0;h<2;h++){
 Learner&l=*z[h];repeat[h]+=l.touched[q[h]]>0;l.flip(q[h]);
 bb[h]=l.check(seed%2);swapB();aa[h]=l.check(rev);swapB();
 if(!first[h]&&aa[h]!=A)first[h]=ed;
 cout<<"E,"<<id<<','<<ed<<','<<h<<','<<step<<','<<r<<','<<q[h]<<','<<aa[h]<<','<<bb[h]<<'\n';}
 if(ed<=32&&!(ed&(ed-1)))checkpoint();
 }
 for(int h=0;h<2;h++){
 auto net=changed(*z[h]);
 cout<<"F,"<<id<<','<<ed<<','<<h<<','<<A<<','<<B<<','<<aa[h]<<','<<bb[h]<<','<<first[h]<<','<<repeat[h]<<','<<net.count()<<','<<(net&live).count()<<','<<a.proposals<<'\n';}
 swapB();
 }}}
